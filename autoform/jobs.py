"""Local opportunity tracker. Search is over user-imported authorized sources."""
import csv, copy, json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from uuid import uuid4
from .profile import now
from .core import norm
from .career import analyze, generate, archive

STATES={'salva':{'preparada','descartada','enviada'},'preparada':{'enviada','descartada'},'enviada':{'entrevista','recusada','oferta','retirada'},'entrevista':{'entrevista','oferta','recusada','retirada'},'oferta':{'aceita','retirada'},'aceita':set(),'recusada':set(),'retirada':set(),'descartada':{'salva'}}
def canonical(url):
    p=urlsplit(url.strip())
    if p.scheme!='https' or not p.hostname or p.username or p.password: raise ValueError('Informe uma URL HTTPS válida, sem credenciais')
    return urlunsplit(('https',p.netloc.lower(),p.path.rstrip('/') or '/',urlencode(sorted((k,v) for k,v in parse_qsl(p.query,keep_blank_values=True) if not k.lower().startswith('utm_'))),''))
def key(*parts): return tuple(norm(str(p)) for p in parts)
def alerts(job):
    text=norm(job['description']); return [label for term,label in [('taxa de inscricao','Possível cobrança'),('pagamento antecipado','Possível pagamento antecipado'),('senha bancaria','Solicitação de credencial'),('pix para','Possível cobrança por Pix')] if term in text]
class Jobs:
    def __init__(self,profile): self.profile=profile; self.data=profile.data.setdefault('jobs',[])
    def get(self,id):
        for j in self.data:
            if j['id']==id:return j
        raise ValueError('Vaga inexistente')
    def add(self,*,role,company,url,description,location='',mode='',salary=None,source,authorized=False):
        if authorized is not True: raise ValueError('Confirme a autorização para importar a fonte')
        role,company,description,source=(str(x).strip() for x in (role,company,description,source))
        if not all((role,company,description,source)):raise ValueError('Informe cargo, empresa, descrição e fonte')
        u=canonical(url)
        if salary not in (None,''):
            import math
            salary=float(salary)
            if not math.isfinite(salary) or salary<0:raise ValueError('Salário inválido')
        else:salary=None
        for j in self.data:
            if j['url']==u:return j['id'],False
        j=dict(id=str(uuid4()),role=role,company=company,url=u,description=description,location=location,mode=mode,salary=salary,source=source,status='salva',created=now(),events=[],interviews=[],documents=[])
        self.data.append(j);return j['id'],True
    def import_csv(self,path,*,authorized=False):
        if authorized is not True:raise ValueError('Confirme autorização da fonte')
        from .safeio import regular_read
        import io
        raw=regular_read(path,5_000_000)
        staged=copy.deepcopy(self.profile); store=Jobs(staged); count=0
        with io.StringIO(raw.decode('utf-8-sig'),newline='') as f:
            for row in csv.DictReader(f):
                if set(row)-{'role','company','url','description','location','mode','salary','source'}:raise ValueError('Colunas desconhecidas')
                _,added=store.add(**row,authorized=True);count+=added
        self.data[:]=store.data;return count
    def duplicates(self,id):
        j=self.get(id);return [x['id'] for x in self.data if x['id']!=id and key(x['role'],x['company'],x['location'])==key(j['role'],j['company'],j['location'])]
    def search(self,query='',location='',mode='',min_salary=None,*,status=None,related=False):
        if status is not None and status not in STATES: raise ValueError('Situação inválida')
        if min_salary is not None:
            import math
            if type(min_salary) not in (int,float) or not math.isfinite(min_salary) or min_salary<0: raise ValueError('Salário mínimo inválido')
        from .quality import GROUPS
        q=norm(query); alternatives={q}
        if related is True:
            for group in GROUPS:
                if q in group: alternatives.update(group)
        results=[]
        for j in self.data:
            if status is not None and j['status']!=status:continue
            corpus=norm(' '.join(j[k] for k in ('role','company','description')))
            if q not in corpus and not any(' '+a+' ' in ' '+corpus+' ' for a in alternatives-{q}):continue
            if norm(location) not in norm(j['location']) or (mode and norm(mode)!=norm(j['mode'])):continue
            if min_salary is not None and (j['salary'] is None or j['salary']<min_salary):continue
            a=analyze(self.profile,j['description']);results.append(dict(job=copy.deepcopy(j),analysis=a,alerts=alerts(j)))
        from .quality import preference_review
        for result in results: result['preferences']=preference_review(self.profile,result['job'])
        # Preserve lexical ranking; use explicit preference matches as tie-breakers only.
        return sorted(results,key=lambda x:(x['analysis']['coverage'] if x['analysis']['coverage'] is not None else -1,sum(v=='correspondência textual' for v in x['preferences'].values())),reverse=True)
    def transition(self,id,status,*,confirmed=False,note=''):
        j=self.get(id)
        if confirmed is not True or status not in STATES[j['status']]:raise ValueError('Transição inválida ou não confirmada')
        j['events'].append(dict(at=now(),previous=j['status'],status=status,note=note));j['status']=status
    def interview(self,id,when,details=''):
        dt=datetime.fromisoformat(when)
        if dt.utcoffset() is None:raise ValueError('Informe data com fuso horário (ISO 8601)')
        self.get(id)['interviews'].append(dict(at=dt.isoformat(),details=details))
    def add_task(self,id,title,due=None):
        title=title.strip()
        if not title:raise ValueError('Informe a pendência')
        if due:
            dt=datetime.fromisoformat(due)
            if dt.utcoffset() is None:raise ValueError('Prazo deve incluir fuso horário')
            due=dt.isoformat()
        task=dict(id=str(uuid4()),title=title,due=due,done=False,created=now())
        self.get(id).setdefault('tasks',[]).append(task)
        return task['id']
    def complete_task(self,id,task_id):
        for task in self.get(id).get('tasks',[]):
            if task['id']==task_id:
                task['done']=True;task['completed']=now();return
        raise ValueError('Pendência inexistente')
    def web_target(self,id):
        from .sites import adapter
        j=self.get(id); policy=adapter(j['url'])
        return {'url':j['url'],'policy':policy,'automation_verified':False}
    def draft(self,id,kind):
        j=self.get(id);return generate(self.profile,kind,vacancy=j['description'],company=j['company'],role=j['role'])
    def prepare(self,id,*,approved=False):
        if approved is not True:raise ValueError('Revise os documentos antes de arquivar')
        j=self.get(id)
        if j['status'] not in ('salva','preparada'):raise ValueError('Vaga não está em preparação')
        meta=dict(vacancy=j['description'],company=j['company'],role=j['role'])
        for kind in ('curriculo','carta'):
            r=archive(self.profile,self.draft(id,kind),**meta);j['documents'].append(r['id'])
        if j['status']=='salva':self.transition(id,'preparada',confirmed=True)
    def report(self):
        return dict(total=len(self.data),statuses={s:sum(j['status']==s for j in self.data) for s in STATES},interviews=sum(len(j['interviews']) for j in self.data),pending_tasks=sum(not t['done'] for j in self.data for t in j.get('tasks',[])),potential_duplicates=sum(bool(self.duplicates(j['id'])) for j in self.data))
    def export(self,path):
        from .safeio import publish
        publish(path,json.dumps({'summary':self.report(),'jobs':self.data},ensure_ascii=False,indent=2,allow_nan=False).encode('utf-8'))
