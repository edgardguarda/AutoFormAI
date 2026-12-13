import unittest, subprocess, sys, struct, json
from unittest.mock import patch
from autoform.integration_probe import native_probe,jobs_probe,model_probe,google_probe
class Integration25(unittest.TestCase):
    def test_native_process(self): self.assertEqual(native_probe()['status'],'real_local')
    def test_native_deep_message(self):
        raw=b'['*2000+b'0'+b']'*2000; ping=b'{"op":"ping"}'
        out=subprocess.run([sys.executable,'-m','autoform.native_host'],input=struct.pack('=I',len(raw))+raw+struct.pack('=I',len(ping))+ping,capture_output=True,check=True,timeout=10).stdout
        n=struct.unpack('=I',out[:4])[0]; self.assertFalse(json.loads(out[4:4+n])['ok']);self.assertTrue(json.loads(out[8+n:])['ok'])
    def test_jobs_consent(self):
        with patch('autoform.integration_probe.fetch') as f:
            with self.assertRaises(ValueError): jobs_probe('Lever','test')
            f.assert_not_called()
    def test_jobs_simulated(self):
        with patch('autoform.integration_probe.fetch',return_value=[{'text':'Cargo','hostedUrl':'https://jobs.lever.co/test/1','descriptionPlain':'Texto'}]): self.assertEqual(jobs_probe('Lever','test',consent=True)['imported'],1)
    def test_google_no_records_logged(self):
        with patch('autoform.integration_probe.request',return_value={'items':[{'summary':'private'}]}): self.assertNotIn('private',str(google_probe('calendar','fake',consent=True)))
    def test_model_simulated(self):
        class Fake:
            def choose(self,*a):return {'ids':['A']}
            def embed(self,*a):return [1.,2.]
        self.assertEqual(model_probe(Fake())['dimensions'],2)
