import base64, copy, io, json, shutil, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from autoform.profile import Profile, now
from autoform.semantic import Field, identify, learn, signature, origin, resolve
from autoform.ai import Engine
from autoform.document_ai import DocumentIndex, verify_excerpt
from autoform.documents import extract
from autoform.mobile_sync import pair, merge, revoke
from autoform.career import analyze
from autoform.jobs import Jobs

class ContextualUpgrade(unittest.TestCase):
    def test_protected_no_learn_or_remote(self):
        p=Profile(); f=Field('Verification code',site='http://localhost')
        with self.assertRaises(ValueError): learn(p,f,'email')
        with patch.object(Engine,'_choose') as choose:
            self.assertNotIn('ai_candidates',Engine(object()).field(p,f)); choose.assert_not_called()
    def test_block_old_memory_for_employer_city(self):
        p=Profile();p.set_fact('cidade','Santos','manual',True)
        f=Field('Cidade','Local de trabalho','http://localhost')
        p.data['semantic_memory']=[{'signature':signature(f),'key':'cidade','at':now()}]
        self.assertNotIn('value',resolve(p,f))
        with self.assertRaises(ValueError):learn(p,f,'cidade')
    def test_english_third_party(self):
        p=Profile();p.set_fact('email','fake@example.org','manual',True)
        self.assertEqual(identify(p,Field('Email','Emergency contact'))[0],[])
    def test_ipv6_origin(self):
        self.assertEqual(origin('http://[::1]:8000/form'), 'http://[::1]:8000')
    def test_docx_order(self):
        from docx import Document
        d=Document();d.add_paragraph('Antes');t=d.add_table(rows=1,cols=2);t.cell(0,0).text='A';t.cell(0,1).text='B';d.add_paragraph('Depois')
        b=io.BytesIO();d.save(b)
        self.assertEqual(extract(b.getvalue(),'.docx')[0],'Antes\nA\tB\nDepois')
    def test_image_budget_counts_upscale(self):
        from PIL import Image
        im=Image.new('RGB',(30,30)); b=io.BytesIO();im.save(b,format='TIFF',save_all=True,append_images=[im.copy()])
        with patch('autoform.documents.MAX_PIXELS',5000),patch('autoform.documents.ocr',return_value='synthetic') as ocr:
            with self.assertRaises(ValueError): extract(b.getvalue(),'.tiff')
            self.assertEqual(ocr.call_count,1)
    def test_evidence_integrity(self):
        p=Profile();p.data['documents']=[{'id':'doc','text':'   Excel avançado'}]
        r=DocumentIndex(p).search('Excel')[0]; self.assertTrue(verify_excerpt(p,r))
        self.assertFalse(verify_excerpt(p,dict(r,offset=0)))
        p.data['documents'][0]['text']='   Excel básico'; self.assertFalse(verify_excerpt(p,r))
    def test_pair_revoke(self):
        p=Profile();a,t=pair(p.data,[])
        with self.assertRaises(ValueError):revoke(p.data,t)
        result=revoke(p.data,t,approved=True)
        self.assertNotIn(t['pairing'],str(result)); self.assertEqual(len(result['revoked_pairings']),1)
        self.assertEqual(revoke(result,t,approved=True),result)
        with self.assertRaisesRegex(ValueError,'revogado'):merge(result,t,a)
        b,u=pair(result,[]); self.assertEqual(merge(result,u,b)[0]['revoked_pairings'],result['revoked_pairings'])
    def test_professional_term_refs(self):
        p=Profile();p.set_fact('competencias','Excel','manual',True);p.set_fact('idiomas','Inglês','manual',False)
        r=analyze(p,'Excel Inglês');self.assertEqual(r['term_evidence'],{'excel':['fact:competencias']})
    def test_related_jobs_and_status(self):
        p=Profile();j=Jobs(p);i,_=j.add(role='Logística',company='X',url='https://example.org/1',description='Estoque',source='test',authorized=True)
        self.assertEqual(j.search('logistics'),[]);self.assertEqual(j.search('logistics',related=True)[0]['job']['id'],i)
        self.assertFalse(j.search('logistics',related=True,status='enviada'))
        with self.assertRaises(ValueError):j.search(min_salary=float('nan'))
    def test_company_contact_and_legacy_simulator(self):
        from autoform.core import suggest
        p=Profile();p.set_fact('email','fake@example.org','manual',True)
        self.assertNotIn('value',resolve(p,Field('Email','Dados da empresa')))
        self.assertNotIn('value',suggest('Email',p.facts(),context='Dados da empresa'))
    def test_work_preferences_alias(self):
        p=Profile();p.set_fact('modalidade','Remoto','manual',True)
        self.assertEqual(resolve(p,Field('Preferred work arrangement'))['value'],'Remoto')
    def test_stale_document_review(self):
        from autoform.documents import Documents
        p=Profile();store=Documents(p)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'a.txt';path.write_text('Nome completo: Pessoa Exemplo',encoding='utf-8');doc=store.import_file(path)
            with self.assertRaises(ValueError):store.review(copy.deepcopy(doc),0,'Outro Nome')
            with self.assertRaises(ValueError):store.review(doc,-1,'Outro Nome')
            self.assertFalse(p.facts())
    def test_python_vector(self):
        from autoform.transfer import decode
        fixture=json.loads((Path(__file__).resolve().parents[1]/'mobile/test/fixtures/afs1_python_vector.json').read_text(encoding='utf-8'))
        self.assertEqual(decode(base64.b64decode(fixture['encoded']),fixture['password']),fixture['packet'])
    def test_browser_override(self):
        from autoform.desktop import chromium_override
        with patch.dict('os.environ',{'AUTOFORM_CHROMIUM':'relative-path'}):
            with self.assertRaises(ValueError):chromium_override()
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'fake-chromium';f.touch()
            with patch.dict('os.environ',{'AUTOFORM_CHROMIUM':str(f)}): self.assertEqual(chromium_override(),str(f))
    def test_productivity_revocation_counts(self):
        from autoform.productivity import execute
        self.assertEqual(execute(Profile(),'revisar pareamentos')['revoked_count'],0)

class ComplexLocal(unittest.TestCase):
    def session(self,html):
        from autoform.web import WebSession
        p=Profile(); p.set_fact('email','fake@example.org','manual',True);p.set_fact('nome_completo','Pessoa Exemplo','manual',True)
        s=WebSession(p,'http://localhost:8000',headless=True,executable_path=shutil.which('chromium'),fixture_html=html);self.addCleanup(s.close); return s
    def test_shadow_aria(self):
        s=self.session('''<div id="host" aria-label="Dados pessoais"></div><script>document.querySelector('#host').attachShadow({mode:'open'}).innerHTML='<span id="title">Nome completo</span><input aria-labelledby="title">'</script>''')
        rows=s.scan();self.assertEqual(len(rows),1);self.assertEqual(rows[0].info['label'],'Nome completo');self.assertTrue(s.apply(0,approved=True))
    def test_autocomplete_protected(self):
        s=self.session('<label>Email <input autocomplete="one-time-code"></label>');e=s.scan()[0]
        self.assertEqual(e.result['reason'],'campo protegido'); self.assertNotIn('value',e.result)
        with self.assertRaises(ValueError):s.apply(0,approved=True)
    def test_sandboxed_srcdoc(self):
        s=self.session('''<iframe id="fixture" data-autoform-test sandbox srcdoc="<form><label>Email<input type='email'></label></form>"></iframe><iframe id="other" srcdoc="<label>Email<input></label>"></iframe>''')
        rows=s.scan();self.assertEqual(len(rows),1);self.assertIn('iframe fixture',rows[0].info['context']);self.assertTrue(s.apply(0,approved=True))
    def test_frame_authorization_changed(self):
        s=self.session('''<iframe id="fixture" data-autoform-test sandbox srcdoc="<label>Email<input></label>"></iframe>''');self.assertEqual(len(s.scan()),1)
        s.page.locator('#fixture').evaluate("e=>e.removeAttribute('data-autoform-test')")
        with self.assertRaises(ValueError):s.apply(0,approved=True)

    def test_new_integrated_fixture(self):
        html=(Path(__file__).resolve().parents[1]/'examples/contextual.html').read_text(encoding='utf-8')
        s=self.session(html); rows=s.scan(); self.assertEqual(len(rows),5)
        self.assertEqual(sum('value' in x.result for x in rows),2)
