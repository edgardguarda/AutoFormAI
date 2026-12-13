import unittest,shutil
from pathlib import Path
from autoform.profile import Profile
from autoform.web import WebSession
from autoform.complex_forms import click_fixture,calendar,suggest,approved_mapping
class Complex(unittest.TestCase):
    def setUp(self):
        self.p=Profile();self.p.set_fact('nome_completo','Pessoa Exemplo','Teste',True)
        self.s=WebSession(self.p,'http://localhost:8000',headless=True,executable_path=shutil.which('chromium'),fixture_html=(Path(__file__).resolve().parents[1]/'examples/complex.html').read_text(encoding='utf-8'));self.addCleanup(self.s.close)
    def test_steps(self):
        self.assertEqual(len(self.s.scan()),1)
        with self.assertRaises(ValueError):click_fixture(self.s,'button','Próxima etapa')
        self.assertEqual(len(click_fixture(self.s,'button','Próxima etapa',approved=True)),2)
        calendar(self.s,'1990-05-15',approved=True);self.assertEqual(self.s.page.locator('#birth').input_value(),'1990-05-15')
    def test_no_submit(self):
        self.s.page.set_content('<button type="submit">Enviar</button>')
        with self.assertRaises(ValueError):click_fixture(self.s,'button','Enviar',approved=True)
    def test_mapping(self):
        self.s.page.set_content('<label>Identificação incomum<input></label>');self.s.scan()
        self.assertEqual(suggest(self.s,0)['status'],'revisar');approved_mapping(self.s,0,'nome_completo',approved=True);self.s.apply(0,approved=True);self.assertEqual(self.s.page.locator('input').input_value(),'Pessoa Exemplo')
