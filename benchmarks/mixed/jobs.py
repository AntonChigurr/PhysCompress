"""Whole Studio job measurements including independent audits, startup and publication."""
import json,hashlib,tempfile,subprocess,sys,psutil,time,csv
from pathlib import Path
from dataclasses import asdict
from studio.models import Scope
from run import save,out,path
def trial(method,rep,tol='1'):
    with tempfile.TemporaryDirectory(dir='tmp') as d:
        dest=Path(d)/'out'
        req=dict(mode='compress',method=method,scope=asdict(Scope(count=1000,tol=tol)),source=str(path),
                 artifact=str(dest),memory=1024,workers=1,threads=4,backend=3,temp=d)
        (Path(d)/'job').write_text(json.dumps(req))
        t=time.perf_counter()
        p=subprocess.Popen([sys.executable,'-m','studio.app','--worker',d])
        child=psutil.Process(p.pid)
        peak=0
        while p.poll() is None:
            try:
                peak=max(peak,sum(x.memory_info().rss for x in [child,*child.children()]))
            except psutil.Error:
                pass
            time.sleep(.025)
        wall=time.perf_counter()-t
        if p.returncode:
            raise RuntimeError((Path(d)/'error').read_text())
        r=json.loads((Path(d)/'result').read_bytes())
        sha=hashlib.sha256(dest.read_bytes()).hexdigest()
        assert r['events']==1000 and r['objects']==6709 and r['artifact_sha256']==sha
        if method=='mxb1':
            assert sha==hashlib.sha256(Path('tmp/b/combined-1-strict.mxb').read_bytes()).hexdigest()
        elif tol=='1':
            assert sha in {x['sha256'] for x in csv.DictReader(open('results/e3_1/benchmarks/jobs.csv'))}
        info=dict(method=method,tol=tol,rep=rep,seconds=wall,MiB=peak/2**20,events=r['events'],objects=r['objects'],
                  bytes=r['bytes'],sha=sha,physical=r['physical'],lossless=r['lossless'],pairs=r['pairs'],
                  native=r['native_seconds'],encode=r['encode_s'],verify=r['verify_s'],decode=r['decode_s'],
                  **r.get('timing',{}))
        info.update({k:v for k,v in r.get('measurements',{}).items() if k.endswith('_s')})
        print(method,tol,rep,wall,info['bytes'],flush=True)
        return info

if __name__=='__main__':
    results=[]
    for method in sys.argv[1:]:
        if method=='sweep':
            for t in ('0.01','0.1','0.5','5'):
                results.append(trial('px_fast',0,t))
        else:
            for i in range(4):
                results.append(trial(method,i))
                save('summary.csv',results)
    save('summary.csv',results)
