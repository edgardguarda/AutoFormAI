import unittest, os, subprocess
from unittest.mock import patch
from autoform.desktop import summary, data_dir, tesseract_path, ocr_status
from autoform.profile import Profile

class DesktopTests(unittest.TestCase):
    def test_summary(self):
        p=Profile(); p.set_fact('nome_completo','Pessoa Exemplo','Teste',True); p.set_fact('cidade','Teste','Teste',False)
        self.assertEqual(summary(p)['confirmed'],1)
        self.assertGreater(summary(p)['catalog'],1)
    def test_data_dir(self): self.assertTrue(data_dir().is_absolute())
    def test_ocr_invalid_override(self):
        with patch.dict(os.environ,{'AUTOFORM_TESSERACT':'/missing/invalid.exe'}): self.assertIsNone(tesseract_path())
    def test_ocr_languages(self):
        with patch('autoform.desktop.tesseract_path',return_value='test'),patch('autoform.desktop.subprocess.run',return_value=subprocess.CompletedProcess([],0,'eng\npor\n', '')): self.assertTrue(ocr_status()['ready'])
    def test_ocr_missing_language(self):
        with patch('autoform.desktop.tesseract_path',return_value='test'),patch('autoform.desktop.subprocess.run',return_value=subprocess.CompletedProcess([],0,'eng\n', '')): self.assertFalse(ocr_status()['ready'])
    def test_ocr_timeout(self):
        with patch('autoform.desktop.tesseract_path',return_value='test'),patch('autoform.desktop.subprocess.run',side_effect=subprocess.TimeoutExpired([],5)): self.assertFalse(ocr_status()['ready'])
