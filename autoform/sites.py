"""Local site maps. No inferred mapping is executed without review."""
import hashlib, json
from urllib.parse import urlsplit
from .core import norm
from .profile import now
from .semantic import origin

REGISTRY = {
 'LinkedIn': ('linkedin.com',), 'Indeed': ('indeed.com','indeed.com.br'),
 'Gupy': ('gupy.io',), 'InfoJobs': ('infojobs.com.br',), 'Catho': ('catho.com.br',),
 'Vagas.com.br': ('vagas.com.br',), 'Workday': ('myworkdayjobs.com',),
 'Greenhouse': ('greenhouse.io',), 'Lever': ('lever.co',), 'Glassdoor': ('glassdoor.com','glassdoor.com.br'),
 'Pandapé': ('pandape.computrabajo.com','pandape.com.br'), 'Sólides': ('solides.com.br',),
 'BNE': ('bne.com.br',), 'SmartRecruiters': ('smartrecruiters.com',),
 'SuccessFactors': ('successfactors.com','successfactors.eu'), 'Taleo': ('taleo.net',),
 'Emprega Brasil': ('empregabrasil.mte.gov.br',), 'Abler': ('abler.com.br',), 'Ashby': ('ashbyhq.com',),
}

def adapter(url):
    host=(urlsplit(url).hostname or '').lower().rstrip('.')
    name=next((n for n,ds in REGISTRY.items() if any(host==d or host.endswith('.'+d) for d in ds)), 'Universal')
    local=host in ('localhost','127.0.0.1','::1')
    return {'name':name,'mode':'fixture' if local else 'assistance_only' if name in ('LinkedIn','Indeed') else 'permission_required','live_verified':False}

# Never store field values, HTML, credentials, query strings or file paths.
def descriptor(info):
    return {k:info.get(k) for k in ('label','context','type','max','required','options','multiple','accept','name','id','pattern','min','maxValue','step')}

def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def fingerprint(fields):
    return digest(sorted(digest(descriptor(i)) for i in fields))

def semantic_shape(i):
    d=descriptor(i); d.pop('id'); d.pop('name'); d['label']=norm(d['label'] or ''); d['context']=norm(d['context'] or '')
    return d

def compare(old,new):
    remaining=list(range(len(new))); matches=[]; removed=[]; ambiguous=[]
    for oi,a in enumerate(old):
        exact=[j for j in remaining if descriptor(a)==descriptor(new[j])]
        candidates=exact or [j for j in remaining if semantic_shape(a)==semantic_shape(new[j]) and norm(a.get('label') or '')]
        # Require uniqueness on both sides, even when IDs were duplicated.
        if len(candidates)==1 and sum(semantic_shape(x)==semantic_shape(a) for x in old)==1 and sum(semantic_shape(x)==semantic_shape(new[candidates[0]]) for x in new)==1:
            j=candidates[0];remaining.remove(j);matches.append({'old':oi,'new':j,'status':'unchanged' if exact else 'repair_candidate'})
        elif candidates: ambiguous.append(oi)
        else: removed.append(oi)
    return {'matches':matches,'removed':removed,'added':remaining,'ambiguous':ambiguous}

class SiteMemory:
    def __init__(self,profile): self.profile=profile
    def key(self,url,form):
        # Form identifier is explicitly supplied by user; no sensitive URL path saved.
        if not form.strip(): raise ValueError('Informe identificador do formulário.')
        return origin(url)+'|'+digest(form.strip())
    def versions(self,url,form): return self.profile.data.get('site_maps',{}).get(self.key(url,form),[])
    def save(self,url,form,fields,*,approved=False):
        if not approved: raise ValueError('Confirme o registro do mapa.')
        rows=self.profile.data.setdefault('site_maps',{}).setdefault(self.key(url,form),[])
        clean=[descriptor(i) for i in fields]; fp=fingerprint(clean)
        if rows and rows[-1]['fingerprint']==fp:return rows[-1]
        item={'version':len(rows)+1,'at':now(),'fingerprint':fp,'fields':clean,'diff':compare(rows[-1]['fields'],clean) if rows else None}
        rows.append(item);self.profile.data['history'].append({'action':'site_map','key':origin(url),'at':now()});return item
    def report(self,url,form):
        rows=self.versions(url,form)
        return {**adapter(url),'origin':origin(url),'versions':len(rows),'fields':len(rows[-1]['fields']) if rows else 0,'last_diff':rows[-1]['diff'] if rows else None}

def diagnose(validity):
    rules={'valueMissing':'Preencha o campo obrigatório.','typeMismatch':'Confira o tipo de informação.','patternMismatch':'Confira a máscara exigida.','tooLong':'Reduza o texto sem perder fatos.','tooShort':'Complete com informação confirmada.','rangeUnderflow':'Confira o valor mínimo.','rangeOverflow':'Confira o valor máximo.','stepMismatch':'Confira o intervalo aceito.','badInput':'Confira o formato.','customError':'Revise a regra específica do site.'}
    return [v for k,v in rules.items() if validity.get(k)] or ([] if validity.get('valid') else ['Revise o campo manualmente.'])
