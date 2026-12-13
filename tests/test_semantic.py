import unittest
from autoform.profile import Profile
from autoform.semantic import Field,resolve,learn,audit
class SemanticTests(unittest.TestCase):
    def setUp(self):
        self.p=Profile();self.p.set_fact('cidade','São Paulo','manual',True);self.p.set_fact('nome_completo','Ana Silva','manual',True);self.p.set_fact('nascimento','1990-05-12','manual',True)
    def test_synonym(self):self.assertEqual(resolve(self.p,Field('Em qual cidade você mora?'))['value'],'São Paulo')
    def test_ambiguity(self):self.assertEqual(resolve(self.p,Field('Onde mora?'))['status'],'revisar')
    def test_context(self):self.assertEqual(resolve(self.p,Field('Nome','Dados pessoais'))['key'],'nome_completo')
    def test_third_party(self):self.assertNotIn('value',resolve(self.p,Field('Nome da mãe','Dados pessoais')))
    def test_memory(self):
        f=Field('Localidade',site='https://example.org/a');learn(self.p,f,'cidade');self.assertEqual(resolve(self.p,f)['value'],'São Paulo');self.assertNotIn('value',resolve(self.p,Field('Localidade',site='https://other.org')))
    def test_changed_context(self):
        learn(self.p,Field('Localidade',site='https://example.org'),'cidade');self.assertNotIn('value',resolve(self.p,Field('Localidade','empresa','https://example.org')))
    def test_date(self):self.assertEqual(resolve(self.p,Field('Nascimento',date_format='br'))['value'],'12/05/1990')
    def test_html_date(self):self.assertEqual(resolve(self.p,Field('Nascimento',field_type='date',date_format='br'))['value'],'1990-05-12')
    def test_option(self):self.assertEqual(resolve(self.p,Field('Cidade',field_type='select',options=('São Paulo','Santos')))['value'],'São Paulo')
    def test_option_missing(self):self.assertEqual(resolve(self.p,Field('Cidade',field_type='select',options=('Santos',)))['status'],'revisar')
    def test_limit(self):self.assertEqual(resolve(self.p,Field('Cidade',max_length=3))['status'],'adaptar')
    def test_missing(self):self.assertEqual(resolve(self.p,Field('E-mail'))['status'],'pendente')
    def test_audit(self):
        self.p.set_fact('primeiro_nome','Maria','manual',True);self.assertTrue(any(x['key']=='primeiro_nome' for x in audit(self.p)))
    def test_attachment(self):self.assertEqual(resolve(self.p,Field('Anexar currículo',field_type='file'))['status'],'revisar_anexo')
