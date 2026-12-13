"""Read-only public job feeds; no profile data leaves the device."""
import copy, json, re, urllib.request
from html.parser import HTMLParser
from .ai import NoRedirect
from .jobs import Jobs

ENDPOINTS={'Greenhouse':'https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true','Lever':'https://api.lever.co/v0/postings/{}?mode=json','Ashby':'https://api.ashbyhq.com/posting-api/job-board/{}'}
class Plain(HTMLParser):
    def __init__(self): super().__init__(convert_charrefs=True); self.parts=[]
    def handle_data(self,data): self.parts.append(data)
def plain(value):
    p=Plain(); p.feed(str(value or '')); return ' '.join(' '.join(p.parts).split())[:50000]
def endpoint(provider,board):
    if provider not in ENDPOINTS or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}',board): raise ValueError('Fonte ou identificador inválido')
    return ENDPOINTS[provider].format(board)
def fetch(provider,board,*,authorized=False):
    if authorized is not True: raise ValueError('Autorize a consulta à fonte pública')
    req=urllib.request.Request(endpoint(provider,board),headers={'Accept':'application/json','User-Agent':'AutoFormAI/1.9'},method='GET')
    with urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open(req,timeout=20) as r: raw=r.read(5_000_001)
    if len(raw)>5_000_000: raise ValueError('Resposta excede 5 MB')
    from .safeio import strict_json
    return strict_json(raw)
def normalize(provider,payload,company):
    if provider not in ENDPOINTS or not company.strip(): raise ValueError('Informe fonte e empresa')
    rows=payload if provider=='Lever' else payload['jobs']
    if not isinstance(rows,list) or len(rows)>2000: raise ValueError('Lista inválida ou extensa')
    result=[]
    for j in rows:
        if provider=='Greenhouse': title,url,desc,loc,mode=j['title'],j['absolute_url'],j.get('content'),j.get('location',{}).get('name',''),''
        elif provider=='Lever': title,url,desc,loc,mode=j['text'],j['hostedUrl'],j.get('descriptionPlain') or j.get('description'),j.get('categories',{}).get('location',''),j.get('workplaceType','')
        else:
            if j.get('isListed') is False: continue
            title,url,desc,loc,mode=j['title'],j['jobUrl'],j.get('descriptionPlain') or j.get('descriptionHtml'),j.get('location',''),j.get('workplaceType','')
        result.append(dict(role=title,company=company,url=url,description=plain(desc),location=loc or '',mode=mode or '',source=provider))
    return result
def ingest(profile,provider,payload,company,*,authorized=False):
    if authorized is not True: raise ValueError('Autorize a importação')
    staged=copy.deepcopy(profile); store=Jobs(staged); count=0
    for row in normalize(provider,payload,company): count+=store.add(**row,authorized=True)[1]
    Jobs(profile).data[:]=store.data
    return count
