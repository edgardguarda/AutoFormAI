"""Opt-in read-only Google API client. Caller supplies short-lived OAuth token."""
import json, re, urllib.request, urllib.parse
from .ai import NoRedirect
from .safeio import strict_json
BASE={'gmail':'https://gmail.googleapis.com/gmail/v1/users/me/messages','drive':'https://www.googleapis.com/drive/v3/files','calendar':'https://www.googleapis.com/calendar/v3/calendars/primary/events'}
SCOPES={'gmail':'https://www.googleapis.com/auth/gmail.readonly','drive':'https://www.googleapis.com/auth/drive.metadata.readonly','calendar':'https://www.googleapis.com/auth/calendar.events.readonly'}
def request(service,token,*,consent=False,query='',message_id=None,transport=None):
    if consent is not True:raise ValueError('Consentimento obrigatório')
    if service not in BASE or not isinstance(token,str) or not re.fullmatch(r'[A-Za-z0-9._~+/-]{1,4096}={0,2}',token):raise ValueError('Serviço ou token inválido')
    if len(query)>500:raise ValueError('Consulta extensa')
    url=BASE[service]
    if service=='gmail':
        if message_id is not None:
            if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',message_id):raise ValueError('ID inválido')
            url+='/'+message_id; params={'format':'metadata','metadataHeaders':['Subject','From','Date']}
        else:params={'maxResults':25,'q':query}
    elif service=='drive':params={'pageSize':25,'q':'trashed = false','fields':'nextPageToken,files(id,name,mimeType,modifiedTime)'}
    else:params={'maxResults':25,'singleEvents':'true','orderBy':'startTime','fields':'nextPageToken,items(id,summary,start,end,status)'}
    req=urllib.request.Request(url+'?'+urllib.parse.urlencode(params,doseq=True),headers={'Authorization':'Bearer '+token,'Accept':'application/json'},method='GET')
    try:
        opener=transport or urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect()).open
        with opener(req,timeout=15) as resp:raw=resp.read(1_000_001)
        if len(raw)>1_000_000:raise ValueError('Resposta extensa')
        data=strict_json(raw)
        if not isinstance(data,dict):raise ValueError('Resposta inválida')
        return data
    except Exception:raise ValueError('Consulta Google falhou; verifique autorização e conexão.') from None
