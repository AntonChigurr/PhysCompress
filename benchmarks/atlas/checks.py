"""Supplementary source checks, matched records and bounded block processing."""
from pilot import *
from physcompress.atlas.container import batches,decode
from physcompress.atlas.conversion import arb
from physcompress.atlas.ingest import research
import csv
import uproot
import math

def inspect():
    summary=[]
    for n,group in [(15006,'photon'),(15003,'lep'),(15005,'lep')]:
        path,_=source(n)
        counts=Counter()
        for e in education(path,group):
            for pt,eta,phi,energy in struct.iter_unpack('<4f',e['bytes']):
                if not all(map(math.isfinite,(pt,eta,phi,energy))) or min(pt,energy)<=0:
                    counts['invalid']+=1
                    continue
                mass2=arb(energy)**2-(arb(pt)*arb(eta).cosh())**2
                counts['negative' if mass2<0 else 'nonnegative' if mass2>=0 else 'uncertain']+=1
        summary.append(dict(record=n,**counts))
    save(A/'mass_sign.csv',summary)
    events,token,_=load()
    for e in events:
        for a in e.groups:
            check(np.isfinite(a).all() and (a[:,0]>0).all() and (abs(a[:,2])<=math.pi+1e-6).all(),'domain')
    with (R/'selection.csv').open() as f:
        check(len({(r['run'],r['event']) for r in csv.DictReader(f)})==len(events),'duplicates')
    pairs=[]
    for s in ('combined',*NAMES):
        for d in TOLS if s=='combined' else (100,):
            a,b=[v4.unwrap((TMP/f'{s}_{d}_px_{m}.bin').read_bytes()) for m in ('scalar','fast')]
            pairs.append(dict(scope=s,denom=d,same_body=a[4:-4]==b[4:-4],
                              changed=sum(x!=y for x,y in zip(a,b,strict=True))))
    save(R/'matched.csv',pairs)
    with (R/'geometry.csv').open() as f:
        mixed=[r for r in csv.DictReader(f) if r['scope']=='combined' and r['denom']=='100'
               and sum(n>0 for n in events[int(r['entry'])].counts)>1]
    sizes=[]
    g=Guarantees(F(1,100))
    for rep in range(4):
        start=clock()
        total=0
        amounts=Counter()
        for sl in batches(events):
            batch=events[sl]
            points=[project(e)[0] for e in batch]
            blob,costs,t=encode(batch,points,'px_fast',g,token)
            out,details=reconcile(blob,batch,token,'px_fast',points,costs,g)
            for e,p,(_,q,_,_) in zip(batch,points,out,strict=True):
                if p is not None:
                    check(external([r for group in e.groups for r in group],p,q,[export(a) for a in q],g)[0]=='pass','external')
            total+=len(blob)
            amounts.update({k:details.get(k,0) for k in 'inner format identity auxiliary blocks fallback mass coordinates codec_metadata delta'.split()})
        sizes.append(dict(rep=rep,seconds=clock()-start,independent_frames=total,peak=rss_peak(),**amounts))
    save(R/'blocks.csv',sizes)
    result=dict(mixed=len(mixed),mixed_eligible=sum(int(r['eligible']) for r in mixed),
                mixed_saved=sum(int(r['saved']) for r in mixed),finite_domain=sum(sum(e.counts) for e in events),
                root_bytes=sum(p.stat().st_size for p in CACHE.glob('*.root')))
    write(R/'checks.json',result)
    print(result,pairs,summary,sizes)

if __name__=='__main__':
    inspect()
