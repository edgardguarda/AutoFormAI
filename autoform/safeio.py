"""Staged writes, strict JSON and local filesystem safeguards."""
import json, os, stat, tempfile
from pathlib import Path

def strict_json(raw):
    def pairs(items):
        result={}
        for k,v in items:
            if k in result: raise ValueError('Chave JSON duplicada')
            result[k]=v
        return result
    def bad(value): raise ValueError('Número JSON inválido')
    def number(value):
        import math
        v=float(value)
        if not math.isfinite(v): raise ValueError('Número JSON inválido')
        return v
    try: return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad,parse_float=number)
    except RecursionError as e: raise ValueError('JSON profundo demais') from e

def sync_directory(path):
    if os.name=='posix':
        fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY)
        try: os.fsync(fd)
        finally: os.close(fd)

def publish(path,blob,*,replace=False):
    """Stage complete content then publish. New files use atomic hard-link, fail closed if unsupported."""
    p=Path(path); fd,tmp=tempfile.mkstemp(prefix='.autoform-',suffix='.partial',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(blob); f.flush(); os.fsync(f.fileno())
        if replace: os.replace(tmp,p)
        else: os.link(tmp,p)
        sync_directory(p.parent)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def regular_read(path,limit):
    flags=os.O_RDONLY|getattr(os,'O_NONBLOCK',0)|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_BINARY',0)
    if Path(path).is_symlink(): raise ValueError('Link simbólico não permitido')
    fd=os.open(path,flags)
    with os.fdopen(fd,'rb') as f:
        if not stat.S_ISREG(os.fstat(f.fileno()).st_mode): raise ValueError('Arquivo regular obrigatório')
        b=f.read(limit+1)
    if len(b)>limit: raise ValueError('Arquivo excede limite de segurança')
    return b
