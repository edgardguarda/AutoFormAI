import argparse, re, shutil, subprocess, tempfile
from pathlib import Path
import xml.etree.ElementTree as ET
NS='http://schemas.android.com/apk/res/android'; A='{'+NS+'}'
ET.register_namespace('android',NS)
def configure(mobile):
    mobile=Path(mobile); app=mobile/'android/app'; gradle=app/'build.gradle.kts'
    text=gradle.read_text(encoding='utf-8')
    if not re.search(r'namespace\s*=\s*"br\.autoform\.autoform_mobile"',text): raise ValueError('Namespace inesperado')
    for key,value in [('minSdk',28),('compileSdk',35)]:
        text,n=re.subn(r'\b'+key+r'\s*=\s*(?:flutter\.\w+|\d+)',f'{key} = {value}',text)
        if n!=1: raise ValueError(f'{key} inesperado')
    for dependency in ('androidx.biometric:biometric:1.1.0', 'androidx.appcompat:appcompat:1.7.0'):
        if dependency not in text: text+=f'\ndependencies {{ implementation("{dependency}") }}\n'
    for src in (mobile/'native/android').glob('*.kt'):
        dest=app/'src/main/kotlin/br/autoform/autoform_mobile'/src.name; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(src,dest)
    manifest=app/'src/main/AndroidManifest.xml'; tree=ET.parse(manifest); root=tree.getroot(); application=root.find('application')
    if application is None: raise ValueError('Manifesto sem application')
    application.set(A+'allowBackup','false'); application.set(A+'label','AutoForm AI')
    overlay=ET.parse(mobile/'native/android/manifest-fragment.xml').getroot()
    for e in overlay.findall('uses-permission'):
        if not any(x.get(A+'name')==e.get(A+'name') for x in root.findall('uses-permission')): root.insert(0,e)
    for e in overlay.find('application').findall('service'):
        for x in list(application.findall('service')):
            if x.get(A+'name')==e.get(A+'name'): application.remove(x)
        application.append(e)
    tree.write(manifest,encoding='utf-8',xml_declaration=True)
    res=app/'src/main/res/xml'; res.mkdir(parents=True,exist_ok=True); shutil.copyfile(mobile/'native/android/autofill_service.xml',res/'autofill_service.xml')
    for styles in (app/'src/main/res').glob('values*/styles.xml'):
        t=ET.parse(styles)
        for s in t.getroot().findall('style'):
            if s.get('name') in ('LaunchTheme','NormalTheme'): s.set('parent','Theme.AppCompat.DayNight.NoActionBar')
        t.write(styles,encoding='utf-8',xml_declaration=True)
    gradle.write_text(text,encoding='utf-8')
def generate_runner(mobile, flutter):
    """Generate only the native runner in isolation; never modify Dart source/tests."""
    mobile=Path(mobile)
    if (mobile/'android').exists(): raise ValueError('Runner já existe')
    with tempfile.TemporaryDirectory(prefix='autoform-runner-') as tmp:
        root=Path(tmp)/'autoform_mobile'
        subprocess.run([flutter,'create','--platforms=android','--org','br.autoform','--project-name','autoform_mobile','--no-pub',str(root)],check=True)
        if not (root/'android/app/build.gradle.kts').is_file(): raise ValueError('Template Android inesperado')
        shutil.copytree(root/'android',mobile/'android')

def main():
    p=argparse.ArgumentParser(); p.add_argument('--existing',action='store_true'); a=p.parse_args(); mobile=Path(__file__).resolve().parents[1]/'mobile'
    if not a.existing:
        if (mobile/'android').exists(): raise SystemExit('Runner existe; use --existing')
        flutter=shutil.which('flutter')
        if not flutter: raise SystemExit('Flutter SDK não encontrado')
        generate_runner(mobile, flutter)
    configure(mobile)
if __name__=='__main__': main()
