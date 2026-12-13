import unittest,tempfile,os
from pathlib import Path
from unittest.mock import patch
from autoform.safeio import publish,strict_json,regular_read
from autoform.profile import Profile
class SafeIOTests(unittest.TestCase):
    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';publish(p,b'old')
            with self.assertRaises(FileExistsError):publish(p,b'new')
            self.assertEqual(p.read_bytes(),b'old');self.assertEqual(list(Path(d).iterdir()),[p])
    def test_failure_preserves_original(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';publish(p,b'old')
            with patch('autoform.safeio.os.replace',side_effect=OSError('simulated')):
                with self.assertRaises(OSError):publish(p,b'new',replace=True)
            self.assertEqual(p.read_bytes(),b'old');self.assertEqual(list(Path(d).iterdir()),[p])
    def test_strict_json(self):
        for raw in ['{"x":1,"x":2}','{"x":NaN}','{"x":1e999}']:
            with self.assertRaises(ValueError):strict_json(raw)
    def test_schema(self):
        p=Profile().data;p['schema']=True
        with self.assertRaises(ValueError):Profile(p)
    @unittest.skipUnless(os.name=='posix','POSIX')
    def test_private_and_links(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x';publish(p,b'abc');self.assertEqual(p.stat().st_mode&0o777,0o600)
            q=Path(d)/'link';q.symlink_to(p)
            with self.assertRaises((ValueError,OSError)):regular_read(q,4)
            with self.assertRaises(ValueError):regular_read(p,2)
    @unittest.skipUnless(os.name=='posix','POSIX')
    def test_fifo(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fifo';os.mkfifo(p)
            with self.assertRaises(ValueError):regular_read(p,10)
    def test_verified_copy(self):
        from autoform.migration import copy_verified
        from autoform.security import ConflictError
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a';b=Path(d)/'b';pw='senha ficticia longa 123'
            Profile().save(a,pw);original=a.read_bytes()
            self.assertTrue(copy_verified(a,b,pw));self.assertEqual(a.read_bytes(),original)
            with self.assertRaises(ConflictError):copy_verified(a,b,pw)
