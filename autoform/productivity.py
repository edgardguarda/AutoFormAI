"""Local assistant: explicit intents, no arbitrary tool execution."""
from datetime import datetime, timezone, timedelta
from decimal import Decimal, InvalidOperation
from .core import norm
from .jobs import Jobs
from .career import generate, adapt, confirmed
from .doctor import report

COMMANDS={'painel':'dashboard','mostrar painel':'dashboard','relatorio':'dashboard','pendencias':'tasks','mostrar pendencias':'tasks','entrevistas':'interviews','diagnostico':'diagnostics','gerar curriculo':'curriculo','gerar carta':'carta','gerar resumo':'resumo','preparar entrevista':'prepare','revisar perfil':'quality','o que falta no meu perfil':'quality','documentos vencendo':'expiry','verificar duplicidades':'duplicates','proximos compromissos':'reminders','revisar pareamentos':'pairing_review'}
def intent(text):
    return COMMANDS.get(norm(text).strip(), 'unknown')
def reminders(profile, now=None, hours=24):
    now=now or datetime.now(timezone.utc)
    if now.utcoffset() is None or not 0<=hours<=168: raise ValueError('Prazo inválido')
    out=[]
    for j in Jobs(profile).data:
        for t in j.get('tasks',[]):
            if not t['done'] and t.get('due'):
                dt=datetime.fromisoformat(t['due'])
                if dt<=now+timedelta(hours=hours):out.append({'kind':'task','title':t['title'],'job':j['id'],'at':dt.isoformat(),'overdue':dt<now})
        for i in j.get('interviews',[]):
            dt=datetime.fromisoformat(i['at'])
            if now<=dt<=now+timedelta(hours=hours):out.append({'kind':'interview','title':j['role'],'job':j['id'],'at':dt.isoformat(),'overdue':False})
    return sorted(out,key=lambda x:datetime.fromisoformat(x['at']))
def interview(profile, job_id):
    j=Jobs(profile).get(job_id); f,r=confirmed(profile)
    return {'role':j['role'],'company':j['company'],'questions':['Conte sobre sua trajetória.','Descreva um desafio real usando situação, tarefa, ação e resultado.','Quais competências você possui para esta vaga?','Quais requisitos ainda precisa desenvolver?'],'evidence':[{'id':x['id'],'values':x['values']} for x in r['experiencias']], 'warning':'Não invente resultados; complete lacunas com experiências reais.'}
def compare_offer(salary, benefits, costs, hours):
    try: s,b,c,h=map(lambda x:Decimal(str(x)),(salary,benefits,costs,hours))
    except InvalidOperation:raise ValueError('Valores inválidos') from None
    if not all(x.is_finite() and 0<=x<=Decimal("1000000000") for x in (s,b,c,h)) or h<Decimal("0.01"):raise ValueError('Valores inválidos')
    total=s+b-c
    return {'monthly_comparable':str(total.quantize(Decimal('.01'))),'hourly_comparable':str((total/h).quantize(Decimal('.01'))),'warning':'Estimativa mensal na mesma moeda; não calcula tributos nem remuneração líquida.'}
def settings(profile, hours):
    if type(hours) is not int or not 0<=hours<=168:raise ValueError('Intervalo inválido')
    profile.data.setdefault('productivity_settings',{})['reminder_hours']=hours

def execute(profile, command, job_id=None, limit=None):
    action=intent(command); jobs=Jobs(profile)
    if action=='dashboard':return jobs.report()
    if action=='tasks':return [{'job':j['id'],**t} for j in jobs.data for t in j.get('tasks',[]) if not t['done']]
    if action=='interviews':return [{'job':j['id'],**i} for j in jobs.data for i in j.get('interviews',[])]
    if action=='diagnostics':return report()
    if action=='reminders':return reminders(profile,hours=profile.data.get('productivity_settings',{}).get('reminder_hours',24))
    if action=='pairing_review':
        from .mobile_sync import _revoked
        return {'revoked_count':len(_revoked(profile.data)),'warning':'Bloqueio local; backups antigos podem reverter revogações.'}
    if action=='duplicates':
        from .quality import document_duplicates
        return document_duplicates(profile)
    if action in ('quality','expiry'):
        from .quality import review_profile
        r=review_profile(profile)
        return r if action=='quality' else [x for x in r['findings'] if x['key']=='certificados' and 'days' in x]
    if action=='prepare':return interview(profile,job_id)
    if action in ('curriculo','carta','resumo'):
        d=jobs.draft(job_id,action) if job_id else generate(profile,action)
        return (adapt(d,limit)[0] if limit is not None else d).text
    raise ValueError('Comando não reconhecido. Escolha uma ação disponível.')
