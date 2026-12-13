"""Importação local; documentos e propostas ficam no cofre existente."""
import base64, hashlib, io, re, shutil, os
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from .core import norm, valid
from .profile import now, CATALOG
MAX_BYTES=10*1024*1024
MAX_TOTAL=30*1024*1024
MAX_PAGES=20
MAX_PIXELS=20_000_000
MAX_TEXT=200_000

def ocr_pixels(width,height):
    """Conservative upper bound, including EXIF rotation and optional 2x upscale."""
    pixels=width*height
    return pixels*4 if min(width,height)<1000 and pixels*4<=MAX_PIXELS else pixels

def ocr(img):
    import pytesseract
    from PIL import ImageOps, Image
    from .desktop import tesseract_path
    executable=tesseract_path()
    if not executable: raise RuntimeError('Instale Tesseract OCR com idiomas por e eng.')
    pytesseract.pytesseract.tesseract_cmd=executable
    if img.width*img.height>MAX_PIXELS: raise ValueError('Imagem excede limite de pixels')
    img=ImageOps.autocontrast(ImageOps.grayscale(ImageOps.exif_transpose(img)))
    # Improve small scans without exceeding the pixel budget.
    if img.width < 1000 and img.width*img.height*4 <= MAX_PIXELS:
        img=img.resize((img.width*2,img.height*2),Image.Resampling.LANCZOS)
    # Stream pixels through stdin; avoid plaintext OCR image files.
    import subprocess
    buffer=io.BytesIO(); img.save(buffer,format='PNG')
    result=subprocess.run([executable,'stdin','stdout','-l','por+eng'],input=buffer.getvalue(),capture_output=True,timeout=45,check=True)
    return result.stdout.decode('utf-8')

def extract(raw,ext,*,corners=None):
    from PIL import Image
    if corners is not None and ext not in ('.jpg','.jpeg','.png','.webp','.tif','.tiff'): raise ValueError('Correção de perspectiva exige imagem')
    if ext=='.txt': return raw.decode('utf-8-sig'), 'texto'
    if ext=='.docx':
        import zipfile
        from docx import Document
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            entries=z.infolist()
            if len(entries)>2000 or len({i.filename for i in entries})!=len(entries): raise ValueError('Estrutura DOCX inválida ou extensa')
            if sum(i.file_size for i in entries)>50*1024*1024: raise ValueError('DOCX expandido muito grande')
        d=Document(io.BytesIO(raw)); lines=[]; chars=0
        from docx.table import Table
        from docx.text.paragraph import Paragraph
        for block in d.iter_inner_content():
            rows=(block.text,) if isinstance(block,Paragraph) else ('\t'.join(c.text for c in row.cells) for row in block.rows) if isinstance(block,Table) else ()
            for text in rows:
                chars+=len(text)+bool(lines)
                if chars>MAX_TEXT: raise ValueError('Texto excede limite; divida o documento')
                lines.append(text)
        return '\n'.join(lines),'texto'
    if ext=='.pdf':
        import fitz
        lines=[]; used=False; pixels=0
        with fitz.open(stream=raw,filetype='pdf') as d:
            if d.needs_pass: raise ValueError('PDF protegido por senha')
            if len(d)>MAX_PAGES: raise ValueError('PDF excede 20 páginas; divida o arquivo')
            for p in d:
                t=p.get_text(sort=True)
                if len(t.strip())<30:
                    remaining=MAX_PIXELS-pixels
                    if remaining<=0: raise ValueError('PDF excede limite acumulado de pixels OCR')
                    scale=min(2, (remaining/max(1,p.rect.width*p.rect.height))**0.5)
                    bounds=(p.rect*fitz.Matrix(scale,scale)).irect
                    if bounds.width*bounds.height>remaining: raise ValueError('PDF excede limite acumulado de pixels OCR')
                    pix=p.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
                    pixels+=ocr_pixels(pix.width,pix.height)
                    if pixels>MAX_PIXELS: raise ValueError('PDF excede limite acumulado de pixels OCR')
                    t=ocr(Image.frombytes('RGB',[pix.width,pix.height],pix.samples)); used=True
                lines.append(t)
                if sum(map(len,lines))>MAX_TEXT: raise ValueError('Texto excede limite; divida o documento')
        return '\n'.join(lines),'OCR misto' if used else 'texto'
    if ext in ('.jpg','.jpeg','.png','.webp','.tif','.tiff'):
        with Image.open(io.BytesIO(raw)) as im:
            frames=getattr(im,'n_frames',1)
            if frames>MAX_PAGES: raise ValueError('Imagem excede limite de páginas')
            if corners is not None:
                if frames!=1: raise ValueError('Correção manual exige imagem de uma página')
                from .perspective import rectify
                return ocr(rectify(im,corners,max_pixels=MAX_PIXELS)),'OCR perspectiva manual'
            if frames==1: return ocr(im),'OCR'
            lines=[]; pixels=0
            for i in range(frames):
                im.seek(i); pixels+=ocr_pixels(im.width,im.height)
                if pixels>MAX_PIXELS: raise ValueError('Imagem multipágina excede limite total de pixels')
                lines.append(ocr(im))
                if sum(map(len,lines))>MAX_TEXT: raise ValueError('Texto excede limite')
            return '\n'.join(lines),'OCR multipágina'
    raise ValueError('Formato não suportado')

def proposals(text):
    found=[]; seen=set()
    def add(key,value,line):
        value=value.strip()
        if (key,value) not in seen:
            seen.add((key,value)); found.append(dict(key=key,value=value,line=line,valid=valid(key,value),status='pendente'))
    labels={'nome completo':'nome_completo','nome':'nome_completo','cidade':'cidade','municipio':'cidade','endereco':'endereco','telefone':'telefone','celular':'telefone','cargo desejado':'cargo','competencias':'competencias','resumo profissional':'resumo','data de nascimento':'nascimento','nascimento':'nascimento','estado':'estado','idiomas':'idiomas','habilidades':'competencias','cargo pretendido':'cargo','pretensao salarial':'salario','disponibilidade':'disponibilidade','e mail':'email','cpf':'cpf','cep':'cep'}
    for i,line in enumerate(text.splitlines(),1):
        for key,pattern in [('email',r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}'),('cpf',r'\b\d{3}\.\d{3}\.\d{3}-\d{2}\b'),('cep',r'\b\d{5}-\d{3}\b'),('linkedin',r'https?://(?:www\.)?linkedin\.com/in/[^\s]+')]:
            for m in re.finditer(pattern,line): add(key,m.group(),i)
        if ':' in line:
            label,value=line.split(':',1); key=labels.get(norm(label))
            if key and value.strip():
                if key=='nascimento':
                    try: value=datetime.strptime(value.strip(),'%d/%m/%Y').date().isoformat()
                    except ValueError: pass
                add(key,value,i)
    return found

def classify(text):
    t=norm(text)
    if 'certificado' in t or 'certificamos' in t: return 'Certificado (sugestão)'
    if any(x in t for x in ('experiencia profissional','formacao academica','curriculo')): return 'Currículo (sugestão)'
    if 'comprovante de residencia' in t: return 'Comprovante (sugestão)'
    if 'historico escolar' in t or 'historico academico' in t: return 'Histórico escolar (sugestão)'
    if 'diploma' in t and ('curso' in t or 'universidade' in t): return 'Diploma (sugestão)'
    if 'carteira de trabalho' in t or 'contrato de trabalho' in t: return 'Registro profissional (sugestão)'
    return 'Não classificado'

def prepare_document(path, *, existing_hashes=(), existing_bytes=0, corners=None):
    """Bounded local read/extraction; no profile mutation, safe to run in a worker."""
    p=Path(path)
    from .vault import read_bounded
    raw=read_bounded(p,MAX_BYTES)
    if not raw: raise ValueError('Arquivo vazio')
    digest=hashlib.sha256(raw).hexdigest()
    if digest in existing_hashes: raise ValueError('Documento duplicado')
    if existing_bytes+len(raw)>MAX_TOTAL: raise ValueError('Limite experimental do cofre: 30 MB em documentos')
    text,method=extract(raw,p.suffix.lower(),corners=corners) if corners is not None else extract(raw,p.suffix.lower())
    if len(text)>MAX_TEXT: raise ValueError('Texto excede limite; divida o documento')
    return dict(id=str(uuid4()),name=p.name,size=len(raw),sha256=digest,original=base64.b64encode(raw).decode('ascii'),text=text,method=method,kind=classify(text),proposals=proposals(text),at=now())

class Documents:
    def __init__(self,profile): self.profile=profile; self.items=profile.data.setdefault('documents',[])
    def prepare(self,path):
        return prepare_document(path,existing_hashes=tuple(d['sha256'] for d in self.items),existing_bytes=sum(d['size'] for d in self.items))
    def commit_prepared(self,d):
        # Recheck budgets and content before committing the completed worker result.
        if not isinstance(d,dict) or type(d.get('size')) is not int or not 0<d['size']<=MAX_BYTES or not isinstance(d.get('text'),str) or len(d['text'])>MAX_TEXT: raise ValueError('Documento preparado inválido')
        encoded=d['original']
        if not isinstance(encoded,str) or len(encoded)>((MAX_BYTES+2)//3)*4: raise ValueError('Documento preparado inválido')
        raw=base64.b64decode(encoded,validate=True)
        if len(raw)!=d['size'] or hashlib.sha256(raw).hexdigest()!=d['sha256']: raise ValueError('Integridade comprometida')
        if any(x['sha256']==d['sha256'] or x['id']==d['id'] for x in self.items): raise ValueError('Documento duplicado')
        if sum(x['size'] for x in self.items)+len(raw)>MAX_TOTAL: raise ValueError('Limite experimental do cofre: 30 MB em documentos')
        self.items.append(d); self.profile.data['history'].append(dict(action='document_import',key=d['id'],at=now())); return d
    def import_file(self,path):
        return self.commit_prepared(self.prepare(path))
    def review(self,d,index,value,replace=False):
        if not any(item is d for item in self.items): raise ValueError('Documento não pertence à sessão atual')
        if type(index) is not int or not 0<=index<len(d['proposals']): raise ValueError('Proposta inexistente')
        p=d['proposals'][index]; key=p['key']; old=self.profile.data['facts'].get(key)
        if old and old['value']!=value.strip() and not replace: raise ValueError('Divergência: confirme substituição explicitamente')
        self.profile.set_fact(key,value,f"Documento {d['name']} ({d['id']}) linha {p['line']}",True)
        p['status']='aprovado'; p['approved_value']=value.strip()
    def export(self,d,path):
        raw=base64.b64decode(d['original'],validate=True)
        if hashlib.sha256(raw).hexdigest()!=d['sha256']: raise ValueError('Integridade comprometida')
        from .safeio import publish
        publish(path,raw)
