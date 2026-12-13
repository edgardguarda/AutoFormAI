"""Interpretador local explicável. Não gera fatos nem envia formulários."""
from dataclasses import dataclass
from datetime import date, datetime, timezone, timedelta
from urllib.parse import urlsplit
from .core import norm, ALIASES, valid
from .profile import CATALOG, now

EXTRA = {'nome_completo':['nome civil','qual e seu nome completo','como voce se chama'], 'cidade':['em qual cidade voce mora','qual sua cidade','municipio de residencia'], 'endereco':['endereco','qual seu endereco residencial','residential address'], 'estado':['uf','estado de residencia','state of residence'], 'resumo':['sobre voce','quem e voce profissionalmente','fale um pouco sobre voce','professional summary'], 'cargo':['cargo pretendido','qual cargo deseja','desired position'], 'competencias':['competencias','habilidades','quais suas habilidades','skills'], 'idiomas':['quais idiomas fala','languages'], 'disponibilidade':['quando pode comecar','disponibilidade para inicio','availability'], 'salario':['expectativa salarial','salary expectation','qual sua pretensao salarial'], 'email':['endereco de email','qual seu email'], 'telefone':['numero de contato','numero de celular'], 'nascimento':['quando nasceu','birth date']}
EXTRA["email"] += ["endereco eletronico", "email para contato", "contact email"]
EXTRA["telefone"] += ["telefone para contato", "contact number"]
EXTRA["cargo"] += ["posicao desejada", "qual funcao pretende exercer"]
EXTRA["competencias"] += ["conhecimentos tecnicos", "technical skills"]
EXTRA.update({'modalidade':['modalidade desejada','modalidade de trabalho desejada','preferred work arrangement'], 'tipo_contrato':['tipo de contrato desejado','preferred contract type'], 'jornada':['jornada desejada','jornada de trabalho desejada','preferred working hours']})
KEYS = {k for group in CATALOG.values() for k,_ in group} | set(ALIASES)
SENSITIVE = {'cpf','nascimento','endereco','salario','cep','telefone','email'}
@dataclass(frozen=True)
class Field:
    label: str
    context: str = ''
    site: str = ''
    field_type: str = 'text'
    max_length: int | None = None
    date_format: str = 'iso'
    options: tuple = ()
    required: bool = False

def origin(site):
    if not site: return ''
    u=urlsplit(site)
    if u.scheme not in ('https','http') or not u.hostname or u.username or u.password: raise ValueError('Informe URL HTTP(S) válida')
    host=u.hostname.lower(); host=f'[{host}]' if ':' in host else host
    return f'{u.scheme}://{host}:{u.port if u.port is not None else (443 if u.scheme=="https" else 80)}'

def signature(f):
    return [origin(f.site),norm(f.label),norm(f.context),f.field_type,f.date_format,f.max_length,list(f.options)]

def third_party(f):
    text=' '+norm(f.label)+' '+norm(f.context)+' '
    terms=('mae','pai','conjuge','dependente','recrutador','referencia','supervisor','gestor','responsavel','representante','emergencia','fiador','mother','father','spouse','dependent','recruiter','reference','manager','guardian','emergency contact','nome da empresa','company name','employer address','endereco da empresa')
    return any(' '+term+' ' in text for term in terms)

def protected_field(f):
    """Never learn or send credential/payment labels to a model."""
    text=' '+norm(f.label)+' '+norm(f.context)+' '
    terms=('senha','password','passcode','otp','token','codigo de verificacao','verification code','codigo de seguranca','security code','cvv','cvc','cartao de credito','credit card','card number','numero do cartao','chave pix','bank account','conta bancaria','pin','one time code','one time password','codigo de autenticacao','authentication code','api key','chave de api','routing number','iban','card expiry','validade do cartao','numero da conta bancaria')
    return f.field_type in ('password','hidden') or any(' '+term+' ' in text for term in terms)

def nonpersonal_location(f):
    q,c=norm(f.label),norm(f.context)
    personal_keys=('nome_completo','primeiro_nome','sobrenome','email','telefone','cpf','cep','nascimento','cidade','estado','endereco')
    labels={'nome','cidade','city','municipio','estado','state','uf','endereco','address'} | {norm(a) for k in personal_keys for a in ALIASES.get(k,[])+EXTRA.get(k,[])}
    return q in labels and any(' '+x+' ' in ' '+c+' ' for x in ('local de trabalho','localizacao da vaga','empresa','employer','work location','company','vaga desejada'))

def learn(profile,f,key):
    if nonpersonal_location(f): raise ValueError('Local da vaga ou empresa exige revisão manual')
    if protected_field(f): raise ValueError('Campo de credencial ou pagamento bloqueado')
    if third_party(f): raise ValueError('Campo de terceiro não pode ser memorizado para o perfil pessoal')
    if not f.site or not norm(f.label) or key not in KEYS: raise ValueError('Site, campo e associação válida são necessários')
    sig=signature(f)
    rows=profile.data.setdefault('semantic_memory',[])
    if not isinstance(rows,list) or any(not isinstance(r,dict) or 'signature' not in r for r in rows): raise ValueError('Memória inválida; revise o cofre')
    kept=[r for r in rows if r['signature']!=sig]
    if len(kept)>=5000: raise ValueError('Limite de associações; revogue registros antigos')
    rows[:]=kept
    rows.append(dict(signature=sig,key=key,at=now()))
    profile.data['history'].append(dict(action='semantic_learn',key=key,at=now()))

def forget(profile,f,*,approved=False):
    if approved is not True or not f.site: raise ValueError('Confirme a revogação para este site')
    sig=signature(f); rows=profile.data.get('semantic_memory',[])
    if not isinstance(rows,list) or any(not isinstance(r,dict) or 'signature' not in r for r in rows): raise ValueError('Memória inválida; revise o cofre')
    kept=[r for r in rows if r['signature']!=sig]; n=len(rows)-len(kept)
    if n:
        rows[:]=kept; profile.data['history'].append(dict(action='semantic_forget',key=origin(f.site),at=now()))
    return n

def identify(profile,f):
    q,c=norm(f.label),norm(f.context)
    if protected_field(f): return [], "campo protegido"
    if third_party(f): return [], "possivel terceiro"
    if nonpersonal_location(f): return [], "contexto nao pessoal"
    rows=profile.data.get('semantic_memory',[])
    if f.site and isinstance(rows,list):
        for r in reversed(rows[-5000:]):
            if not isinstance(r,dict) or r.get('signature')!=signature(f) or r.get('key') not in KEYS: continue
            try:
                age=datetime.now(timezone.utc)-datetime.fromisoformat(r['at'])
                if timedelta(0)<=age<=timedelta(days=365): return [r['key']], 'memoria confirmada'
            except (KeyError,TypeError,ValueError): pass
    if q=='nome':
        return (['nome_completo'],'contexto pessoal') if any(x in c for x in ('dados pessoais','identificacao','candidato')) and not any(x in c for x in ('empresa','referencia','mae','pai')) else ([], 'nome ambiguo')
    if q in ('quem e voce','fale sobre voce'):
        return (['resumo'],'contexto profissional') if any(x in c for x in ('profissional','carreira','candidatura')) else ([], 'contexto insuficiente')
    if q in ('onde mora','onde voce mora','localidade'): return (['cidade','endereco'],'granularidade ambigua')
    candidates=[k for k in KEYS if q in {norm(a) for a in ALIASES.get(k,[])+EXTRA.get(k,[])}]
    return sorted(candidates),'equivalencia semantica por regras'

def resolve(profile,f):
    if f.max_length is not None and f.max_length<0: raise ValueError('Limite negativo')
    keys,reason=identify(profile,f)
    base=dict(candidates=keys,reason=reason)
    if len(keys)!=1:return dict(base,status='revisar')
    k=keys[0]; base['key']=k
    if f.field_type=='file' or k=='curriculo': return dict(base,status='revisar_anexo')
    fact=profile.facts().get(k)
    if not fact or not fact.confirmed or not fact.source.strip(): return dict(base,status='pendente')
    v=fact.value
    if not valid(k,v):return dict(base,status='invalido')
    if f.field_type in ('checkbox','radio','select'):
        matches=[o for o in f.options if norm(o)==norm(v)]
        if len(matches)!=1:return dict(base,status='revisar',reason='opcao sem correspondencia unica')
        v=matches[0]
    elif f.field_type=='date' and k!='nascimento':return dict(base,status='revisar',reason='data sem regra definida')
    elif k=='nascimento':
        formats={'iso':'%Y-%m-%d','br':'%d/%m/%Y','us':'%m/%d/%Y'}
        if f.date_format not in formats:return dict(base,status='revisar')
        v=date.fromisoformat(v).strftime(formats['iso' if f.field_type=='date' else f.date_format])
    elif f.field_type not in ('text','textarea','email','tel','number'):return dict(base,status='revisar',reason='tipo nao suportado')
    if f.field_type=='number':
        import re
        if not re.fullmatch(r'-?\d+(\.\d+)?',v):return dict(base,status='revisar',reason='numero precisa de formato explicito')
    if f.max_length is not None and len(v.encode('utf-16-le'))//2>f.max_length:return dict(base,status='adaptar',reason='limite excedido; nao truncar fatos')
    return dict(base,status='revisar' if k in SENSITIVE or f.field_type=='checkbox' else 'sugerido',value=v,source=fact.source)

def audit(profile):
    issues=[]; facts=profile.facts()
    for k,f in facts.items():
        if not f.confirmed: issues.append(dict(key=k,issue='nao confirmado'))
        elif not valid(k,f.value):issues.append(dict(key=k,issue='formato invalido'))
    full=facts.get('nome_completo'); first=facts.get('primeiro_nome'); last=facts.get('sobrenome')
    if full and full.confirmed:
        for key,part in [('primeiro_nome',first),('sobrenome',last)]:
            if part and part.confirmed and not (' '+norm(part.value)+' ') in (' '+norm(full.value)+' '):issues.append(dict(key=key,issue='divergencia com nome completo'))
    for kind,records in profile.data['records'].items():
        for r in records:
            if not r['confirmed']:issues.append(dict(key=kind,record=r['id'],issue='registro nao confirmado'))
            try:
                a,b=[date.fromisoformat(v) if v else None for v in r['values'][2:4]]
                if a and b and a>b:issues.append(dict(key=kind,record=r['id'],issue='periodo invertido'))
                if kind=='experiencias' and a and a>date.today():issues.append(dict(key=kind,record=r['id'],issue='inicio futuro'))
                birth=facts.get('nascimento')
                if kind=='experiencias' and a and birth and birth.confirmed and valid('nascimento',birth.value) and a<date.fromisoformat(birth.value):issues.append(dict(key=kind,record=r['id'],issue='inicio anterior ao nascimento'))
            except ValueError:issues.append(dict(key=kind,record=r['id'],issue='data invalida'))
    return issues
