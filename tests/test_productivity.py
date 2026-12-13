import unittest,io,json
from datetime import datetime,timezone
from autoform.profile import Profile
from autoform.jobs import Jobs
from autoform.productivity import execute, reminders, compare_offer, settings, interview
from autoform.google_read import request
class ProductivityTests(unittest.TestCase):
    def setUp(self):
        self.p=Profile();self.j=Jobs(self.p);self.id=self.j.add(role='Analista',company='Teste',url='https://example.com/job',description='Excel',source='manual',authorized=True)[0]
    def test_dashboard(self):self.assertEqual(execute(self.p,'relatório')['total'],1)
    def test_unknown(self):
        with self.assertRaises(ValueError):execute(self.p,'envie meu CPF')
    def test_tasks(self):
        self.j.add_task(self.id,'Revisar','2026-01-01T10:00:00+00:00');self.assertEqual(len(execute(self.p,'pendências')),1)
        self.assertTrue(reminders(self.p,datetime(2026,1,2,tzinfo=timezone.utc))[0]['overdue'])
    def test_settings(self):
        settings(self.p,12);self.assertEqual(self.p.data['productivity_settings']['reminder_hours'],12)
        with self.assertRaises(ValueError):settings(self.p,169)
    def test_offer(self):self.assertEqual(compare_offer(3000,500,200,220)['monthly_comparable'],'3300.00')
    def test_offer_bad(self):
        for h in (0,'NaN',-1):
            with self.assertRaises(ValueError):compare_offer(100,0,0,h)
    def test_interview(self):self.assertEqual(interview(self.p,self.id)['evidence'],[])
    def test_google_consent(self):
        with self.assertRaises(ValueError):request('gmail','abc')
    def test_google_get(self):
        for service in ('gmail','drive','calendar'):
            def fake(req,timeout):
                self.assertEqual(req.get_method(),'GET');self.assertEqual(req.get_header('Authorization'),'Bearer abc');self.assertEqual(timeout,15);return io.BytesIO(b'{"items":[]}')
            self.assertEqual(request(service,'abc',consent=True,transport=fake),{'items':[]})
    def test_google_invalid(self):
        with self.assertRaises(ValueError):request('gmail','abc\nsecret',consent=True)
        with self.assertRaises(ValueError):request('gmail','abc',consent=True,message_id='../x')
    def test_google_large(self):
        with self.assertRaises(ValueError):request('drive','abc',consent=True,transport=lambda *a,**k:io.BytesIO(b'x'*1000001))
