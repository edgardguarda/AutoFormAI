"""Local security primitives. No external browser access is authorized."""
import hashlib, json, os, time, stat
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

class ConflictError(ValueError): pass

@contextmanager
def vault_lock(path, timeout=5):
    """Cooperative OS lock; sidecar stays in place to avoid inode races."""
    p=Path(path).absolute(); lock=p.with_name(p.name+'.lock')
    if p.is_symlink() or lock.is_symlink(): raise ValueError('Link simbólico não permitido')
    fd=os.open(lock,os.O_CREAT|os.O_RDWR|getattr(os,'O_NOFOLLOW',0)|getattr(os,'O_NONBLOCK',0),0o600)
    acquired=False
    try:
        st=os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink!=1: raise ValueError('Lock inválido')
        if os.name=='posix' and (st.st_uid!=os.getuid() or st.st_mode & 0o077): raise ValueError('Permissões do lock inseguras')
        deadline=time.monotonic()+timeout
        while True:
            try:
                if os.name=='nt':
                    import msvcrt
                    # Windows permits byte-range locking beyond EOF. Avoid writing before lock.
                    os.lseek(fd,0,0); msvcrt.locking(fd,msvcrt.LK_NBLCK,1)
                else:
                    import fcntl
                    fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
                acquired=True; break
            except OSError:
                if time.monotonic()>=deadline: raise ConflictError('Cofre ocupado; tente novamente.')
                time.sleep(.05)
        yield
    finally:
        if acquired:
            if os.name=='nt':
                os.lseek(fd,0,0); msvcrt.locking(fd,msvcrt.LK_UNLCK,1)
            else: fcntl.flock(fd,fcntl.LOCK_UN)
        os.close(fd)

def revision(blob): return hashlib.sha256(blob).hexdigest()

def scope(url):
    from .semantic import origin
    u=urlsplit(url)
    if not u.hostname or u.hostname not in ('localhost','127.0.0.1','::1'): raise ValueError('Somente origem local de teste.')
    return origin(url)

def field_id(info):
    keys=('label','context','type','name','id','options','pattern','min','maxValue','max','accept','required','multiple','formAction')
    return revision(json.dumps({k:info.get(k) for k in keys},sort_keys=True,ensure_ascii=False).encode())

class Permissions:
    def __init__(self,profile): self.profile=profile
    def set(self,url,info,decision,*,approved=False):
        if not approved or decision not in ('deny','prompt'): raise ValueError('Confirmação necessária; autorização permanente não disponível.')
        self.profile.data.setdefault('web_permissions',{}).setdefault(scope(url),{})[field_id(info)]=decision
    def check(self,url,info,approved):
        if not approved: raise ValueError('Aprovação explícita necessária.')
        if self.profile.data.get('web_permissions',{}).get(scope(url),{}).get(field_id(info))=='deny': raise ValueError('Campo bloqueado por permissão.')
