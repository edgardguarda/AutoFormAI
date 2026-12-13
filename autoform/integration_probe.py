"""Explicit opt-in diagnostics. Never reads the vault or writes credentials/results from APIs."""
import argparse, json, shutil, socket, subprocess, sys, struct
from .connectors import fetch, ingest, ENDPOINTS
from .profile import Profile
from .ai import Provider, cosine
from .google_read import request, SCOPES
from .google_oauth import authorize
from .native_host import MAX

def native_probe():
    payload=json.dumps({'op':'ping'}).encode()
    result=subprocess.run([sys.executable,'-m','autoform.native_host'],input=struct.pack('=I',len(payload))+payload,capture_output=True,timeout=10,check=True)
    raw=result.stdout
    if len(raw)<4 or struct.unpack('=I',raw[:4])[0]!=len(raw)-4: raise ValueError('Frame inválido')
    if json.loads(raw[4:])!={'ok':True,'protocol':1,'mode':'metadata_only'}: raise ValueError('Resposta inesperada')
    return {'status':'real_local','mode':'metadata_only'}

def jobs_probe(provider,board,*,consent=False):
    if consent is not True: raise ValueError('Consentimento obrigatório')
    data=fetch(provider,board,authorized=True)
    p=Profile(); count=ingest(p,provider,data,'Empresa de teste',authorized=True)
    return {'status':'real_external','imported':count,'persisted':False}

def model_probe(provider):
    result=provider.choose('Selecione A',{'candidates':[['A','1'],['B','0']]})
    if result!={'ids':['A']}: raise ValueError('Seleção inesperada')
    vector=provider.embed('logística e estoque'); other=provider.embed('gestão de estoque')
    if not vector or cosine(vector,vector)<.99: raise ValueError('Vetor inválido')
    return {'status':'provider_response','dimensions':len(vector),'similarity':cosine(vector,other)}

def google_probe(service,token,*,consent=False):
    data=request(service,token,consent=consent)
    key={'gmail':'messages','drive':'files','calendar':'items'}[service]
    rows=data.get(key,[])
    if not isinstance(rows,list): raise ValueError('Resposta inesperada')
    return {'status':'real_external','count':len(rows),'persisted':False}

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='mode',required=True)
    sub.add_parser('local'); j=sub.add_parser('jobs'); j.add_argument('provider',choices=ENDPOINTS); j.add_argument('board'); j.add_argument('--consent',action='store_true')
    m=sub.add_parser('model'); m.add_argument('backend',choices=['ollama','openai']); m.add_argument('model'); m.add_argument('embedding'); m.add_argument('--consent',action='store_true')
    g=sub.add_parser('google'); g.add_argument('service',choices=SCOPES); g.add_argument('--consent',action='store_true')
    a=p.parse_args()
    try:
        if a.mode=='local': result={'native':native_probe(),'tools':{k:bool(shutil.which(k)) for k in ['ollama','flutter','dart','adb','gradle','gh','chromium']}}
        else:
            if not a.consent: raise ValueError('Consentimento obrigatório')
            from getpass import getpass
            if a.mode=='jobs': result=jobs_probe(a.provider,a.board,consent=True)
            elif a.mode=='model': result=model_probe(Provider(a.backend,a.model,consent=True,api_key=getpass('Chave API: ') if a.backend=='openai' else None,embedding_model=a.embedding))
            else: result=google_probe(a.service,authorize(input('Client ID: '),getpass('Client secret: '),a.service,consent=True),consent=True)
        print(json.dumps(result,ensure_ascii=False)); return 0
    except Exception as exc:
        print(json.dumps({'status':'failed','error_type':type(exc).__name__})); return 1
if __name__=='__main__': raise SystemExit(main())
