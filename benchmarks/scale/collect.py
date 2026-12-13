"""Collect development evidence and verify exact block parity."""
from benchmarks.scale.runner import *
from benchmarks.scale.stress import exercise
from contextlib import closing
from statistics import median
import csv,zstandard
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=HERE.parent
tmp=Path('tmp/scale')
def save(path,d):
    path.write_bytes(json.dumps(d,sort_keys=True,indent=1,allow_nan=False).encode()+b'\n')
profile={}
for k in ['accepted','cache','incremental','exact','signed','combined1','combined2','combined4','combined8']:
    rows=list(csv.DictReader((out/'ablation'/(k+'.csv')).open()))
    assert len(rows)==4 and all(r['sha']=='6ca0db9da105e5857330a143c9b4cd0137a3e96e2d91743098e0d7e04ea7d6b3' for r in rows)
    t=median(float(x['seconds']) for x in rows[1:])
    if k=='accepted':
        base=t
    profile[k]=[round(x,4) for x in (t,base/t,max(float(x['MiB']) for x in rows),median(float(x['verify']) for x in rows[1:]))]
print(profile)
save(out/'ablation/medians.json',profile)
fig,ax=plt.subplots(figsize=(8,4))
ax.barh(list(profile),[v[0] for v in profile.values()],color=['#334155']+['#107d80']*8)
ax.invert_yaxis()
ax.axvline(base/2,color='#da6130',linestyle='--',label='Half baseline')
ax.set_xlabel('Median seconds per 1,000 events, including independent readback')
ax.set_title('Exposed pilot  |  Strict MXB1 at 1%')
ax.legend()
fig.tight_layout()
fig.savefig(out/'figures/wall.png',dpi=150)
def blocks(stream):
    for batch,raw in stream:
        yield raw,[(f.event.entry,f.event.run,f.event.lumi,f.event.number,f.event.native,f.event.auxiliary,
                    f.codes,f.points,f.mask) for f in batch]
reference=tmp/'reference.mxb'
if not reference.exists():
    reference=Path('tmp/b/combined-1-strict.mxb')
assert svc.digest(reference)=='6ca0db9da105e5857330a143c9b4cd0137a3e96e2d91743098e0d7e04ea7d6b3'
original=list(blocks(mxb.decode(reference.read_bytes())[3]))
for name in ['pilot','serial','parallel','par','multi']:
    d=tmp/name
    complete=load(d/'complete.json')
    recs=[]
    actual=[]
    for w,digest in zip(load(d/'plan.json'),complete['records'],strict=True):
        folder=d/sha(canonical(w))
        record=load(folder/'record.json')
        assert sha(canonical(record))==digest
        recs.append(record)
        for method,r in record['methods'].items():
            path=folder/(method+'.mw')
            assert r['bytes']==path.stat().st_size and r['sha']==svc.digest(path)
            data=read(path,dict(w,method=method))
            if method=='strict':
                binding=b'MI42',w['sha'],bytes.fromhex(w['policy']),w['start']
                actual.extend(blocks(mxb._decode(data,binding)[3]))
    assert original==actual
    if name=='serial':
        expected=complete
    if name in ('parallel','par'):
        assert expected==complete
    if name in ('pilot','serial','multi'):
        (out/'manifests'/(name+'_records.json')).write_bytes(canonical(recs)+b'\n')
    log=load(next(d.glob('*.log')))
    print(name,len(actual),log['wall'])
    save(out/'benchmarks'/(name+'.json'),dict(complete=complete,metrics=log,identical_blocks=len(actual)))
with tempfile.TemporaryDirectory() as d,closing(stream.Persistent(dict(temp=d,memory=512),lambda *_:None)) as worker:
    save(out/'benchmarks/stress.json',exercise(worker))
app=Path('tmp/pkg42')
print(zstandard.ZSTD_VERSION,len(load(app/'jobs.json')))
save(out/'logs/studio.json',dict(status=(app/'success').read_text(),jobs=len(load(app/'jobs.json')),
    sha=svc.digest(app/'strict.mxb'),screenshots=len(list((app/'screenshots').glob('*.png')))))
