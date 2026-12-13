import unittest, tempfile, os, stat
from pathlib import Path
from autoform.profile import Profile, empty
from autoform.transfer import atomic_new, encode
from autoform.productivity import compare_offer
from autoform.ai import cosine
class Release16(unittest.TestCase):
    def test_private_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x'; atomic_new(p,b'abc')
            if os.name!='nt': self.assertEqual(stat.S_IMODE(p.stat().st_mode),0o600)
            with self.assertRaises(FileExistsError): atomic_new(p,b'other')
            self.assertEqual(p.read_bytes(),b'abc')
    def test_history(self):
        d=empty();d['history']=[{}]
        with self.assertRaises(ValueError): Profile(d)
    def test_record(self):
        p=Profile();p.add_record('experiencias',['Empresa','Cargo','2020-01-01','2021-01-01','Atividades'],'Teste',True)
        p.data['records']['experiencias'][0]['values'][3]='2019-01-01'
        with self.assertRaises(ValueError): Profile(p.data)
    def test_numeric(self):
        for x in ['1e999','NaN','Infinity']:
            with self.assertRaises(ValueError): compare_offer(x,0,0,160)
        with self.assertRaises(ValueError): compare_offer(100,0,0,'0.000000001')
    def test_embedding(self):
        for x in [float('nan'),1e300,'x',True]:
            with self.assertRaises(ValueError): cosine([x],[1])
    def test_json(self):
        with self.assertRaises(ValueError): encode({'bad':float('nan')},'senha-ficticia-123')
