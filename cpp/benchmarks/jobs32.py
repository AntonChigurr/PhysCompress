import json,sys,subprocess,tempfile,time,psutil,hashlib
from pathlib import Path
from dataclasses import asdict
from studio.models import Scope
out=Path('results/e3_2_a/profiling')
def run(n,config,rep):
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)
        req=dict(mode='compress',method='px_fast',scope=asdict(Scope(count=n)),source=str(next(Path('tmp/e241').glob('800*.root'))),
                 artifact=str(path/'out'),memory=1024,workers=1,backend={'python':0,'hybrid':2}.get(config,3),
                 variant=config,threads=int(config[-1]) if config[-1].isdigit() else 1,temp=d)
        (path/'job').write_text(json.dumps(req))
        begin=time.perf_counter()
        p=subprocess.Popen([sys.executable,'cpp/benchmarks/profile32.py',d])
        worker=psutil.Process(p.pid)
        peak=0
        while p.poll() is None:
            try:
                peak=max(peak,sum(q.memory_info().rss for q in [worker,*worker.children()]))
            except psutil.Error:
                pass
            time.sleep(.025)
        elapsed=time.perf_counter()-begin
        if p.returncode:
            raise RuntimeError((path/'error').read_text())
        r=json.loads((path/'result').read_bytes())
        profile=json.loads((path/'profile').read_bytes())
        profile['startup']=profile.pop('start')-begin
        sha=hashlib.sha256((path/'out').read_bytes()).hexdigest()
        assert sha==r['artifact_sha256'] and (r['physical'],r['lossless'],r['objects'],r['pairs'],r['bytes'])==(
            (608,392,6709,11089,132679) if n==1000 else (28,36,472,491,9452))
        import csv
        assert sha in {x['sha256'] for x in csv.DictReader(open('results/e3_1/benchmarks/jobs.csv'))}
        row=dict(n=n,config=config,rep=rep,seconds=elapsed,MiB=peak/2**20,**profile)
        for k in ('physical','lossless','objects','pairs','bytes','errors','unsupported','artifact_sha256','native_reports'):
            row[k]=r.get(k)
        (out/f'{config}-{n}-{rep}.json').write_text(json.dumps(row,indent=1)+'\n')
        print(config,n,rep,elapsed,flush=True)
for config in sys.argv[1:]:
    for n in (1000,64):
        for rep in range(4):
            run(n,config,rep)
