import os, sys, tempfile, subprocess, unittest
from pathlib import Path
from autoform.security import vault_lock, ConflictError
from autoform.vault import save, load

class Security24(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/'vault.afa'; self.password='synthetic-password'
    def child(self,code,*args):
        return subprocess.Popen([sys.executable,'-c',code,*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    def test_concurrent_revision(self):
        rev=save(self.p,self.password,{'n':0})
        code='import sys; from autoform.vault import save; save(sys.argv[1],sys.argv[2],{"n":1},expected=sys.argv[3])'
        a=self.child(code,self.p,self.password,rev); b=self.child(code,self.p,self.password,rev)
        a.communicate(timeout=20); b.communicate(timeout=20)
        self.assertEqual(sorted([a.returncode,b.returncode]),[0,1]); self.assertEqual(load(self.p,self.password),{'n':1})
    def test_killed_lock_released(self):
        c=self.child('import sys,time; from autoform.security import vault_lock;\nwith vault_lock(sys.argv[1]):\n print("ready",flush=True); time.sleep(60)',self.p)
        try:
            self.assertEqual(c.stdout.readline().strip(),'ready')
            with self.assertRaises(ConflictError):
                with vault_lock(self.p,timeout=.1): pass
        finally: c.kill(); c.communicate(timeout=10)
        with vault_lock(self.p): pass
    @unittest.skipUnless(os.name=='posix','POSIX')
    def test_symlink(self):
        target=self.p.with_suffix('.target'); target.write_bytes(b'keep'); self.p.symlink_to(target)
        with self.assertRaises(ValueError):
            with vault_lock(self.p): pass
        self.assertEqual(target.read_bytes(),b'keep')
    @unittest.skipUnless(os.name=='posix','POSIX')
    def test_hardlink_lock(self):
        target=self.p.with_suffix('.target'); target.write_bytes(b'keep'); os.link(target,str(self.p)+'.lock')
        with self.assertRaises(ValueError):
            with vault_lock(self.p): pass
        self.assertEqual(target.read_bytes(),b'keep')
    @unittest.skipUnless(os.name=='posix','POSIX')
    def test_insecure_lock(self):
        lock=Path(str(self.p)+'.lock'); lock.touch(); lock.chmod(0o644)
        with self.assertRaises(ValueError):
            with vault_lock(self.p): pass
    def test_exit_before_publish(self):
        save(self.p,self.password,{'n':0})
        c=self.child('import sys,os; from autoform import safeio; safeio.os.replace=lambda *a: os._exit(42); safeio.publish(sys.argv[1],b"incomplete",replace=True)',self.p)
        c.communicate(timeout=10); self.assertEqual(c.returncode,42); self.assertEqual(load(self.p,self.password),{'n':0})
