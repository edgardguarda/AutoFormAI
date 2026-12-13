import tempfile, unittest
from pathlib import Path
from autoform.profile import Profile
from autoform.backup import versioned, recover
from autoform.security import ConflictError

class FinalTests(unittest.TestCase):
    def test_symlink_save_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'original.afa'; q=Path(d)/'alias.afa'; pw='senha ficticia 123'
            profile=Profile(); profile.save(p,pw); before=p.read_bytes()
            try: q.symlink_to(p)
            except (OSError,NotImplementedError): self.skipTest('symlink indisponível')
            with self.assertRaises(ValueError): profile.save(q,pw)
            self.assertEqual(p.read_bytes(),before)
    def test_repeated_restore_and_conflict(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'original.afa'; folder=Path(d)/'backup'; pw='senha ficticia 123'; profile=Profile(); profile.save(p,pw)
            for i in range(3):
                stale=Profile.open(p,pw); profile.set_fact('cargo',f'Cargo {i}','Teste',True); profile.save(p,pw)
                with self.assertRaises(ConflictError): stale.save(p,pw)
                versioned(p,folder,pw)
                target=Path(d)/f'restored{i}.afa'; recover(folder,target,pw,approved=True)
                self.assertEqual(Profile.open(target,pw).data,profile.data)
