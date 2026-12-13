import unittest,tempfile
from pathlib import Path
from autoform.core import Fact,suggest,valid
from autoform.vault import save,load
from cryptography.exceptions import InvalidTag
class CoreTests(unittest.TestCase):
 def setUp(self): self.f={'nome_completo':Fact('Pessoa Exemplo','manual',True),'nascimento':Fact('1990-05-15','manual',True),'resumo':Fact('Texto verdadeiro','manual',True)}
 def test_alias(self): self.assertEqual(suggest('Full name',self.f)['value'],'Pessoa Exemplo')
 def test_ambiguity(self): self.assertEqual(suggest('Nome',self.f)['status'],'revisar')
 def test_context(self): self.assertEqual(suggest('Nome',self.f,context='Dados pessoais')['key'],'nome_completo')
 def test_limit(self): self.assertEqual(suggest('Quem é você?',self.f,context='Perfil profissional',max_length=5)['status'],'adaptar')
 def test_missing(self): self.assertEqual(suggest('CPF',self.f)['status'],'pendente')
 def test_date(self): self.assertEqual(suggest('Data de nascimento',self.f,date_format='br')['value'],'15/05/1990')
 def test_unconfirmed(self): self.assertEqual(suggest('Email',{'email':Fact('a@b.com','ocr')})['status'],'pendente')
 def test_cpf(self): self.assertFalse(valid('cpf','11111111111')); self.assertTrue(valid('cpf','529.982.247-25'))
 def test_vault(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'vault'; save(p,'senha-de-teste-123',{'nome':'Pessoa Exemplo'}); self.assertNotIn(b'Pessoa Exemplo',p.read_bytes()); self.assertEqual(load(p,'senha-de-teste-123')['nome'],'Pessoa Exemplo')
   with self.assertRaises(InvalidTag): load(p,'senha-incorreta-123')
if __name__=='__main__': unittest.main()
