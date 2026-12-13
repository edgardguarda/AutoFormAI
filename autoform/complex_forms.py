"""Local fixture controls only. Never clicks submit or opens a network page."""
from datetime import date
from .security import Permissions
from .semantic import Field, learn, KEYS
from .ai import Engine
from .profile import now
from .sites import adapter

def compatibility(url):
    p=adapter(url)
    return {**p,'feed':p['name'] in ('Greenhouse','Lever','Ashby'),'automation':'fixture_only','homologated':False}

def suggest(session,index,engine=None):
    e=session._entry(index)
    if e.info['value'] or e.info['type'] in ('file','radio','checkbox'): raise ValueError('Campo não elegível')
    f=Field(e.info['label'],e.info['context'],session.site,e.info['type'],e.info['max'],options=tuple(e.info['options']),required=e.info['required'])
    return (engine or Engine()).field(session.profile,f)

def approved_mapping(session,index,key,*,approved=False):
    e=session._entry(index); Permissions(session.profile).check(session.site,e.info,approved)
    if key not in KEYS or e.info['value'] or e.info['type'] in ('file','radio','checkbox'): raise ValueError('Associação inválida')
    f=Field(e.info['label'],e.info['context'],session.site,e.info['type'],e.info['max'],options=tuple(e.info['options']),required=e.info['required'])
    learn(session.profile,f,key)
    return session.scan()

def click_fixture(session,role,label,*,approved=False):
    session._check()
    if not session.fixture or role not in ('button','option'): raise ValueError('Somente componentes locais')
    loc=session.page.get_by_role(role,name=label,exact=True)
    if loc.count()!=1 or not loc.is_visible(): raise ValueError('Elemento ambíguo ou indisponível')
    h=loc.element_handle(); info={'label':label,'type':'fixture_'+role,'id':h.get_attribute('id')}
    Permissions(session.profile).check(session.site,info,approved)
    if not h.evaluate("e=>e.tagName==='BUTTON' && e.type==='button' && e.hasAttribute('data-autoform-test')"): raise ValueError('Componente não autorizado; submissão bloqueada')
    h.click();session._check();session.events.append({'type':info['type'],'status':'revisar','at':now()})
    return session.scan()

def calendar(session,iso,*,approved=False):
    value=date.fromisoformat(iso).isoformat()
    return click_fixture(session,'button','Data '+value,approved=approved)

def attachment_candidates(profile,accept):
    from pathlib import Path
    import mimetypes
    types=[x.strip().lower() for x in accept.split(',') if x.strip()]
    result=[]
    for d in profile.data.get('documents',[]):
        ext=Path(d['name']).suffix.lower(); mime=mimetypes.guess_type(d['name'])[0] or ''
        if 0<d['size']<=10*1024*1024 and (not types or any(t in (ext,mime) or (t.endswith('/*') and mime.startswith(t[:-1])) for t in types)):
            result.append({'id':d['id'],'name':d['name'],'size':d['size'],'kind':d['kind']})
    return result

def vault_attachment(profile,document_id,accept):
    """Return validated original bytes, without exporting to disk."""
    import base64,hashlib
    from pathlib import Path
    rows=[d for d in profile.data.get('documents',[]) if d['id']==document_id]
    if len(rows)!=1 or document_id not in {d['id'] for d in attachment_candidates(profile,accept)}: raise ValueError('Documento incompatível ou ambíguo')
    d=rows[0];name=d['name']
    if not name or name in ('.','..') or '/' in name or '\\' in name or '\x00' in name: raise ValueError('Nome inválido')
    encoded=d['original']
    if len(encoded)>14_000_000: raise ValueError('Documento excede limite')
    raw=base64.b64decode(encoded,validate=True)
    if len(raw)!=d['size'] or hashlib.sha256(raw).hexdigest()!=d['sha256']: raise ValueError('Integridade comprometida')
    return name,raw
