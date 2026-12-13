import argparse, hashlib, json, struct, zipfile
from pathlib import Path
def verify(path):
    path=Path(path)
    if path.suffix.lower()=='.exe':
        with path.open('rb') as f:
            h=f.read(64)
            if len(h)!=64 or h[:2]!=b'MZ': raise ValueError('DOS header ausente')
            f.seek(struct.unpack_from('<I',h,60)[0]); pe=f.read(24)
            if len(pe)!=24 or pe[:4]!=b'PE\0\0' or struct.unpack_from('<H',pe,4)[0] not in (0x8664,0x14c,0xaa64): raise ValueError('PE inválido')
    elif path.suffix.lower()=='.apk':
        with zipfile.ZipFile(path) as z:
            names=set(z.namelist())
            if not {'AndroidManifest.xml','classes.dex'}<=names or not any(n.endswith('/libflutter.so') for n in names) or z.testzip(): raise ValueError('APK incompleto')
    else: raise ValueError('Tipo não suportado')
    with path.open('rb') as f: digest=hashlib.file_digest(f,'sha256').hexdigest()
    return {'file':path.name,'bytes':path.stat().st_size,'sha256':digest}
def main():
    p=argparse.ArgumentParser(); p.add_argument('files',nargs='+'); p.add_argument('--output',required=True); a=p.parse_args(); result=[verify(x) for x in a.files]; Path(a.output).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
