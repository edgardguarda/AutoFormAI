"""Local review tools. Findings are advisory; never confirm or transmit data."""
from datetime import date
import re
from .core import norm
from .profile import CATALOG
from .semantic import audit
from .career import evidence, tokens

# Deliberately small, transparent equivalence dictionary; not learned embeddings.
GROUPS=(('curriculo','resume','cv'),('logistica','logistics'),('estoque','inventario','inventory'),('atendimento','customer service'),('planilha','spreadsheet'),('contabilidade','accounting'),('certificado','certificate'),('compras','procurement'),('lideranca','leadership'))
def concepts(text):
    t=' '+norm(text)+' '; result=set()
    for group in GROUPS:
        if any(' '+term+' ' in t for term in group): result.add(group[0])
    return result

def review_profile(profile, *, today=None):
    today=today or date.today(); findings=list(audit(profile)); facts=profile.data['facts']
    missing=[k for items in CATALOG.values() for k,_ in items if not facts.get(k,{}).get('confirmed')]
    for k,f in facts.items():
        try: age=(today-date.fromisoformat(f['updated'][:10])).days
        except (KeyError,TypeError,ValueError): age=None
        if age is None: findings.append(dict(key=k,issue='data de atualização ausente ou inválida'))
        elif age<0: findings.append(dict(key=k,issue='atualização no futuro'))
        elif age>180 and k in ('telefone','email','endereco','cidade','cargo','salario','disponibilidade'): findings.append(dict(key=k,issue='revisar atualidade (mais de 180 dias)'))
    for r in profile.data['records']['certificados']:
        try:
            end=date.fromisoformat(r['values'][3]); days=(end-today).days
            if days<=30: findings.append(dict(key='certificados',record=r['id'],issue='validade expirada' if days<0 else 'validade próxima',days=days))
        except (ValueError,TypeError): pass
    for kind, rows in profile.data['records'].items():
        seen=set()
        for r in rows:
            sig=tuple(norm(v) for v in r['values'][:4])
            if sig in seen: findings.append(dict(key=kind,record=r['id'],issue='possível registro duplicado'))
            seen.add(sig)
    proposals={}
    for doc in profile.data.get('documents',[]):
        for p in doc.get('proposals',[]):
            if p.get('valid') and p.get('status')=='pendente': proposals.setdefault(p['key'],set()).add(norm(p['value']))
    for k,values in proposals.items():
        if len(values)>1 or (k in facts and facts[k]['confirmed'] and any(v!=norm(facts[k]['value']) for v in values)):
            findings.append(dict(key=k,issue='divergência documental; revisar origens'))
    return {'missing':missing,'findings':findings,'confirmed':sum(f['confirmed'] for f in facts.values()),'documents':len(profile.data.get('documents',[]))}

def requirement_review(profile, requirements):
    """Exact phrase evidence; absence of match is not absence of skill."""
    if not isinstance(requirements,list) or len(requirements)>100 or any(not isinstance(x,str) or len(x)>500 or not norm(x) for x in requirements): raise ValueError('Requisitos inválidos')
    corpus={}
    for ref,row in evidence(profile).items():
        if ref.startswith('record:') or ref in ('fact:competencias','fact:idiomas','fact:resumo'):
            corpus[ref]=' '.join(row.get('values',[])) if 'values' in row else row['value']
    out=[]
    for req in requirements:
        refs=[ref for ref,t in corpus.items() if ' '+norm(req)+' ' in ' '+norm(t)+' ']
        related=[ref for ref,t in corpus.items() if ref not in refs and concepts(req)&concepts(t)]
        out.append({'requirement':req,'status':'menção textual' if refs else 'revisar equivalência' if related else 'não localizado','refs':refs,'related':related})
    return out

def document_duplicates(profile):
    """Same normalized nonempty text is a review hint, never automatic deletion."""
    groups={}
    import hashlib
    for d in profile.data.get('documents',[]):
        t=norm(d.get('text',''))
        if len(t)>=20: groups.setdefault(hashlib.sha256(t.encode()).hexdigest(),[]).append(d['id'])
    return [ids for ids in groups.values() if len(ids)>1]


def custom_field(profile, key, value, source, *, confirmed=False):
    """Personal extensions, never part of default form or selective sync mappings."""
    if not isinstance(key,str) or not re.fullmatch(r'[a-z][a-z0-9_]{0,47}',key): raise ValueError('Identificador: letras minúsculas, números e sublinhado (até 48 caracteres)')
    if not isinstance(value,str) or not isinstance(source,str) or len(value)>4000 or len(source)>500: raise ValueError('Campo personalizado excede limite')
    field='custom_'+key
    if field not in profile.data['facts'] and sum(k.startswith('custom_') for k in profile.data['facts'])>=100: raise ValueError('Limite de 100 campos personalizados')
    profile.set_fact(field,value,source,confirmed)
    return field

def demo_profile():
    from .profile import Profile
    p=Profile()
    for key,value in [('nome_completo','Pessoa Exemplo'),('cargo','Auxiliar de logística'),('competencias','Excel intermediário; Controle de estoque'),('modalidade','presencial')]:
        p.set_fact(key,value,'Demonstração fictícia',True)
    p.add_record('experiencias',['Empresa Fictícia','Auxiliar','2020-01-01','2022-01-01','Organização de estoque'],'Demonstração fictícia',True)
    return p

def preference_review(profile, job):
    f=profile.facts(); out={}
    for field,jkey in [('modalidade','mode'),('cidade','location')]:
        fact=f.get(field); val=job.get(jkey)
        out[field]='não informado' if not fact or not fact.confirmed or not val else 'correspondência textual' if norm(fact.value)==norm(val) else 'revisar diferença'
    return out
