"""Encrypted offline snapshots; conservative compare-and-swap, no silent merges."""
import argparse, getpass, hashlib, json, os, tempfile, re
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from .profile import Profile
from .vault import read_bounded
MAGIC=b'AFS1'; LIMIT=64*1024*1024

def digest(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def derive(password,salt):
    if len(password)<12: raise ValueError('Senha de transferência: mínimo 12 caracteres')
    return hashlib.pbkdf2_hmac('sha256',password.encode(),salt,600000,32)
def encode(snapshot,password):
    salt=os.urandom(16); nonce=os.urandom(12)
    raw=json.dumps(snapshot,ensure_ascii=False,allow_nan=False).encode()
    if len(raw)>LIMIT-48: raise ValueError('Pacote grande demais')
    return MAGIC+salt+nonce+AESGCM(derive(password,salt)).encrypt(nonce,raw,MAGIC)
def decode(blob,password):
    if not 48<=len(blob)<=LIMIT or blob[:4]!=MAGIC: raise ValueError('Pacote inválido')
    from .safeio import strict_json
    obj=strict_json(AESGCM(derive(password,blob[4:20])).decrypt(blob[20:32],blob[32:],MAGIC))
    validate_packet(obj); return obj

def validate_packet(obj, *, paired=None):
    if not isinstance(obj,dict) or type(obj.get('version')) is not int or obj['version']!=1 or not isinstance(obj.get('base'),str) or not re.fullmatch('[0-9a-f]{64}',obj['base']) or not isinstance(obj.get('profile'),dict): raise ValueError('Estrutura inválida')
    keys={'version','base','profile'}
    if 'pairing' in obj:
        keys.add('pairing')
        if not isinstance(obj['pairing'],str) or not re.fullmatch('[0-9a-f]{64}',obj['pairing']): raise ValueError('Pareamento inválido')
    if set(obj)!=keys or (paired is not None and ('pairing' in obj)!=paired): raise ValueError('Tipo de pacote inválido')
    Profile(obj['profile'])
    drafts=obj['profile'].get('mobile_drafts',[])
    if not isinstance(drafts,list) or len(drafts)>200 or any(not isinstance(x,str) or not x.strip() or len(x)>20000 for x in drafts): raise ValueError('Rascunhos inválidos')

def snapshot(data): return {'version':1,'base':digest(data),'profile':data}
def apply(current,packet):
    if digest(current)!=packet['base']: raise ValueError('Conflito: cofre alterado desde a exportação. Nenhum dado substituído.')
    validate_packet(packet, paired=False)
    incoming=packet['profile']
    # Mobile is read-only for confirmed facts; only transfer drafts are allowed.
    if {k:v for k,v in incoming.items() if k!='mobile_drafts'} != {k:v for k,v in current.items() if k!='mobile_drafts'}: raise ValueError('Alterações fora de rascunhos móveis não permitidas')
    drafts=incoming.get('mobile_drafts',[])
    if not isinstance(drafts,list) or len(drafts)>200 or any(not isinstance(x,str) or len(x)>20000 for x in drafts): raise ValueError('Rascunhos inválidos')
    return incoming

def atomic_new(path,blob):
    from .safeio import publish
    publish(path,blob)
def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['export','import','drafts']); p.add_argument('vault'); p.add_argument('packet',nargs='?'); a=p.parse_args()
    pw=getpass.getpass('Senha do cofre: '); profile=Profile.open(a.vault,pw)
    if a.action=='drafts':
        for i,d in enumerate(profile.data.get('mobile_drafts',[]),1): print(f'{i}: {d}')
        return
    if not a.packet: p.error('Informe caminho do pacote')
    tp=getpass.getpass('Senha de transferência: ')
    if a.action=='export': atomic_new(a.packet,encode(snapshot(profile.data),tp))
    else:
        packet=Path(a.packet)
        if packet.stat().st_size>LIMIT: raise ValueError('Pacote grande demais')
        incoming=apply(profile.data,decode(read_bounded(packet,LIMIT),tp))
        if input('Importar rascunhos? Digite SIM: ')!='SIM': return
        # Re-read to detect changes while approval was pending. Close desktop GUI first.
        current=Profile.open(a.vault,pw)
        current.data=apply(current.data,decode(read_bounded(packet,LIMIT),tp))
        atomic_new(a.vault+'.backup-'+os.urandom(6).hex(),read_bounded(a.vault))
        current.save(a.vault,pw)
if __name__=='__main__': main()
