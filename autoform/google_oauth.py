"""Experimental installed-app OAuth, one service, no token persistence or refresh."""
import base64, hashlib, secrets, urllib.parse, urllib.request, webbrowser, time
from http.server import HTTPServer, BaseHTTPRequestHandler
from .google_read import SCOPES
from .safeio import strict_json
from .ai import NoRedirect

AUTH='https://accounts.google.com/o/oauth2/v2/auth'
TOKEN='https://oauth2.googleapis.com/token'

def challenge(verifier):
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode('ascii')).digest()).decode().rstrip('=')

def authorization_url(client_id, service, redirect, state, verifier):
    if service not in SCOPES or not client_id or len(client_id)>512: raise ValueError('Configuração OAuth inválida')
    return AUTH+'?'+urllib.parse.urlencode(dict(client_id=client_id,redirect_uri=redirect,response_type='code',scope=SCOPES[service],state=state,code_challenge=challenge(verifier),code_challenge_method='S256',access_type='online',prompt='consent'))

def callback_code(path,state):
    u=urllib.parse.urlsplit(path)
    if u.path!='/oauth/callback' or u.netloc or len(path)>8192: raise ValueError('Callback inválido')
    q=urllib.parse.parse_qs(u.query,keep_blank_values=True,max_num_fields=16)
    if len(q.get('state',[]))!=1 or not secrets.compare_digest(q['state'][0].encode(),state.encode()) or 'error' in q or len(q.get('code',[]))!=1 or not q['code'][0]: raise ValueError('Autorização recusada ou inválida')
    return q['code'][0]

def exchange(client_id,client_secret,code,redirect,verifier,service,transport=None):
    body=urllib.parse.urlencode(dict(client_id=client_id,client_secret=client_secret,code=code,redirect_uri=redirect,code_verifier=verifier,grant_type='authorization_code')).encode()
    req=urllib.request.Request(TOKEN,data=body,headers={'Content-Type':'application/x-www-form-urlencoded','Accept':'application/json'})
    try:
        opener=transport or urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open
        with opener(req,timeout=15) as r: raw=r.read(65537)
        if len(raw)>65536: raise ValueError()
        d=strict_json(raw)
        if d.get('token_type','').lower()!='bearer' or not isinstance(d.get('access_token'),str) or not d['access_token'] or set(d.get('scope','').split())!={SCOPES[service]}: raise ValueError()
        return d['access_token']
    except Exception: raise ValueError('Falha na troca OAuth ou escopo divergente.') from None

def authorize(client_id,client_secret,service,*,consent=False,timeout=120):
    if consent is not True or service not in SCOPES: raise ValueError('Consentimento obrigatório')
    state=secrets.token_urlsafe(32); verifier=secrets.token_urlsafe(48); result=[]
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup(); self.connection.settimeout(2)
        def log_message(self,*args): pass
        def do_GET(self):
            try: code=callback_code(self.path,state)
            except ValueError: self.send_error(400,'Invalid callback'); return
            result.append(code); self.send_response(200); self.send_header('Content-Type','text/plain; charset=utf-8'); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(b'Autorizacao recebida. Feche esta janela.')
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        redirect=f'http://127.0.0.1:{server.server_port}/oauth/callback'
        server.timeout=.5
        if not webbrowser.open(authorization_url(client_id,service,redirect,state,verifier)): raise ValueError('Navegador indisponível')
        deadline=time.monotonic()+timeout
        while not result and time.monotonic()<deadline: server.handle_request()
    if not result: raise ValueError('Autorização não concluída')
    return exchange(client_id,client_secret,result[0],redirect,verifier,service)
