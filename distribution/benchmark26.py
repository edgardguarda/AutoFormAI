"""Synthetic local benchmark; run from project root with python -m distribution.benchmark26."""
import json, platform, statistics, tempfile, time, tracemalloc, sys
from pathlib import Path
from autoform.profile import Profile
from autoform.backup import versioned, recover
from autoform.document_ai import DocumentIndex

def measure(fn, n):
    times=[]
    for _ in range(n):
        start=time.perf_counter(); fn(); times.append((time.perf_counter()-start)*1000)
    return {'n':n,'median_ms':round(statistics.median(times),2),'max_ms':round(max(times),2)}

def main():
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); p=root/'test.afa'; pw='senha ficticia 123'; profile=Profile()
        profile.set_fact('nome_completo','Pessoa Exemplo','Teste',True)
        profile.data['documents']=[{'id':str(i),'text':('Logística estoque controle de qualidade.\n'*100)} for i in range(10)]
        profile.save(p,pw); seq=iter(range(1000)); folder=root/'backups'
        def backup_restore():
            versioned(p,folder,pw); dest=root/f'restore-{next(seq)}.afa'; recover(folder,dest,pw,approved=True)
            assert Profile.open(dest,pw).data==profile.data
        idx=DocumentIndex(profile)
        results={'platform':platform.platform(),'python':sys.version.split()[0],'fixture_bytes':p.stat().st_size,'chunks':len(idx.items),'open':measure(lambda:Profile.open(p,pw),10),'save':measure(lambda:profile.save(p,pw),10),'backup_restore_verify':measure(backup_restore,5),'index':measure(lambda:DocumentIndex(profile),5),'search':measure(lambda:idx.search('logística estoque'),20)}
        tracemalloc.start(); tmp=DocumentIndex(profile); tmp.search('logística estoque'); _,peak=tracemalloc.get_traced_memory(); tracemalloc.stop(); results['index_search_python_peak_bytes']=peak
        print(json.dumps(results,indent=2,ensure_ascii=False))
if __name__=='__main__': main()
