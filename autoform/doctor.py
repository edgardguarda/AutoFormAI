"""Local diagnostics: no secrets, network requests or installation."""
import sys, shutil, importlib.util, json
from importlib.metadata import version, PackageNotFoundError

def report():
    packages={}
    for name in ('cryptography','PyMuPDF','python-docx','Pillow','pytesseract','reportlab','playwright','pyinstaller'):
        try: packages[name]=version(name)
        except PackageNotFoundError: packages[name]=None
    from .desktop import ocr_status, browser_status, chromium_override
    try: override="configured" if chromium_override() else "not_configured"
    except ValueError: override="invalid"
    return {'chromium_override_status':override,'ocr':ocr_status(),'playwright_managed_chromium_present':browser_status(),'python':sys.version.split()[0],'python_supported':sys.version_info >= (3,11),'tkinter':importlib.util.find_spec('tkinter') is not None,'packages':packages,'tools':{k:bool(shutil.which(k)) for k in ('tesseract','flutter','dart','chromium','java','adb','gradle','git','gh','ollama','pip-audit','ISCC')}}
if __name__=='__main__': print(json.dumps(report(),indent=2))
