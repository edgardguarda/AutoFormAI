import unittest,tempfile,struct,zipfile,shutil
from pathlib import Path
from distribution.prepare_android import configure,A
from distribution.verify_artifacts import verify
import xml.etree.ElementTree as ET
class BuildTests(unittest.TestCase):
    def test_overlay(self):
        with tempfile.TemporaryDirectory() as d:
            m=Path(d); shutil.copytree(Path(__file__).resolve().parents[1]/'mobile/native',m/'native'); app=m/'android/app'; main=app/'src/main'; main.mkdir(parents=True)
            g=app/'build.gradle.kts';g.write_text('namespace = "br.autoform.autoform_mobile"\nminSdk = flutter.minSdkVersion\ncompileSdk = flutter.compileSdkVersion')
            p=main/'AndroidManifest.xml';p.write_text('<manifest xmlns:android="http://schemas.android.com/apk/res/android"><application><activity android:name=".MainActivity"/></application></manifest>')
            configure(m);configure(m);r=ET.parse(p).getroot();self.assertEqual(r.find('application').get(A+'allowBackup'),'false');self.assertEqual(len(r.findall('application/service')),1);self.assertEqual(len(r.findall('uses-permission')),1);self.assertEqual(g.read_text().count('androidx.biometric:biometric:1.1.0'),1);self.assertTrue((main/'kotlin/br/autoform/autoform_mobile/MainActivity.kt').exists())
    def test_invalid_exe(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.exe';p.write_bytes(b'MZ')
            with self.assertRaises(ValueError):verify(p)
    def test_pe_structure(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.exe';h=bytearray(64);h[:2]=b'MZ';struct.pack_into('<I',h,60,64);p.write_bytes(h+b'PE\0\0'+struct.pack('<H',0x8664)+bytes(18));self.assertEqual(len(verify(p)['sha256']),64)
    def test_incomplete_apk(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.apk'
            with zipfile.ZipFile(p,'w') as z:z.writestr('AndroidManifest.xml','test')
            with self.assertRaises(ValueError):verify(p)
    def test_apk_structure(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.apk'
            with zipfile.ZipFile(p,'w') as z:
                for n in ['AndroidManifest.xml','classes.dex','lib/arm64-v8a/libflutter.so']:z.writestr(n,'fixture')
            self.assertEqual(verify(p)['file'],'x.apk')
