"""Host copy probes and independent final report consistency checks."""
import sys,time,json,csv,mmap,tempfile,struct,statistics,hashlib
from pathlib import Path
from contextlib import closing
from studio.stream import pack,Persistent,windows
from studio.models import Scope
from studio.services import frames,unpack
from physcompress.atlas.ingest import research
from physcompress.atlas.conversion import project
base=Path('results/e3_2_a')
root=next(Path('tmp/e241').glob('800*.root'))
points=[q for e in research(root,64) if (q:=project(e)[0]) is not None]
expected=pack(points)
results=[]
with tempfile.TemporaryDirectory() as d:
    for rep in range(4):
        for mode in ('json','binary','file','mmap'):
            start=time.perf_counter()
            if mode=='json':
                data=pack(json.loads(json.dumps(points)))
            else:
                data=pack(points)
                if mode in ('file','mmap'):
                    with tempfile.TemporaryFile(dir=d) as f:
                        f.write(data)
                        f.seek(0)
                        if mode=='mmap':
                            with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
                                data=m[:]
                        else:
                            data=f.read()
            seconds=time.perf_counter()-start
            assert data==expected
            results.append(dict(rep=rep,mode=mode,bytes=len(data),seconds=seconds))
    for n in (64,1000):
        jobs=[json.loads(p.read_bytes()) for p in (base/'profiling').glob(f'*-{n}-*.json')]
        assert len(jobs)==44
        for k in ('artifact_sha256','physical','lossless','objects','pairs','errors','unsupported'):
            assert all(row[k]==jobs[0][k] for row in jobs),k
        for r in jobs:
            if r['config']!='python':
                reports=r['native_reports']
                assert sum(v['exact']['pairs'] for v in reports if v.get('verified') and v['format']=='AT1')==r['pairs']
        print(n,len(jobs),jobs[0]['artifact_sha256'],jobs[0]['errors']['compression_mu'])
with (base/'benchmarks/transport.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,results[0],lineterminator='\n')
    w.writeheader()
    w.writerows(results)
for mode in ('json','binary','file','mmap'):
    print(mode,statistics.median(r['seconds'] for r in results if r['mode']==mode and r['rep']))
