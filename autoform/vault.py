"""Authenticated vault with bounded reads and atomic replacement."""
import os,json,tempfile
from pathlib import Path
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
MAGIC=b'AFA1'
LIMIT=64*1024*1024

def key(password,salt):
    if len(password)<12: raise ValueError('Use senha de pelo menos 12 caracteres')
    return Scrypt(salt=salt,length=32,n=2**15,r=8,p=1).derive(password.encode())

def atomic_write(path,blob):
    from .safeio import publish
    publish(path,blob,replace=True)

def read_bounded(path,limit=LIMIT):
    from .safeio import regular_read
    return regular_read(path,limit)

def encode(password,data):
    raw=json.dumps(data,ensure_ascii=False,allow_nan=False).encode()
    if len(raw)>LIMIT-48: raise ValueError('Cofre excede limite de segurança')
    salt=os.urandom(16); nonce=os.urandom(12)
    return MAGIC+salt+nonce+AESGCM(key(password,salt)).encrypt(nonce,raw,MAGIC)

def save(path,password,data,*,expected=None):
    from .security import vault_lock, revision, ConflictError
    blob=encode(password,data)
    with vault_lock(path):
        current=revision(read_bounded(path)) if Path(path).exists() else None
        if current!=expected: raise ConflictError("Cofre alterado ou já existente; reabra antes de salvar.")
        if current is None:
            from .safeio import publish
            publish(path,blob,replace=False)
        else: atomic_write(path,blob)
    return revision(blob)

def load(path,password):
    return decode(read_bounded(path),password)

def decode(b,password):
    if not 48<=len(b)<=LIMIT or b[:4]!=MAGIC: raise ValueError('Formato invalido')
    from .safeio import strict_json
    obj=strict_json(AESGCM(key(password,b[4:20])).decrypt(b[20:32],b[32:],MAGIC))
    if not isinstance(obj,dict): raise ValueError('Estrutura inválida')
    return obj
