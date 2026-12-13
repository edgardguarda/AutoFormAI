"""Núcleo experimental: regras determinísticas, sem chamadas externas."""
import re, unicodedata
from datetime import date
from dataclasses import dataclass

def norm(s):
    return ' '.join(re.sub(r'[^a-z0-9 ]',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())

ALIASES = {
 'nome_completo': ['nome completo','full name','nome do candidato'],
 'primeiro_nome': ['primeiro nome','first name'],
 'sobrenome': ['sobrenome','last name'],
 'email': ['email','e mail','correio eletronico'],
 'telefone': ['telefone','celular','phone','whatsapp'],
 'cidade': ['cidade','municipio','city','cidade onde mora'],
 'endereco': ['endereco completo','endereco residencial','logradouro e numero'],
 'nascimento': ['data de nascimento','date of birth','nascimento'],
 'cpf': ['cpf','cadastro de pessoas fisicas'],
 'cep': ['cep','codigo postal','postal code'],
 'salario': ['pretensao salarial','salario desejado','quanto deseja ganhar'],
 'resumo': ['resumo profissional','fale sobre sua trajetoria','apresentacao profissional','conte sobre sua experiencia'],
 'linkedin': ['perfil linkedin','linkedin profile','url linkedin'],
 'curriculo': ['curriculo','resume','cv','anexar curriculo'],
}
@dataclass(frozen=True)
class Fact:
    value: str
    source: str
    confirmed: bool = False

def valid(key,value):
    if not value.strip(): return False
    if key=='email': return bool(re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',value))
    if key=='nascimento':
        try: return date.fromisoformat(value)<=date.today()
        except ValueError: return False
    if key=='cep': return bool(re.fullmatch(r'\d{5}-?\d{3}',value))
    if key=='cpf':
        if not re.fullmatch(r'\d{11}|\d{3}\.\d{3}\.\d{3}-\d{2}',value): return False
        n=re.sub(r'\D','',value)
        return len(set(n))>1 and all(int(n[i])==(sum(int(n[j])*(i+1-j) for j in range(i))*10%11)%10 for i in (9,10))
    return True

def suggest(label, facts, *, context='', max_length=None, field_type='text', date_format='iso'):
    from .semantic import Field, protected_field, third_party, nonpersonal_location
    f=Field(label,context,field_type=field_type)
    if protected_field(f) or third_party(f) or nonpersonal_location(f): return {'status':'revisar','reason':'campo protegido ou contexto não pessoal'}
    q=norm(label); c=norm(context)
    keys=[k for k,a in ALIASES.items() if q in a]
    if q=='nome' and ('dados pessoais' in c or 'identificacao' in c): keys=['nome_completo']
    if q=='quem e voce' and 'profissional' in c: keys=['resumo']
    if len(keys)!=1: return {'status':'revisar','reason':'campo ambiguo ou desconhecido'}
    k=keys[0]; f=facts.get(k)
    if not f or not f.confirmed or not f.source.strip(): return {'status':'pendente','key':k}
    if not valid(k,f.value): return {'status':'invalido','key':k}
    v=f.value
    if k=='curriculo' or field_type=='file': return {'status':'revisar_anexo','key':k}
    if k=='nascimento':
        if date_format not in ('iso','br'): return {'status':'revisar','key':k,'reason':'formato desconhecido'}
        if date_format=='br' and field_type!='date': v=date.fromisoformat(v).strftime('%d/%m/%Y')
    if max_length is not None and len(v)>max_length: return {'status':'adaptar','key':k,'reason':'limite excedido; nao truncar fatos'}
    return {'status':'revisar' if k in ('cpf','salario','nascimento','endereco') else 'sugerido','key':k,'value':v,'source':f.source}
