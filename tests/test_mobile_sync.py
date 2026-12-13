import unittest, copy
from autoform.mobile_sync import pair,merge
from autoform.profile import Profile
from autoform.transfer import encode,decode
class MobileSync(unittest.TestCase):
    def setUp(self):
        p=Profile(); p.set_fact('nome_completo','Pessoa Teste','origem privada',True); p.set_fact('cpf','52998224725','doc',True); p.set_fact('cidade','Teste','manual',False); self.data=p.data
        self.packet,self.ticket=pair(self.data,['nome_completo','cidade'])
    def test_minimization(self):
        self.assertEqual(set(self.packet['profile']['facts']),{'nome_completo'}); self.assertNotIn('origem privada',str(self.packet))
    def test_sensitive(self):
        with self.assertRaises(ValueError): pair(self.data,['cpf'])
    def test_conflict_merge(self):
        self.data['history'].append({'at':'2026-01-01T00:00:00+00:00','action':'fact','key':'cidade'}); self.packet['profile']['mobile_drafts']=['novo']; result,conflict=merge(self.data,self.ticket,self.packet); self.assertTrue(conflict); self.assertEqual(result['facts'],self.data['facts']); self.assertEqual(result['mobile_drafts'],['novo'])
    def test_replay(self):
        self.packet['profile']['mobile_drafts']=['novo']; result,_=merge(self.data,self.ticket,self.packet); result,_=merge(result,self.ticket,self.packet); self.assertEqual(result['mobile_drafts'],['novo'])
    def test_wrong_pair(self):
        self.packet['pairing']='0'*64
        with self.assertRaises(ValueError): merge(self.data,self.ticket,self.packet)
    def test_tamper(self):
        self.packet['profile']['facts'].clear()
        with self.assertRaises(ValueError): merge(self.data,self.ticket,self.packet)
    def test_roundtrip(self):
        self.assertEqual(decode(encode(self.packet,'senha teste longa'),'senha teste longa'),self.packet)
    def test_unknown_fact_metadata_not_shared(self):
        self.data['facts']['nome_completo']['private_path']='private.pdf'
        packet,_=pair(self.data,['nome_completo'])
        self.assertNotIn('private.pdf',str(packet))
    def test_invalid_ticket_version(self):
        self.ticket['version']=2
        self.packet['version']=2
        with self.assertRaises(ValueError): merge(self.data,self.ticket,self.packet)
    def test_invalid_ticket_base(self):
        self.ticket['base']='invalid'; self.packet['base']='invalid'
        with self.assertRaises(ValueError): merge(self.data,self.ticket,self.packet)
