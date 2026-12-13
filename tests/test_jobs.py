import unittest,tempfile,json
from pathlib import Path
from autoform.profile import Profile
from autoform.jobs import Jobs
class JobsTests(unittest.TestCase):
    def setUp(self):
        self.p=Profile();self.p.set_fact('competencias','Excel intermediário; logística','teste',True);self.s=Jobs(self.p)
        self.args=dict(role='Analista',company='Empresa',url='https://example.org/jobs/1',description='Excel avançado logística',source='fixture',location='São Paulo',salary=3000,authorized=True)
        self.id,_=self.s.add(**self.args)
    def test_duplicate(self):self.assertFalse(self.s.add(**dict(self.args,url=self.args['url']+'?utm_source=x'))[1])
    def test_possible_duplicate(self):
        id,_=self.s.add(**dict(self.args,url='https://example.org/jobs/2'));self.assertEqual(self.s.duplicates(id),[self.id])
    def test_authorization(self):
        with self.assertRaises(ValueError):self.s.add(**dict(self.args,authorized=False))
    def test_filter(self):self.assertEqual(len(self.s.search('analista','sao paulo',min_salary=3000)),1);self.assertFalse(self.s.search(min_salary=4000))
    def test_truth(self):self.assertNotIn('Excel avançado',self.s.draft(self.id,'curriculo').text)
    def test_prepare(self):
        with self.assertRaises(ValueError):self.s.prepare(self.id)
        self.s.prepare(self.id,approved=True);self.assertEqual(len(self.s.get(self.id)['documents']),2);self.assertEqual(self.s.get(self.id)['status'],'preparada')
    def test_transition(self):
        with self.assertRaises(ValueError):self.s.transition(self.id,'aceita',confirmed=True)
        self.s.transition(self.id,'enviada',confirmed=True);self.assertEqual(self.s.report()['statuses']['enviada'],1)
    def test_interview(self):
        with self.assertRaises(ValueError):self.s.interview(self.id,'2027-01-01')
        self.s.interview(self.id,'2027-01-01T10:00:00-03:00');self.assertEqual(self.s.report()['interviews'],1)
    def test_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'jobs.csv';p.write_text('role,company,url,description,source\nAuxiliar,X,https://example.org/2,Logística,fixture\n',encoding='utf-8');self.assertEqual(self.s.import_csv(p,authorized=True),1)
    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'report.json';self.s.export(p);self.assertEqual(json.loads(p.read_text(encoding='utf-8'))['summary']['total'],1)

    def test_tasks(self):
        t=self.s.add_task(self.id,'Revisar currículo','2027-01-01T10:00:00-03:00')
        self.assertEqual(self.s.report()['pending_tasks'],1)
        self.s.complete_task(self.id,t);self.assertEqual(self.s.report()['pending_tasks'],0)
    def test_task_invalid_due(self):
        with self.assertRaises(ValueError):self.s.add_task(self.id,'Revisar','2027-01-01')
    def test_web_handoff(self):
        id,_=self.s.add(**dict(self.args,url='https://linkedin.com/jobs/view/123'))
        self.assertEqual(self.s.web_target(id)['policy']['mode'],'assistance_only')
        self.assertFalse(self.s.web_target(self.id)['automation_verified'])
