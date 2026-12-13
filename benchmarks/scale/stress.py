"""Exact Cartesian differential test and small signed arithmetic microbenchmark."""
import tempfile,time,json,os,sys
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from itertools import combinations
from flint import arb,ctx
from physcompress.atlas.search import boxes,subsets
from physcompress.atlas.mixed_audit import reserve
from physcompress.atlas.mxb import guarantees
from studio.stream import Persistent

def norm(p):
    return p[0]**2-sum(x*x for x in p[1:])
def add(points):
    return tuple(map(sum,zip(*points)))
def ball(x):
    return arb(x.numerator)/x.denominator

def fixtures():
    # Rational Lorentz boost, fixed spacelike second vector.
    for n in range(2,9):
        for z in (0,F(1,10**10),1):
            for sign in (-1,1):
                for t in (0,1):
                    a=[(1,0,0,0),(1,2,z,0)]+[(3,sign,0,0)]*(n-2)
                    b=a.copy()
                    if t:
                        b[0]=(F(1000001,999999),F(2000,999999),0,0)
                    yield a,b
        yield [(1,0,0,0),(1,2,0,0),(1,2,0,0)],[(1,0,0,0),(1,2,0,0),(1,2,0,0)]
        a=[(4,0,0,0),(1,2,0,0)]+[(3,0,0,0)]*(n-2)
        yield a,[(F(4000004,999999),F(8000,999999),0,0),*a[1:]]

def case(a,b):
    n=len(a)
    mu=list(map(norm,a))
    assert mu==list(map(norm,b))
    edges={}
    for i,j in combinations(range(n),2):
        r=norm(add([a[i],a[j]]))
        edges[i,j]=r-mu[i]-mu[j],norm(add([b[i],b[j]]))-r
    truth=True
    for mask in range(1,1<<n):
        def sq(p):
            return norm(add([x for i,x in enumerate(p) if mask>>i&1]))
        r=sq(a)
        truth &= 100*abs(sq(b)-r)<=abs(r)
    return mu,edges,truth

def gray(mu,edges):
    # Exact rational accumulator only. Remove terms without interval drift.
    prev=r=d=0
    for k in range(1,1<<len(mu)):
        mask=k^(k>>1)
        j=(prev^mask).bit_length()-1
        s=1 if mask>prev else -1
        r+=s*mu[j]
        for i in range(len(mu)):
            if (mask&prev)>>i&1:
                x,y=edges[min(i,j),max(i,j)]
                r+=s*x
                d+=s*y
        if 100*abs(d)>abs(r):
            return False
        prev=mask
    return True

def exercise(worker=None):
    stats=Counter()
    with ctx.workprec(160):
        eps=arb(1)/100
        for a,b in fixtures():
            mu,edges,truth=case(a,b)
            stats['events']+=1
            stats['negative']+=any(r<0 for r,d in edges.values())
            stats['accepted']+=truth
            start=time.perf_counter()
            assert gray(mu,edges)==truth
            stats['gray_s']+=time.perf_counter()-start
            codes=[0]+[1]*(len(a)-1)
            rows=[(0,0,0,0,ball(x)) for x in mu]
            terms={k:(ball(r),ball(d)) for k,(r,d) in edges.items()}
            debt=ball(sum(-x for x in mu if x<0))
            ok=reserve(terms,codes,debt,eps)=='pass'
            assert not ok or truth
            stats['reserve']+=ok
            start=time.perf_counter()
            assert subsets(rows,terms,codes,eps)==truth
            stats['arb_dp_s']+=time.perf_counter()-start
            if worker:
                start=time.perf_counter()
                worker.invoke('signed',boxes(rows,terms,codes),guarantees('1'))
                assert worker.results[-1]['pass']==truth
                stats['native_ipc_s']+=time.perf_counter()-start
    return stats

if __name__=='__main__':
    from contextlib import closing
    with tempfile.TemporaryDirectory() as d, closing(Persistent(dict(temp=d,memory=512),lambda *_:None)) as worker:
        print(json.dumps(exercise(worker),indent=2))
