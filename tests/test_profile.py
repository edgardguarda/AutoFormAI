import unittest,tempfile
from pathlib import Path
from autoform.profile import Profile
from autoform.core import suggest
class ProfileTests(unittest.TestCase):
 def test_history(self):
  p=Profile();p.set_fact('cidade','A','manual',True);p.set_fact('cidade','B','manual',True);self.assertEqual(p.data['history'][-1]['previous']['value'],'A')
 def test_invalid(self):
  with self.assertRaises(ValueError): Profile().set_fact('email','invalid','manual',True)
 def test_pending(self):
  p=Profile();p.set_fact('email','a@example.com','manual');self.assertEqual(suggest('email',p.facts())['status'],'pendente')
 def test_roundtrip(self):
  with tempfile.TemporaryDirectory() as d:
   path=Path(d)/'test.afa';p=Profile();p.set_fact('cidade','Cidade fictícia','manual',True);p.save(path,'senha-teste-1234');self.assertNotIn('Cidade fictícia'.encode(),path.read_bytes());self.assertEqual(Profile.open(path,'senha-teste-1234').data,p.data)
 def test_record(self):
  p=Profile();rid=p.add_record('experiencias',['Empresa','Cargo','2020-01-01','','Atividades'],'manual',True);p.add_record('experiencias',['Empresa','Cargo 2','2020-01-01','','Atividades'],'manual',True,rid);self.assertEqual(len(p.data['records']['experiencias']),1);p.delete_record('experiencias',rid);self.assertFalse(p.data['records']['experiencias'])
 def test_dates(self):
  with self.assertRaises(ValueError):Profile().add_record('formacao',['A','B','2024-01-01','2020-01-01',''],'manual')
 def test_delete(self):
  p=Profile();p.set_fact('cidade','A','manual');p.delete_fact('cidade');self.assertNotIn('cidade',p.facts())
