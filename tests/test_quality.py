import unittest, io
from datetime import date
from unittest.mock import patch
from autoform.profile import Profile
from autoform.quality import review_profile, requirement_review, document_duplicates
from autoform.document_ai import DocumentIndex
from autoform.semantic import Field, identify, learn
from autoform.documents import extract

class QualityTests(unittest.TestCase):
    def test_stale_and_expiry(self):
        p=Profile(); p.set_fact('cargo','Analista','teste',True); p.data['facts']['cargo']['updated']='2020-01-01'
        p.add_record('certificados',['Escola','Curso','2019-01-01','2020-01-01',''],'teste',True)
        r=review_profile(p,today=date(2025,1,1)); self.assertTrue(any('180 dias' in x['issue'] for x in r['findings'])); self.assertTrue(any('expirada' in x['issue'] for x in r['findings']))
    def test_document_conflict(self):
        p=Profile(); p.set_fact('cidade','A','teste',True); p.data['documents']=[{'proposals':[{'key':'cidade','value':'B','valid':True,'status':'pendente'}]}]
        self.assertTrue(any('documental' in x['issue'] for x in review_profile(p)['findings'])); self.assertEqual(p.facts()['cidade'].value,'A')
    def test_requirements(self):
        p=Profile(); p.set_fact('competencias','Excel, logística','teste',True); p.set_fact('resumo','SAP','teste',False)
        r=requirement_review(p,['Excel','logistics','SAP','cel']); self.assertEqual([x['status'] for x in r],['menção textual','revisar equivalência','não localizado','não localizado'])
    def test_hybrid(self):
        p=Profile(); p.data['documents']=[{'id':'a','text':'Controle de estoque'}]; r=DocumentIndex(p).search('inventory'); self.assertEqual(r[0]['document_id'],'a'); self.assertFalse(r[0]['verified'])
    def test_duplicates(self):
        p=Profile(); p.data['documents']=[{'id':x,'text':'Texto profissional suficientemente longo'} for x in ('a','b')]; self.assertEqual(document_duplicates(p),[['a','b']])
    def test_third_party_memory(self):
        p=Profile(); f=Field('Nome da mãe',site='https://example.org')
        with self.assertRaises(ValueError): learn(p,f,'nome_completo')
        self.assertEqual(identify(p,f)[0],[])
    def test_alias(self):
        self.assertEqual(identify(Profile(),Field('Contact email'))[0],['email'])
    def test_multipage(self):
        from PIL import Image
        b=io.BytesIO(); im=Image.new('RGB',(30,30)); im.save(b,format='TIFF',save_all=True,append_images=[im.copy()])
        with patch('autoform.documents.ocr',side_effect=['primeira','segunda']): self.assertEqual(extract(b.getvalue(),'.tiff'),('primeira\nsegunda','OCR multipágina'))

    def test_custom_private_by_default(self):
        from autoform.quality import custom_field
        from autoform.mobile_sync import pair
        p=Profile(); k=custom_field(p,'objetivo','Teste','manual',confirmed=True)
        self.assertEqual(k,'custom_objetivo'); self.assertEqual(identify(p,Field('objetivo'))[0],[])
        with self.assertRaises(ValueError): pair(p.data,[k])
        with self.assertRaises(ValueError): custom_field(p,'../bad','x','manual')
    def test_revoke(self):
        from autoform.semantic import forget
        p=Profile(); f=Field('Localidade',site='https://example.org'); learn(p,f,'cidade')
        with self.assertRaises(ValueError): forget(p,f)
        self.assertEqual(forget(p,f,approved=True),1); self.assertEqual(identify(p,f)[0],['cidade','endereco'])
    def test_archive_forgery_and_stale(self):
        from autoform.career import archive, generate, Draft, Line
        p=Profile(); p.set_fact('competencias','Excel','manual',True); old=generate(p)
        with self.assertRaises(ValueError): archive(p,Draft('curriculo',(Line('Excel avançado',('fact:competencias',)),)))
        p.set_fact('competencias','Word','manual',True)
        with self.assertRaises(ValueError): archive(p,old)
    def test_demo(self):
        from autoform.quality import demo_profile
        p=demo_profile(); self.assertEqual(p.facts()['nome_completo'].value,'Pessoa Exemplo');self.assertNotIn('cpf',p.facts())
    def test_preferences(self):
        from autoform.quality import preference_review
        p=Profile(); p.set_fact('modalidade','remoto','manual',True); p.set_fact('cidade','Teste','manual',False)
        self.assertEqual(preference_review(p,{'mode':'presencial','location':'Teste'}),{'modalidade':'revisar diferença','cidade':'não informado'})
    def test_commands(self):
        from autoform.productivity import execute
        p=Profile(); self.assertIn('missing',execute(p,'O que falta no meu perfil?')); self.assertEqual(execute(p,'documentos vencendo'),[])

    def test_prepared_document_race_and_integrity(self):
        import tempfile
        from pathlib import Path
        from autoform.documents import Documents
        p=Profile(); store=Documents(p)
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'a.txt';path.write_text('Nome: Pessoa Exemplo',encoding='utf-8')
            prepared=store.prepare(path); self.assertFalse(store.items)
            changed=dict(prepared,size=1)
            with self.assertRaises(ValueError):store.commit_prepared(changed)
            store.commit_prepared(prepared)
            with self.assertRaises(ValueError):store.commit_prepared(prepared)
    def test_backup_inspection(self):
        import tempfile
        from pathlib import Path
        from autoform.backup import inspect_backups
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); Profile().save(p/'a.afa','senha-ficticia-123'); (p/'b.afa').write_bytes(b'bad')
            self.assertEqual(inspect_backups(p,'senha-ficticia-123'),dict(checked=2,valid=1,invalid=1,remaining=0))
    def test_multipage_ocr_real(self):
        from autoform.desktop import ocr_status
        if not ocr_status()['ready']:self.skipTest('Tesseract por+eng indisponível')
        from PIL import Image,ImageDraw,ImageFont
        frames=[]
        for t in ('Pessoa Exemplo','Segunda Pagina'):
            img=Image.new('RGB',(1000,180),'white');ImageDraw.Draw(img).text((20,30),t,font=ImageFont.load_default(size=40),fill='black');frames.append(img)
        b=io.BytesIO();frames[0].save(b,format='TIFF',save_all=True,append_images=frames[1:]);text,method=extract(b.getvalue(),'.tiff')
        self.assertIn('Pessoa Exemplo',text);self.assertIn('Segunda Pagina',text);self.assertEqual(method,'OCR multipágina')

    def test_backup_name_order_same_second(self):
        from datetime import datetime,timezone
        from uuid import UUID
        from pathlib import Path
        import tempfile
        from autoform.backup import versioned,recover
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'backups'; p=Path(d)/'original.afa'; pw='senha-ficticia-123'; profile=Profile();profile.save(p,pw)
            with patch('datetime.datetime') as clock, patch('uuid.uuid4',side_effect=[UUID(int=2),UUID(int=1)]):
                clock.now.side_effect=[datetime(2025,1,1,12,0,0,1,tzinfo=timezone.utc),datetime(2025,1,1,12,0,0,2,tzinfo=timezone.utc)]
                a=versioned(p,folder,pw); profile.set_fact('cargo','Novo','teste',True); profile.save(p,pw); b=versioned(p,folder,pw)
            self.assertLess(a.name,b.name); self.assertEqual(recover(folder,Path(d)/'out.afa',pw,approved=True),b)
