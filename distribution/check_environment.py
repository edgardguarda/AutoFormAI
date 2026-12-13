"""Check exact direct/runtime pins offline. Does not certify security or reproducibility."""
import json, sys
from pathlib import Path
from importlib.metadata import version, PackageNotFoundError

def check(path):
    results={}
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        line=line.strip()
        if not line or line.startswith('#'):continue
        if line.count('==')!=1:raise ValueError('Esperada uma versão exata por linha')
        name,expected=line.split('==')
        try: installed=version(name)
        except PackageNotFoundError:installed=None
        results[name]={'expected':expected,'installed':installed,'ok':installed==expected}
    return results
if __name__=='__main__':
    result=check(Path(__file__).with_name('requirements-runtime.txt'))
    print(json.dumps(result,indent=2));sys.exit(not all(row['ok'] for row in result.values()))
