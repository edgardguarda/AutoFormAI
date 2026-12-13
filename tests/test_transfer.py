import unittest, copy
from autoform.transfer import encode,decode,snapshot,apply
from autoform.profile import empty
class TransferTests(unittest.TestCase):
    def test_roundtrip(self):
        p=snapshot(empty()); self.assertEqual(decode(encode(p,'senha de teste longa'),'senha de teste longa'),p)
    def test_wrong_password(self):
        with self.assertRaises(Exception): decode(encode(snapshot(empty()),'senha de teste longa'),'outra senha longa')
    def test_tamper(self):
        b=bytearray(encode(snapshot(empty()),'senha de teste longa')); b[-1]^=1
        with self.assertRaises(Exception): decode(bytes(b),'senha de teste longa')
    def test_draft(self):
        d=empty(); p=snapshot(copy.deepcopy(d)); p['profile']['mobile_drafts']=['texto']; self.assertEqual(apply(d,p)['mobile_drafts'],['texto'])
    def test_conflict(self):
        d=empty(); p=snapshot(copy.deepcopy(d)); d['history'].append('mudança')
        with self.assertRaises(ValueError): apply(d,p)
    def test_fact_change(self):
        d=empty(); p=snapshot(copy.deepcopy(d)); p['profile']['facts']['nome_completo']={'value':'inventado'}
        with self.assertRaises(ValueError): apply(d,p)
    def test_bad_draft(self):
        d=empty(); p=snapshot(copy.deepcopy(d)); p['profile']['mobile_drafts']=[123]
        with self.assertRaises(ValueError): apply(d,p)
