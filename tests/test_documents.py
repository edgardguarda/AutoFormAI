import unittest,tempfile,shutil
from pathlib import Path
from autoform.profile import Profile
from autoform.documents import Documents,extract,proposals
class DocumentsTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.path=Path(self.tmp.name); self.profile=Profile(); self.docs=Documents(self.profile)
    def sample(self):
        p=self.path/'cv.txt'; p.write_text('Nome completo: Pessoa Exemplo\nEmail: teste@example.org\nData de nascimento: 15/05/1990\nExperiência profissional',encoding='utf8'); return p
    def test_import_review(self):
        d=self.docs.import_file(self.sample()); self.assertFalse(self.profile.facts()); self.docs.review(d,0,'Pessoa Exemplo'); self.assertTrue(self.profile.facts()['nome_completo'].confirmed)
    def test_duplicate(self):
        p=self.sample(); self.docs.import_file(p)
        with self.assertRaises(ValueError): self.docs.import_file(p)
    def test_conflict(self):
        d=self.docs.import_file(self.sample()); self.profile.set_fact('nome_completo','Outro Nome','manual',True)
        with self.assertRaises(ValueError): self.docs.review(d,0,'Pessoa Exemplo')
        self.docs.review(d,0,'Pessoa Exemplo',True); self.assertEqual(self.profile.facts()['nome_completo'].value,'Pessoa Exemplo')
    def test_roundtrip(self):
        p=self.sample(); d=self.docs.import_file(p); v=self.path/'vault.afa'; self.profile.save(v,'senha-exemplo-123'); loaded=Documents(Profile.open(v,'senha-exemplo-123')); out=self.path/'export.txt'; loaded.export(loaded.items[0],out); self.assertEqual(out.read_bytes(),p.read_bytes())
    def test_date(self): self.assertEqual(proposals('Nascimento: 15/05/1990')[0]['value'],'1990-05-15')
    def test_pdf(self):
        import fitz
        with fitz.open() as d:
            d.new_page().insert_text((50,50),'Nome completo: Pessoa Exemplo de Teste'); raw=d.tobytes()
        self.assertIn('Pessoa Exemplo',extract(raw,'.pdf')[0])
    def test_docx(self):
        from docx import Document
        import io
        d=Document(); d.add_paragraph('Nome completo: Pessoa Exemplo'); f=io.BytesIO(); d.save(f); self.assertIn('Pessoa Exemplo',extract(f.getvalue(),'.docx')[0])
    @unittest.skipUnless(shutil.which('tesseract'),'Tesseract indisponível')
    def test_ocr(self):
        from autoform.desktop import ocr_status
        if not ocr_status()["ready"]: self.skipTest("Tesseract com por+eng indisponível")
        from PIL import Image,ImageDraw,ImageFont
        import io
        img=Image.new('RGB',(1000,180),'white'); ImageDraw.Draw(img).text((20,30),'Nome completo: Pessoa Exemplo',font=ImageFont.load_default(size=40),fill='black'); f=io.BytesIO(); img.save(f,format='PNG'); self.assertIn('Pessoa Exemplo',extract(f.getvalue(),'.png')[0])
    def test_invalid(self):
        self.assertFalse(proposals('CPF: 111.111.111-11')[0]['valid'])
    def test_unsupported(self):
        with self.assertRaises(ValueError): extract(b'abc','.exe')
