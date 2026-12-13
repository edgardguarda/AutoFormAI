"""Native Messaging: bounded metadata-only protocol; never opens the vault."""
import sys, struct, json
from .safeio import strict_json
from .security import scope
from .sites import fingerprint
MAX=65536
TYPES={'text','email','tel','number','date','select-one','select-multiple','textarea','checkbox','radio','file'}
def dispatch(msg):
    if not isinstance(msg,dict): raise ValueError('Mensagem inválida')
    if msg=={'op':'ping'}: return {'ok':True,'protocol':1,'mode':'metadata_only'}
    if set(msg)!= {'op','origin','fields'} or msg['op']!='inspect': raise ValueError('Operação proibida')
    if not isinstance(msg['origin'],str): raise ValueError('Origem inválida')
    origin=scope(msg['origin']); fields=msg['fields']
    if not isinstance(fields,list) or len(fields)>300: raise ValueError('Campos inválidos')
    for f in fields:
        if not isinstance(f,dict) or set(f)!= {'type','required'} or not isinstance(f['type'],str) or f['type'] not in TYPES or type(f['required']) is not bool: raise ValueError('Metadados inválidos')
    return {'ok':True,'origin':origin,'count':len(fields),'required':sum(f['required'] for f in fields),'fingerprint':fingerprint(fields),'mode':'metadata_only'}
def serve(inp,out):
    while True:
        header=inp.read(4)
        if not header:return
        if len(header)!=4:return
        n=struct.unpack('=I',header)[0]
        if not 0<n<=MAX:return
        raw=inp.read(n)
        if len(raw)!=n:return
        try: result=dispatch(strict_json(raw))
        except (ValueError,TypeError,KeyError,RecursionError): result={'ok':False,'error':'Mensagem rejeitada'}
        data=json.dumps(result).encode();out.write(struct.pack('=I',len(data))+data);out.flush()
def main(): serve(sys.stdin.buffer,sys.stdout.buffer)
if __name__=='__main__':main()
