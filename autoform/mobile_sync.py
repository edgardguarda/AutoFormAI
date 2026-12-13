"""Selective offline pairing. Authenticated packets, append-only draft merge.
The desktop keeps an encrypted pairing ticket; no network service is started.
"""
import copy, secrets, argparse, getpass, re, hashlib
from .profile import Profile, empty
from .transfer import encode, decode, digest, atomic_new, LIMIT
from .vault import read_bounded

ALLOWED = {'nome_completo','primeiro_nome','sobrenome','email','telefone','cidade','estado','cargo','competencias','idiomas','resumo','disponibilidade'}
def pair(data, keys):
    Profile(data)
    keys=set(keys)
    if not keys <= ALLOWED: raise ValueError('Campo não autorizado para transferência seletiva')
    p=empty(); p['facts']={k:copy.deepcopy(v) for k,v in data['facts'].items() if k in keys and v['confirmed']}
    # Do not disclose sources, which may contain document paths or personal details.
    for k,v in list(p['facts'].items()): p['facts'][k]={'value':v['value'],'confirmed':True,'source':'Perfil confirmado no PC'}
    token=secrets.token_hex(32)
    packet={'version':1,'base':digest(data),'profile':p,'pairing':token}
    return packet,copy.deepcopy(packet)

def _check_ticket(ticket):
    from .transfer import validate_packet
    validate_packet(ticket, paired=True)
    selected=ticket['profile']; expected=empty()
    expected['facts']=selected['facts']
    if selected != expected or any(k not in ALLOWED or set(v)!={'value','confirmed','source'} or v['confirmed'] is not True or v['source']!='Perfil confirmado no PC' for k,v in selected['facts'].items()):
        raise ValueError('Ticket seletivo inválido')

def _revoked(current):
    rows=current.get('revoked_pairings',[])
    if not isinstance(rows,list) or len(rows)>1000 or any(not isinstance(x,str) or not re.fullmatch('[0-9a-f]{64}',x) for x in rows): raise ValueError('Registro de revogação inválido')
    return rows

def pairing_fingerprint(ticket):
    _check_ticket(ticket)
    return hashlib.sha256(ticket['pairing'].encode('ascii')).hexdigest()

def revoke(current,ticket,*,approved=False):
    """Local denylist, effective only on desktop merge. No remote device wipe."""
    if approved is not True: raise ValueError('Confirme a revogação')
    Profile(current)
    rows=_revoked(current); fingerprint=pairing_fingerprint(ticket)
    if fingerprint not in rows and len(rows)>=1000: raise ValueError('Limite de revogações')
    result=copy.deepcopy(current)
    result['revoked_pairings']=list(dict.fromkeys(rows+[fingerprint]))
    return result

def merge(current, ticket, incoming):
    Profile(current)
    from .transfer import validate_packet
    _check_ticket(ticket); validate_packet(incoming, paired=True)
    if pairing_fingerprint(ticket) in _revoked(current): raise ValueError('Pareamento revogado')
    if {k:v for k,v in incoming.items() if k!='profile'} != {k:v for k,v in ticket.items() if k!='profile'}: raise ValueError('Pareamento divergente')
    p=incoming['profile']; Profile(p)
    if {k:v for k,v in p.items() if k!='mobile_drafts'} != ticket['profile']: raise ValueError('Perfil seletivo modificado')
    drafts=p.get('mobile_drafts',[]); old=current.get('mobile_drafts',[])
    for seq in (drafts,old):
        if not isinstance(seq,list) or len(seq)>200 or any(not isinstance(x,str) or not x.strip() or len(x)>20000 for x in seq): raise ValueError('Rascunhos inválidos')
    result=copy.deepcopy(current); merged=list(dict.fromkeys(old+drafts))
    if len(merged)>200: raise ValueError('Limite de rascunhos')
    result['mobile_drafts']=merged
    return result, digest(current)!=ticket['base']

def main():
    p=argparse.ArgumentParser(); p.add_argument('action',choices=['pair','merge','revoke']); p.add_argument('vault'); p.add_argument('packet'); p.add_argument('ticket',nargs='?'); p.add_argument('--fields',nargs='*',default=[]); a=p.parse_args()
    if a.action!='revoke' and not a.ticket: p.error('Informe caminho do ticket')
    if a.action=='revoke' and a.ticket: p.error('Use revoke COFRE TICKET')
    pw=getpass.getpass('Senha do cofre: '); profile=Profile.open(a.vault,pw)
    if a.action=='revoke':
        ticket=decode(read_bounded(a.packet,LIMIT),pw)
        if input('Revogar importações futuras deste pareamento? Digite SIM: ')!='SIM': return
        result=revoke(profile.data,ticket,approved=True)
        atomic_new(a.vault+'.mobile-backup-'+secrets.token_hex(8),read_bounded(a.vault))
        profile.data=result; profile.save(a.vault,pw); return
    tp=getpass.getpass('Senha de transferência: ')
    if a.action=='pair':
        packet,ticket=pair(profile.data,a.fields)
        atomic_new(a.ticket,encode(ticket,pw)); atomic_new(a.packet,encode(packet,tp))
    else:
        ticket=decode(read_bounded(a.ticket,LIMIT),pw); incoming=decode(read_bounded(a.packet,LIMIT),tp)
        result,conflict=merge(profile.data,ticket,incoming)
        print('Alterações concorrentes preservadas:',conflict,'Total de rascunhos:',len(result['mobile_drafts']))
        if input('Importar apenas rascunhos? Digite SIM: ')!='SIM': return
        # Backup before commit; Profile.save checks the revision again.
        atomic_new(a.vault+'.mobile-backup-'+secrets.token_hex(8),read_bounded(a.vault))
        profile.data=result; profile.save(a.vault,pw)
if __name__=='__main__': main()
