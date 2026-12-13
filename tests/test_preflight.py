import tempfile, unittest
from pathlib import Path
from distribution.preflight import check, REQUIRED

class PreflightTests(unittest.TestCase):
    def test_sensitive_source_paths(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in REQUIRED:
                p=root/name; p.parent.mkdir(parents=True,exist_ok=True); p.touch()
            self.assertEqual(check(root),[])
            for name in ('.env.local','mobile/native/android/credentials.json','profile.afa.lock','export.partial'):
                p=root/name; p.parent.mkdir(parents=True,exist_ok=True); p.touch()
            self.assertEqual(len(check(root)),4)
    def test_missing_and_invalid_python(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'autoform').mkdir(); (root/'autoform/bad.py').write_text('def :')
            self.assertEqual(len(check(root)),len(REQUIRED)+1)

    def test_symlink_to_excluded_directory(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in REQUIRED:
                p=root/name; p.parent.mkdir(parents=True,exist_ok=True); p.touch()
            target=root/'real'; target.mkdir()
            try: (root/'.venv').symlink_to(target, target_is_directory=True)
            except (OSError,NotImplementedError): self.skipTest('symlink indisponível')
            self.assertTrue(any('Link simbólico' in e for e in check(root)))

    def test_generated_directories_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            for name in REQUIRED:
                p=root/name; p.parent.mkdir(parents=True,exist_ok=True); p.touch()
            p=root/'distribution/Output/installer.exe'; p.parent.mkdir(parents=True); p.touch()
            p=root/'autoform/__pycache__/token.json'; p.parent.mkdir(parents=True); p.touch()
            self.assertEqual(check(root),[])
