import unittest, copy, hashlib
from unittest.mock import patch
from autoform.profile import Profile
from autoform.mobile_sync import pair, merge
from autoform.transfer import snapshot, validate_packet
from autoform.document_ai import DocumentIndex
from autoform.ai import Provider
from autoform.semantic import Field, learn
from autoform.productivity import execute

class Consolidation(unittest.TestCase):
    def test_packet_types(self):
        p=snapshot(Profile().data)
        for bad in ({**p,'base':'x'},{**p,'extra':1},{**p,'pairing':1},{**p,'version':True}):
            with self.assertRaises(ValueError): validate_packet(bad)
    def test_ticket_scope(self):
        p=Profile(); packet,ticket=pair(p.data,[])
        ticket['profile']['history'].append({'at':'2026','action':'x','key':'x'})
        packet=copy.deepcopy(ticket)
        with self.assertRaises(ValueError): merge(p.data,ticket,packet)
    def test_invalid_drafts(self):
        p=snapshot(Profile().data); p['profile']['mobile_drafts']=[' ']
        with self.assertRaises(ValueError): validate_packet(p)
    def test_offset(self):
        p=Profile(); p.data['documents']=[{'id':'d','text':'   Excel  '}]
        r=DocumentIndex(p).search('Excel')[0]
        self.assertEqual(r['offset'],3); self.assertEqual(r['excerpt_sha256'],hashlib.sha256(b'Excel').hexdigest())
    def test_remote_minimization(self):
        p=Profile(); p.data['documents']=[{'id':'d','text':'Excel\nConfidencial'}]
        class Fake:
            def __init__(self): self.calls=[]
            def embed(self,t): self.calls.append(t); return [1,0]
        f=Fake(); DocumentIndex(p).search('Excel',provider=f,consent=True)
        self.assertNotIn('Confidencial',f.calls)
        f=Fake(); self.assertEqual(DocumentIndex(p).search('sem correspondencia',provider=f,consent=True),[]); self.assertEqual(f.calls,[])
    def test_budget(self):
        p=Provider('ollama','test',max_requests=1)
        with patch('urllib.request.build_opener') as opener:
            opener.return_value.open.side_effect=OSError('offline')
            with self.assertRaises(OSError): p._post('/api/chat',{})
            with self.assertRaises(ValueError): p._post('/api/chat',{})
            self.assertEqual(opener.return_value.open.call_count,1)
    def test_third_party(self):
        with self.assertRaises(ValueError): learn(Profile(),Field('Email do supervisor',site='http://localhost'),'email')
    def test_productivity(self):
        p=Profile(); self.assertEqual(execute(p,'próximos compromissos'),[]); self.assertEqual(execute(p,'verificar duplicidades'),[])
    def test_pdf_budget(self):
        import fitz
        from autoform.documents import extract
        with fitz.open() as d:
            d.new_page(width=100,height=100); d.new_page(width=100,height=100); raw=d.tobytes()
        with patch('autoform.documents.MAX_PIXELS',40000),patch('autoform.documents.ocr',return_value='synthetic') as ocr:
            with self.assertRaises(ValueError): extract(raw,'.pdf')
            self.assertEqual(ocr.call_count,1)

    def test_expired_memory(self):
        from autoform.semantic import identify
        p=Profile(); f=Field('Campo especial',site='http://localhost'); learn(p,f,'email')
        p.data['semantic_memory'][0]['at']='2000-01-01T00:00:00+00:00'
        self.assertEqual(identify(p,f)[0],[])
    def test_career_concepts(self):
        from autoform.career import analyze
        p=Profile(); p.set_fact('competencias','Logística','manual',True)
        r=analyze(p,'Logistics'); self.assertEqual(r['coverage'],0); self.assertIn('logistica',r['related_concepts'])
    def test_job_preference_tie(self):
        from autoform.jobs import Jobs
        p=Profile(); p.set_fact('cidade','Santos','manual',True); j=Jobs(p)
        for city in ('Recife','Santos'):
            j.add(role='Auxiliar',company=city,url='https://example.org/'+city,description='Excel',location=city,source='teste',authorized=True)
        self.assertEqual(j.search()[0]['job']['location'],'Santos')
