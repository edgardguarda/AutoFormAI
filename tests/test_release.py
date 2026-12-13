import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from autoform.profile import Profile
from autoform.vault import read_bounded,save,load
from autoform.backup import backup
from autoform.web import WebSession
from autoform.doctor import report
class ReleaseTests(unittest.TestCase):
    def test_bound(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';p.write_bytes(b'abc')
            with self.assertRaises(ValueError):read_bounded(p,2)
    def test_invalid_profile(self):
        with self.assertRaises(ValueError):Profile({'schema':1})
    def test_invalid_confirmation(self):
        p=Profile();p.data['facts']['nome_completo']={'value':'X','source':'Y','confirmed':'false'}
        with self.assertRaises(ValueError):Profile(p.data)
    def test_backup(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a';b=Path(d)/'b';Profile().save(p,'senha ficticia 123');backup(p,b,'senha ficticia 123');self.assertEqual(p.read_bytes(),b.read_bytes())
            with self.assertRaises(FileExistsError):backup(p,b,'senha ficticia 123')
    def test_backup_wrong_password(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a';b=Path(d)/'b';Profile().save(p,'senha ficticia 123')
            with self.assertRaises(Exception):backup(p,b,'senha incorreta 123')
            self.assertFalse(b.exists())
    def test_external_disabled(self):
        with self.assertRaisesRegex(ValueError,'externa'):WebSession(Profile(),'https://example.org')
    def test_doctor(self): self.assertIn('cryptography',report()['packages'])
