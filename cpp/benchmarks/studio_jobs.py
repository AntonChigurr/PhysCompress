"""Serial Studio worker jobs including startup, adapters, audit and publication."""
import json,sys,subprocess,tempfile,csv,time,os
from pathlib import Path
from dataclasses import asdict
from studio.models import Scope
from studio.services import digest,frames
import hashlib
from physcompress.atlas.container import decode
from physcompress.atlas.ingest import research

def run(n,backend,method,root):
    d=Path(root)
    source=next(Path('tmp/e241').glob('800*.root'))
    req=dict(mode='compress',method=method,scope=asdict(Scope(count=n)),source=str(source),
             artifact=str(d/'out'),memory=1024,workers=1,backend=backend,temp=str(d))
    (d/'job').write_text(json.dumps(req))
    t=time.perf_counter()
    code=subprocess.call([sys.executable,'-m','studio.app','--worker',str(d)])
    elapsed=time.perf_counter()-t
    if code:
        raise RuntimeError((d/'error').read_text())
    r=json.loads((d/'result').read_bytes())
    info=dict(corpus='atlas' if n==1000 else 'demo',backend=r['backend'],method=method,
              seconds=elapsed,objects=r['objects'],physical=r['physical'],lossless=r['lossless'],pairs=r['pairs'],
              sha256=r['artifact_sha256'],**r['accounting'],python_peak=r['peak_MiB'],
              native_peak=max([0]+[v['peak']/2**20 for v in r.get('native_reports',[])]))
    if method=='px_fast':
        assert (r['physical'],r['lossless'],r['objects'])==((608,392,6709) if n==1000 else (28,36,472))
    return info

if __name__=='__main__':
    results=[]
    for n in (64,1000):
        for method in ('px_fast','shuffle'):
            hashes=set()
            for rep in range(4):
                for backend in (0,2):
                    with tempfile.TemporaryDirectory() as d:
                        row=run(n,backend,method,d)
                    hashes.add(row['sha256'])
                    assert len(hashes)==1
                    results.append(dict(rep=rep,**row))
                    print(n,method,backend,rep,row['wrapped'],round(row['seconds'],3),flush=True)
                    with open('results/e3_1/benchmarks/jobs.csv','w',newline='') as f:
                        w=csv.DictWriter(f,list(dict.fromkeys(k for x in results for k in x)),lineterminator='\n')
                        w.writeheader()
                        w.writerows(results)
