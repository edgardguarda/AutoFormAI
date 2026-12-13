import unittest,tempfile,shutil
from pathlib import Path
from autoform.profile import Profile
from autoform.sites import adapter, fingerprint, compare, SiteMemory, diagnose
from autoform.web import WebSession,allowed

def field(**kw):return dict({'label':'Nome completo','context':'Dados pessoais','type':'text','id':'old','name':'name','value':'Pessoa'},**kw)
class SitesTests(unittest.TestCase):
    def test_registry(self):self.assertEqual(adapter('https://empresa.gupy.io')['name'],'Gupy')
    def test_block(self):
        self.assertEqual(adapter('https://linkedin.com.')['mode'],'assistance_only')
        with self.assertRaises(ValueError):allowed('https://linkedin.com.')
    def test_spoof(self):self.assertEqual(adapter('https://gupy.io.example.org')['name'],'Universal')
    def test_fingerprint(self):self.assertEqual(fingerprint([field()]),fingerprint([field(value='Outro')]))
    def test_order(self):self.assertEqual(fingerprint([field(),field(label='Email')]),fingerprint([field(label='Email'),field()]))
    def test_repair(self):self.assertEqual(compare([field()],[field(id='new')])['matches'][0]['status'],'repair_candidate')
    def test_constraint(self):self.assertEqual(compare([field()],[field(max=10)])['removed'],[0])
    def test_ambiguous(self):self.assertEqual(compare([field()],[field(id='new'),field(id='other')])['ambiguous'],[0])
    def test_persistence(self):
        p=Profile();m=SiteMemory(p);url='https://example.org';m.save(url,'cadastro',[field()],approved=True);m.save(url,'cadastro',[field(id='new')],approved=True)
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'vault';p.save(f,'password12345');r=SiteMemory(Profile.open(f,'password12345')).report(url,'cadastro');self.assertEqual(r['versions'],2);self.assertNotIn('Pessoa',str(p.data['site_maps']))
    def test_permission(self):
        with self.assertRaises(ValueError):SiteMemory(Profile()).save('https://example.org','x',[field()])
    def test_diagnosis(self):self.assertIn('Confira a máscara exigida.',diagnose({'patternMismatch':True}))
    def test_custom(self):
        html='''<button role="combobox" aria-label="Cidade" aria-controls="opts" onclick="document.getElementById('opts').hidden=false">Escolher</button><div id="opts" role="listbox" hidden><div role="option" onclick="this.setAttribute('aria-selected','true')">São Paulo</div></div>'''
        s=WebSession(Profile(),'http://127.0.0.1:8000',headless=True,executable_path=shutil.which('chromium'),fixture_html=html);self.addCleanup(s.close)
        h=s.custom_options()[0]['handle'];self.assertEqual(s.choose_custom(h,'São Paulo',approved=True),'selecionado_revisar');self.assertEqual(s.page.get_by_role('option').get_attribute('aria-selected'),'true')
