"""Verified encrypted backup, no overwrite. Close other sessions first."""
import argparse,getpass
from .vault import read_bounded,load,save
from .profile import Profile
from .transfer import atomic_new

def backup(source,dest,password):
    blob=read_bounded(source)
    from .vault import decode
    Profile(decode(blob,password))
    atomic_new(dest,blob)

# Versioned copies never overwrite previous snapshots.
def versioned(source, directory, password):
    from pathlib import Path
    from datetime import datetime, timezone
    from uuid import uuid4
    folder=Path(directory); folder.mkdir(parents=True,exist_ok=True)
    target=folder/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S.%f')+'-'+uuid4().hex+'.afa')
    backup(source,target,password)
    return target

def recover(directory, destination, password, *, approved=False):
    from pathlib import Path
    from .vault import decode
    from .security import vault_lock
    if not approved: raise ValueError('Confirme a recuperação para um novo arquivo.')
    target=Path(destination)
    with vault_lock(target):
        if target.exists(): raise FileExistsError(target)
        for candidate in sorted(Path(directory).glob('*.afa'),reverse=True):
            try:
                blob=read_bounded(candidate); Profile(decode(blob,password))
            except (ValueError,OSError,TypeError,KeyError): continue
            except Exception as exc:
                from cryptography.exceptions import InvalidTag
                if isinstance(exc,InvalidTag): continue
                raise
            atomic_new(target,blob)
            return candidate
    raise ValueError('Nenhuma cópia autenticada recuperável.')

def inspect_backups(directory,password,*,limit=10):
    """Authenticate recent copies without modifying any files or exposing their names."""
    from pathlib import Path
    from .vault import decode
    from cryptography.exceptions import InvalidTag
    if type(limit) is not int or not 1<=limit<=20: raise ValueError('Limite de verificação inválido')
    paths=sorted(Path(directory).glob('*.afa'),reverse=True); valid=0; invalid=0
    for path in paths[:limit]:
        try: Profile(decode(read_bounded(path),password)); valid+=1
        except (ValueError,OSError,TypeError,KeyError,InvalidTag): invalid+=1
    return dict(checked=valid+invalid,valid=valid,invalid=invalid,remaining=max(0,len(paths)-limit))

def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('destination');p.add_argument('--mode',choices=['copy','version','recover'],default='copy');a=p.parse_args()
    pw=getpass.getpass('Senha do cofre: ')
    if a.mode=='copy': backup(a.source,a.destination,pw)
    elif a.mode=='version': print(versioned(a.source,a.destination,pw))
    elif input('Restaurar para novo arquivo? Digite SIM: ')=='SIM': print(recover(a.source,a.destination,pw,approved=True))
    else: return
    print('Cópia criptografada verificada.')
if __name__=='__main__': main()
