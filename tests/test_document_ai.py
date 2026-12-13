import unittest
from autoform.document_ai import DocumentIndex, verified_writer, ats_report, structured
from autoform.profile import Profile
from autoform.career import generate
class Fake:
    def __init__(self): self.calls=[]
    def embed(self,t): self.calls.append(t); return [1,0]
    def choose(self,task,data): self.calls.append(data); return {'ids':['inventado']}
class DocumentAI(unittest.TestCase):
    def setUp(self):
        self.p=Profile(); self.p.set_fact('competencias','Excel intermediário','manual',True)
        self.p.data['documents']=[{'id':'d1','text':'Logística de estoque\nNome: Pessoa Exemplo'}]
    def test_search(self):
        r=DocumentIndex(self.p).search('estoque'); self.assertEqual(r[0]['line'],1); self.assertFalse(r[0]['verified'])
    def test_no_fact(self):
        DocumentIndex(self.p).search('nome'); self.assertNotIn('nome_completo',self.p.data['facts'])
    def test_consent(self):
        with self.assertRaises(ValueError): DocumentIndex(self.p).search('estoque',provider=Fake())
    def test_embedding_cache(self):
        i=DocumentIndex(self.p); f=Fake(); i.search('estoque',provider=f,consent=True); n=len(f.calls); i.search('estoque',provider=f,consent=True); self.assertEqual(n,len(f.calls))
    def test_private_writer(self):
        f=Fake(); d=verified_writer(self.p,'carta','Excel',f); self.assertEqual(d,generate(self.p,'carta','Excel')); self.assertNotIn('intermediário',str(f.calls))
    def test_ats(self): self.assertIn('excel',ats_report(self.p,'Excel')['matched_terms'])
    def test_structured(self): self.assertEqual(structured('Nome: Pessoa Exemplo')[0]['status'],'pendente')
    def test_limit(self):
        with self.assertRaises(ValueError): verified_writer(self.p,'resumo',limit=1)
        self.assertLessEqual(len(verified_writer(self.p,'resumo',limit=100).text),100)
    def test_provider_cache_separation(self):
        i=DocumentIndex(self.p); a=Fake(); b=Fake()
        i.search('estoque',provider=a,consent=True); i.search('estoque',provider=b,consent=True)
        self.assertTrue(b.calls)
    def test_extended_extraction(self):
        self.assertEqual(structured('Idiomas: Inglês básico')[0]['key'],'idiomas')
    def test_old_writer_privacy(self):
        from autoform.ai import Engine
        f=Fake(); Engine(f).write(self.p,'carta',vacancy='Excel')
        self.assertNotIn('intermediário',str(f.calls))
    def test_templates(self):
        import tempfile
        from pathlib import Path
        from autoform.career import export
        from docx import Document
        import fitz
        draft=generate(self.p)
        with tempfile.TemporaryDirectory() as t:
            for template in ('classico','compacto'):
                p=Path(t)/(template+'.docx'); export(draft,p,template=template)
                self.assertEqual('\n'.join(x.text for x in Document(p).paragraphs),draft.text)
                p=Path(t)/(template+'.pdf'); export(draft,p,template=template)
                with fitz.open(p) as pdf: self.assertIn('Excel intermediário',''.join(page.get_text() for page in pdf))
