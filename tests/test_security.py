import unittest,tempfile
from pathlib import Path
from autoform.profile import Profile
from autoform.security import Permissions,ConflictError,vault_lock
from autoform.backup import versioned,recover
from autoform.web import WebSession
PW='senha ficticia longa 123'
class SecurityTests(unittest.TestCase):
    def test_concurrent_save(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a'; Profile().save(p,PW); a=Profile.open(p,PW); b=Profile.open(p,PW)
            a.set_fact('cidade','A','teste',True); a.save(p,PW)
            with self.assertRaises(ConflictError): b.save(p,PW)
            self.assertEqual(Profile.open(p,PW).data['facts']['cidade']['value'],'A')
    def test_no_overwrite_new(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a';Profile().save(p,PW)
            with self.assertRaises(ConflictError):Profile().save(p,PW)
    def test_lock_timeout(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a'
            with vault_lock(p):
                with self.assertRaises(ConflictError):
                    with vault_lock(p,timeout=.01):pass
    def test_permissions(self):
        p=Profile(); m=Permissions(p); f={'label':'CPF','type':'text'}; u='http://localhost:8000'
        with self.assertRaises(ValueError):m.check(u,f,False)
        m.set(u,f,'deny',approved=True)
        with self.assertRaises(ValueError):m.check(u,f,True)
        m.check('http://localhost:8001',f,True)
        m.set(u,f,'prompt',approved=True);m.check(u,f,True)
    def test_permission_external(self):
        with self.assertRaises(ValueError):Permissions(Profile()).set('https://example.org',{},'prompt',approved=True)
    def test_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a';b=Path(d)/'backups';r=Path(d)/'restored';Profile().save(p,PW)
            first=versioned(p,b,PW); second=versioned(p,b,PW); self.assertNotEqual(first,second)
            (b/'zz.afa').write_bytes(b'bad')
            self.assertIn(recover(b,r,PW,approved=True),[first,second]);self.assertEqual(Profile.open(r,PW).data,Profile.open(p,PW).data)
            with self.assertRaises(FileExistsError):recover(b,r,PW,approved=True)
    def test_local_network_disabled(self):
        with self.assertRaises(ValueError):WebSession(Profile(),'http://localhost:8000')
