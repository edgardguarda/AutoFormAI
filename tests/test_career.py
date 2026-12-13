import unittest,tempfile
from pathlib import Path
from autoform.profile import Profile
from autoform.career import generate,analyze,adapt,archive,export
class CareerTest(unittest.TestCase):
    def setUp(self):
        self.p=Profile(); self.p.set_fact('nome_completo','Pessoa Exemplo','manual',True); self.p.set_fact('competencias','Excel intermediário; Logística','manual',True); self.p.set_fact('resumo','Experiência em estoque.','manual',True); self.p.set_fact('cpf','52998224725','manual',True); self.p.set_fact('idiomas','Inglês fluente','rascunho',False); self.p.add_record('experiencias',['Empresa X','Auxiliar','2020-01-01','2022-01-01','Controle de estoque'],'manual',True)
    def test_private(self): self.assertNotIn('52998224725',generate(self.p).text)
    def test_unconfirmed(self): self.assertNotIn('fluente',generate(self.p).text)
    def test_no_invention(self): self.assertNotIn('avançado',generate(self.p,vacancy='Excel avançado').text)
    def test_order(self): self.assertIn('Logística; Excel intermediário',generate(self.p,vacancy='Logística').text)
    def test_letter(self): self.assertIn('Empresa Y',generate(self.p,'carta',company='Empresa Y').text)
    def test_analysis(self): self.assertIn('avancado',analyze(self.p,'Excel avançado')['unmatched_terms'])
    def test_limit(self):
        d,short=adapt(generate(self.p,'resumo'),30); self.assertTrue(short); self.assertLessEqual(len(d.text),30)
    def test_tiny(self):
        with self.assertRaises(ValueError): adapt(generate(self.p),1)
    def test_archive(self):
        r=archive(self.p,generate(self.p)); self.p.set_fact('nome_completo','Outro Nome','manual',True); self.assertEqual(r['evidence']['fact:nome_completo']['value'],'Pessoa Exemplo')
    def test_exports(self):
        import fitz
        from docx import Document
        with tempfile.TemporaryDirectory() as t:
            d=generate(self.p)
            for ext in ('pdf','docx','txt'): export(d,Path(t)/('cv.'+ext))
            with fitz.open(Path(t)/'cv.pdf') as pdf: self.assertIn('Pessoa Exemplo',''.join(p.get_text() for p in pdf))
            self.assertIn('Pessoa Exemplo',' '.join(p.text for p in Document(Path(t)/'cv.docx').paragraphs))
            self.assertEqual((Path(t)/'cv.txt').read_text(encoding='utf-8'),d.text)
