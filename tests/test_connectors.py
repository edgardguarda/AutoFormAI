import unittest
from unittest.mock import patch
from autoform.connectors import endpoint,normalize,ingest,fetch
from autoform.profile import Profile
from autoform.complex_forms import compatibility,attachment_candidates
class Connectors(unittest.TestCase):
    def test_endpoint(self):
        self.assertIn('boards-api.greenhouse.io',endpoint('Greenhouse','example'))
        with self.assertRaises(ValueError):endpoint('Lever','../bad')
    def test_consent(self):
        with self.assertRaises(ValueError):fetch('Lever','example')
    def test_greenhouse(self):
        p=Profile(); data={'jobs':[{'title':'Analista','absolute_url':'https://boards.greenhouse.io/example/jobs/1','content':'<p>Descrição</p>','location':{'name':'SP'}}]}
        self.assertEqual(ingest(p,'Greenhouse',data,'Empresa',authorized=True),1)
        self.assertEqual(ingest(p,'Greenhouse',data,'Empresa',authorized=True),0)
        self.assertEqual(p.data['jobs'][0]['description'],'Descrição')
    def test_lever(self):
        self.assertEqual(normalize('Lever',[{'text':'Cargo','hostedUrl':'https://jobs.lever.co/example/1','descriptionPlain':'Texto'}],'Empresa')[0]['role'],'Cargo')
    def test_ashby(self):
        self.assertEqual(normalize('Ashby',{'jobs':[{'isListed':False}]},'Empresa'),[])
    def test_atomic(self):
        p=Profile(); rows=[{'text':'Cargo','hostedUrl':'https://jobs.lever.co/example/1','descriptionPlain':'Texto'},{}]
        with self.assertRaises(KeyError):ingest(p,'Lever',rows,'Empresa',authorized=True)
        self.assertFalse(p.data.get('jobs'))
    def test_compatibility(self):
        self.assertFalse(compatibility('https://linkedin.com')['homologated']);self.assertTrue(compatibility('https://jobs.ashbyhq.com')['feed'])
    def test_attachment(self):
        p=Profile();p.data['documents']=[dict(id='a',name='a.pdf',size=10,kind='Currículo'),dict(id='b',name='b.png',size=10,kind='Foto')];self.assertEqual([x['id'] for x in attachment_candidates(p,'.pdf')],['a'])
