"""Whole Studio job measurements including independent audits, startup and publication."""
import json,hashlib,tempfile,subprocess,sys,psutil,time,csv
from pathlib import Path
from dataclasses import asdict
from studio.models import Scope
out=Path('results/e2_4_2_a')
path=next(Path('tmp/e241').glob('800*.root'))
def trial(variant,rep):
    method='mxb1'
    tol='1'
    with tempfile.TemporaryDirectory(dir='tmp') as d:
        dest=Path(d)/'out'
        req=dict(mode='compress',method=method,scope=asdict(Scope(count=1000,tol=tol)),source=str(path),
                 artifact=str(dest),memory=1024,workers=1,experiment=variant,threads=int(variant[-1]) if variant[-1].isdigit() else 4,backend=3,temp=d)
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
            assert sha=='6ca0db9da105e5857330a143c9b4cd0137a3e96e2d91743098e0d7e04ea7d6b3'
            if variant=='accepted':
                Path('tmp/scale/reference.mxb').write_bytes(dest.read_bytes())
        elif tol=='1':
            assert sha in {x['sha256'] for x in csv.DictReader(open('results/e3_1/benchmarks/jobs.csv'))}
        info=dict(variant=variant,method=method,tol=tol,rep=rep,seconds=wall,MiB=peak/2**20,events=r['events'],objects=r['objects'],
                  bytes=r['bytes'],sha=sha,physical=r['physical'],lossless=r['lossless'],pairs=r['pairs'],
                  native=r['native_seconds'],encode=r['encode_s'],verify=r['verify_s'],decode=r['decode_s'],
                  **r.get('timing',{}))
        info.update({k:v for k,v in r.get('measurements',{}).items() if k.endswith('_s')})
        assert (r['coverage']['mixed'],r['coverage']['canonical'],r['coverage']['signed'],r['pairs'])==(308,6036,347,26307)
        print(variant,tol,rep,wall,info['bytes'],flush=True)
        return info


if __name__=='__main__':
    for v in sys.argv[1:]:
        with (out/'ablation'/(v+'.csv')).open('w',newline='') as f:
            for rep in range(4):
                row=trial(v,rep)
                if not rep:
                    w=csv.DictWriter(f,list(row),lineterminator='\n')
                    w.writeheader()
                w.writerow(row)
                f.flush()
