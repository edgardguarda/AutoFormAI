"""Desktop helpers: no network, no automatic changes to user permissions."""
import os, shutil, subprocess, sys
from pathlib import Path


def data_dir():
    if os.name == 'nt':
        return Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local') / 'AutoFormAI' / 'data'
    return Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local' / 'share') / 'autoform-ai'


def tesseract_path():
    override = os.environ.get('AUTOFORM_TESSERACT')
    if override:
        return override if Path(override).is_file() else None
    found = shutil.which('tesseract')
    if found: return found
    if os.name == 'nt':
        for env in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA'):
            if os.environ.get(env):
                p = Path(os.environ[env]) / 'Tesseract-OCR' / 'tesseract.exe'
                if p.is_file(): return str(p)
    return None


def ocr_status():
    exe = tesseract_path()
    if not exe: return {'available': False, 'languages': [], 'ready': False}
    try:
        p = subprocess.run([exe, '--list-langs'], capture_output=True, text=True, timeout=5, check=True)
        langs = sorted(set(p.stdout.splitlines()) & {'por', 'eng'})
        return {'available': True, 'languages': langs, 'ready': langs == ['eng', 'por']}
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return {'available': True, 'languages': [], 'ready': False}


def chromium_override():
    """Explicitly configured browser only; do not silently launch system binaries."""
    path=os.environ.get('AUTOFORM_CHROMIUM')
    if not path:return None
    candidate=Path(path)
    if not candidate.is_absolute() or not candidate.is_file(): raise ValueError('AUTOFORM_CHROMIUM deve indicar um executável local absoluto')
    return str(candidate)


def browser_status():
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            return Path(p.chromium.executable_path).is_file()
    except Exception:
        return False


def summary(profile):
    from .profile import CATALOG
    keys = {k for fields in CATALOG.values() for k, _ in fields}
    confirmed = sum(k in keys and f.get('confirmed') is True for k, f in profile.data['facts'].items())
    return {'confirmed': confirmed, 'catalog': len(keys), 'records': sum(len(x) for x in profile.data['records'].values())}
