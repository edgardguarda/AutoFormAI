"""Geração profissional determinística, com proveniência e sem inferir qualificações."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import re
from .core import norm, valid

STOP=set('de da do das dos e em para com a o as os um uma no na que por the and to for of in'.split())
def tokens(text): return set(norm(text).split())-STOP
@dataclass(frozen=True)
class Line:
    text: str
    refs: tuple=()
@dataclass(frozen=True)
class Draft:
    kind: str
    lines: tuple
    @property
    def text(self): return '\n'.join(x.text for x in self.lines)

def confirmed(profile):
    facts={k:v for k,v in profile.data['facts'].items() if v.get('confirmed') and v.get('source','').strip() and valid(k,v['value'])}
    records={k:[r for r in rs if r.get('confirmed') and r.get('source','').strip()] for k,rs in profile.data['records'].items()}
    return facts,records

def evidence(profile):
    f,rs=confirmed(profile)
    out={f'fact:{k}':v for k,v in f.items()}
    out.update({f'record:{k}:{r["id"]}':r for k,items in rs.items() for r in items})
    return out

def analyze(profile, vacancy):
    f,rs=confirmed(profile)
    # lexical evidence, not proof of proficiency or ATS score
    corpus=' '.join([f[k]['value'] for k in ('resumo','competencias','idiomas') if k in f]+[' '.join(r['values']) for items in rs.values() for r in items])
    from .quality import concepts
    requested=tokens(vacancy); matched=requested & tokens(corpus)
    related=concepts(vacancy)&concepts(corpus)
    # Link each exact requested term to confirmed professional records, not contacts.
    sources={f'fact:{k}':f[k]['value'] for k in ('resumo','competencias','idiomas') if k in f}
    sources.update({f'record:{k}:{r["id"]}':' '.join(r['values']) for k,rows in rs.items() for r in rows})
    refs={term:[] for term in sorted(matched)}
    for ref,text in sources.items():
        for term in tokens(text)&matched: refs[term].append(ref)
    return {'term_evidence':refs,'matched_terms':sorted(matched),'unmatched_terms':sorted(requested-matched),'coverage':round(100*len(matched)/len(requested)) if requested else None,'related_concepts':sorted(related),'warning':'Sobreposição lexical; não comprova requisitos, senioridade ou chance de contratação.'}

def generate(profile, kind='curriculo', vacancy='', company='', role='', master=False):
    f,rs=confirmed(profile); lines=[]
    if kind not in ('curriculo','carta','mensagem','resumo'): raise ValueError('Tipo desconhecido')
    def fact(k,prefix=''):
        if k in f: lines.append(Line(prefix+f[k]['value'],('fact:'+k,)))
    def heading(t): lines.append(Line(t))
    if kind=='curriculo':
        heading('CURRÍCULO')
        fact('nome_completo')
        for k in ('cidade','estado','email','telefone','linkedin'): fact(k)
        if role: heading('Objetivo: '+role)
        elif 'cargo' in f: fact('cargo','Objetivo: ')
        for k,label in [('resumo','Resumo profissional'),('competencias','Competências'),('idiomas','Idiomas')]:
            if k in f: heading(label); fact(k)
        for k,label in [('experiencias','Experiência profissional'),('formacao','Formação acadêmica'),('certificados','Certificados')]:
            if not rs[k]: continue
            heading(label)
            # Preserve every confirmed record, prioritizing relevance without changing dates.
            items=sorted(rs[k],key=lambda r:(r['values'][2],r['id']),reverse=True)
            for r in items:
                a,b,start,end,details=r['values']; ref=(f'record:{k}:{r["id"]}',)
                lines.append(Line(f'{b} — {a}',ref))
                if start or end: lines.append(Line(' | '.join(x for x in (start,end) if x),ref))
                if details: lines.append(Line(details,ref))
        if vacancy and not master:
            # Relevant exact skills first; do not drop or rewrite individual claims.
            for i,line in enumerate(lines):
                if line.refs==('fact:competencias',):
                    parts=re.split(r'[,;\n]+',f['competencias']['value'])
                    parts=[p.strip() for p in parts if p.strip()]
                    if len(parts)>1: lines[i]=Line('; '.join(sorted(parts,key=lambda p:len(tokens(p)&tokens(vacancy)),reverse=True)),line.refs)
    else:
        if kind=='carta': heading('Prezada equipe de recrutamento,')
        if kind in ('carta','mensagem'): heading('Apresento minha candidatura'+(' à vaga de '+role if role else '')+(' na empresa '+company if company else '')+'.')
        fact('resumo'); fact('competencias','Competências: '); fact('idiomas','Idiomas: ')
        items=sorted(rs['experiencias'],key=lambda r:(len(tokens(' '.join(r['values']))&tokens(vacancy)),r['values'][2]),reverse=True)
        for r in items[:2]:
            a,b,_,_,details=r['values']; lines.append(Line(f'Experiência: {b} — {a}.'+(' '+details if details else ''),(f'record:experiencias:{r["id"]}',)))
        if kind in ('carta','mensagem'): heading('Agradeço pela consideração.'); fact('nome_completo')
    return Draft(kind,tuple(lines))

def adapt(draft, limit):
    if not isinstance(limit,int) or limit<1: raise ValueError('Limite deve ser inteiro positivo')
    if len(draft.text)<=limit: return draft,False
    # Select complete lines only; no truncation of factual statements.
    kept=[]
    for line in draft.lines:
        if len('\n'.join(x.text for x in kept+[line]))<=limit: kept.append(line)
    if not any(x.refs for x in kept): raise ValueError('Limite insuficiente para uma afirmação confirmada; revisão manual necessária')
    return Draft(draft.kind,tuple(kept)),True

def archive(profile,draft,*,vacancy='',company='',role=''):
    from collections import Counter
    baseline=generate(profile,draft.kind,vacancy,company,role)
    if Counter((line.text,line.refs) for line in draft.lines)-Counter((line.text,line.refs) for line in baseline.lines):
        raise ValueError('Texto ou evidência mudou; gere novamente antes de arquivar')
    ev=evidence(profile)
    refs={r for line in draft.lines for r in line.refs}
    if not refs<=ev.keys(): raise ValueError('Referência ausente ou não confirmada')
    import copy
    item={'id':str(uuid4()),'at':datetime.now(timezone.utc).isoformat(),'kind':draft.kind,'text':draft.text,'lines':[asdict(x) for x in draft.lines],'evidence':copy.deepcopy({r:ev[r] for r in refs}),'vacancy':vacancy,'company':company,'role':role}
    profile.data.setdefault('career_history',[]).append(item)
    return item

def export(draft,path,*,template="classico"):
    if template not in ("classico","compacto"): raise ValueError("Modelo desconhecido")
    compact=template=="compacto"
    import io
    from .safeio import publish
    p=Path(path); buffer=io.BytesIO()
    if p.suffix.lower()=='.txt': buffer.write(draft.text.encode('utf-8'))
    elif p.suffix.lower()=='.docx':
        from docx import Document
        d=Document()
        from docx.shared import Pt, Cm
        style=d.styles['Normal']; style.font.name='Arial'; style.font.size=Pt(10 if compact else 11)
        style.paragraph_format.space_after=Pt(3 if compact else 6)
        for section in d.sections:
            section.top_margin=section.bottom_margin=Cm(1.8 if compact else 2.5)
        headings={'CURRÍCULO','Resumo profissional','Competências','Idiomas','Experiência profissional','Formação acadêmica','Certificados'}
        for line in draft.lines:
            paragraph=d.add_paragraph(line.text)
            if not line.refs and line.text in headings:
                for run in paragraph.runs: run.bold=True
        d.save(buffer)
    elif p.suffix.lower()=='.pdf':
        # Unicode TrueType font bundled by ReportLab (Vera); text remains selectable.
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.lib.pagesizes import A4
        from reportlab import __file__ as rlfile
        from xml.sax.saxutils import escape
        pdfmetrics.registerFont(TTFont('AutoFormVera',str(Path(rlfile).parent/'fonts'/'Vera.ttf')))
        style=ParagraphStyle('AutoForm',fontName='AutoFormVera',fontSize=9 if compact else 10,leading=11 if compact else 14,spaceAfter=3 if compact else 5)
        SimpleDocTemplate(buffer,pagesize=A4,topMargin=48 if compact else 72,bottomMargin=48 if compact else 72).build([Paragraph(escape(l.text).replace('\n','<br/>'),style) for l in draft.lines])
    else: raise ValueError('Use PDF, DOCX ou TXT')

    publish(p,buffer.getvalue())
