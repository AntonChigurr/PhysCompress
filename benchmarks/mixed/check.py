"""Recompute signed checks from Cartesian sums on the published strict candidate."""
from run import *
from physcompress.atlas.mxb import decode,MU
from physcompress.atlas.mixed_audit import vector,original,cross
from itertools import combinations
from flint import arb,ctx
from math import comb

def square(vectors):
    e,x,y,z=(sum(p[k] for p in vectors) for k in range(4))
    return e*e-x*x-y*y-z*z

def check():
    blob=(tmp/'combined-1-strict.mxb').read_bytes()
    eps=arb(1)/100
    stats=Counter()
    pairs=[]
    masks=[]
    for (block,_),(ev,_) in zip(decode(blob)[3],windows(path,Scope(count=1000),tick),strict=True):
        for frame,e in zip(block,ev,strict=True):
            a=[vector(original(k,r)) for k,r in flat(e)]
            b=[vector((*r,MU) if len(r)==3 else r) for r in frame.rows]
            codes=frame.codes
            if not any(v[4]<0 for v in a):
                continue
            n=len(a)
            for i,j in combinations(range(n),2):
                r=cross(a[i],a[j])
                diff=abs(cross(b[i],b[j])-r)
                pair='EE' if codes[i] and codes[j] else 'SE' if codes[i] or codes[j] else 'SS'
                if pair!='EE':
                    assert diff<=eps*abs(r)
                else:
                    diff=arb(0)
                pairs.append(dict(entry=e.entry,i=i,j=j,kind=pair,cross=float(r),error=float(diff),
                    relative=float(diff/abs(r)) if abs(r)>0 else ''))
            if n<=8:
                for size in range(2,n+1):
                    for ids in combinations(range(n),size):
                        x=square([a[i] for i in ids])
                        y=square([b[i] for i in ids])
                        error=arb(0) if all(codes[i] for i in ids) else abs(x-y)
                        assert error<=eps*abs(x)
                        masks.append(dict(entry=e.entry,mask=sum(1<<i for i in ids),M2=float(x),
                            error=float(error),relative=float(error/abs(x)) if abs(x)>0 else ''))
            stats[n]+=1
    save('logs/signed_pairs.csv',pairs)
    save('logs/subsets.csv',masks)
    print(stats)
    print(len(pairs),min(x['cross'] for x in pairs),max(x['relative'] for x in pairs))
    print(len(masks),min(abs(x['M2']) for x in masks),max(x['relative'] for x in masks))
with ctx.workprec(320):
    check()
