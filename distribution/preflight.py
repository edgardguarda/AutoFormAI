"""Offline source checks, not a secret scanner or native build."""
import ast, json, sys, os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REQUIRED=('.github/workflows/build.yml','distribution/BUILD_INSTALLER.cmd','distribution/AutoFormAI.iss','distribution/prepare_android.py','mobile/pubspec.yaml','mobile/lib/main.dart','mobile/native/android/MainActivity.kt','autoform/gui.py','INICIAR.cmd')

def check(root=ROOT):
    root=Path(root)
    errors=[]
    for name in REQUIRED:
        if not (root/name).is_file(): errors.append('Arquivo ausente: '+name)
    excluded={'.git','.venv','__pycache__','.dart_tool'}
    generated={('build',),('dist',),('mobile','build'),('mobile','android'),('distribution','Output')}
    def inspect(p):
        parts=p.relative_to(root).parts
        if p.is_symlink():
            errors.append('Link simbólico no fonte: '+str(p.relative_to(root)))
            return False
        if p.is_dir():
            return p.name not in excluded and parts not in generated
        if parts[0] in {'autoform','distribution','tests'} and p.suffix=='.py':
            try: ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
            except (SyntaxError,UnicodeError,OSError) as e: errors.append(str(e))
        n=p.name.lower()
        if any(n.endswith(x) or x+'.' in n for x in ('.afa','.afs','.afk','.jks','.keystore')) or n=='.env' or n.startswith('.env.') or (n.startswith(('client_secret','credentials','token')) and n.endswith(('.json','.env'))):
            errors.append('Possível dado sensível: '+str(p.relative_to(root)))
        if n.endswith(('.zip','.apk','.exe','.partial')): errors.append('Binário/arquivo temporário não esperado no fonte: '+str(p.relative_to(root)))
        return False
    for directory, dirs, files in os.walk(root, followlinks=False):
        base=Path(directory)
        dirs[:]=[name for name in dirs if inspect(base/name)]
        for name in files: inspect(base/name)
    return errors
if __name__=='__main__':
    errors=check(); print(json.dumps({'status':'FAIL' if errors else 'OK','errors':errors},ensure_ascii=False)); sys.exit(bool(errors))
