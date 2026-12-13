import unittest, threading, tempfile, shutil
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
from autoform.profile import Profile
from autoform.web import WebSession, allowed

class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(Path(__file__).resolve().parents[1]/'examples')))
        threading.Thread(target=cls.server.serve_forever,daemon=True).start()
        cls.url=f'http://127.0.0.1:{cls.server.server_port}/form.html'
    @classmethod
    def tearDownClass(cls): cls.server.shutdown(); cls.server.server_close()
    def setUp(self):
        self.p=Profile()
        for k,v in [('nome_completo','Pessoa Exemplo'),('nascimento','1990-05-15'),('email','pessoa@example.org'),('cidade','São Paulo'),('competencias','Organização')]:self.p.set_fact(k,v,'Teste',True)
        self.s=WebSession(self.p,self.url,headless=True,executable_path=shutil.which('chromium'),fixture_html=(Path(__file__).resolve().parents[1]/'examples/form.html').read_text(encoding='utf-8'));self.addCleanup(self.s.close)
    def index(self,t): return next(i for i,e in enumerate(self.s.scan()) if e.info['type']==t)
    def test_text(self):
        self.s.apply(self.index('text'),approved=True);self.assertEqual(self.s.page.locator('input').first.input_value(),'Pessoa Exemplo')
    def test_date(self):self.assertTrue(self.s.apply(self.index('date'),approved=True))
    def test_select(self):self.assertTrue(self.s.apply(self.index('select'),approved=True))
    def test_dynamic(self):
        self.assertFalse(any(e.info['type']=='textarea' for e in self.s.scan()));self.s.apply(self.index('checkbox'),approved=True,choice=True);self.assertTrue(self.s.apply(self.index('textarea'),approved=True))
    def test_file(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'teste.pdf';p.write_bytes(b'%PDF-1.4\n');self.assertTrue(self.s.apply(self.index('file'),approved=True,attachment=p))
    def test_permission(self):
        with self.assertRaises(ValueError):self.s.apply(self.index('text'))
    def test_changed(self):
        n=self.index('text');self.s.page.locator('input').first.fill('Outro')
        with self.assertRaises(ValueError):self.s.apply(n,approved=True)
    def test_existing(self):
        self.s.page.locator('input').first.fill('Outro');n=self.index('text');self.assertEqual(self.s.entries[n].result['status'],'existente')
    def test_validation(self):
        self.s.page.locator('input').first.evaluate("e=>e.pattern='[0-9]+'");n=self.index('text')
        with self.assertRaises(ValueError):self.s.apply(n,approved=True)
        self.assertEqual(self.s.page.locator('input').first.input_value(),'')
    def test_report(self):
        self.s.apply(self.index('text'),approved=True);r=self.s.report();self.assertFalse(r['submitted']);self.assertNotIn('Pessoa Exemplo',str(r))
    def test_block(self):
        with self.assertRaises(ValueError):allowed('https://www.linkedin.com/jobs')
    def test_post_block(self):
        result=self.s.page.evaluate("async()=>{try{await fetch('/test',{method:'POST',body:'test'});return true}catch{return false}}")
        self.assertFalse(result)

    def test_profile_changed_after_scan(self):
        n=self.index('text'); self.p.set_fact('nome_completo','Novo Nome','Teste',True)
        with self.assertRaises(ValueError):self.s.apply(n,approved=True)
        self.assertEqual(self.s.page.locator('input').first.input_value(),'')
