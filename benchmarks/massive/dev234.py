"""E2.3.4 development only."""
import os
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","OMP_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key]="1"
from smoke import (Path, json, clock, save, sha, peak, Fraction, Guarantees, verify,
                   v4, zstd_wrap, median, csv, sys, TOLS, candidates, choose, methods)
from physcompress.massive_hybrid import encode
from independent import canonical
import random
import math
from collections import Counter

OUT = Path('results/e2_3_4')
MAN = OUT/'manifests'
TMP = Path('tmp/e234')
SEEDS = dict(ordinary=78234,stress=78235,factorial=78236)


def sample(name):
    if name=='excluded':
        yield from (r for r in sample('stress') if r[0]!='near')
        return
    u=random.Random(SEEDS[name]).uniform
    if name=='ordinary':
        for j in range(256):
            n=2**(1+j%4)
            local=j//4%2
            ox,oy=u(-.65,.65),u(-.65,.65)
            scale=.25 if local else 1.
            e=[]
            for i in range(n):
                q=2.**u(-1,7)
                x,y=u(-1,1),u(-1,1)
                if local:
                    x,y=ox+scale*x,oy+scale*y
                mu=(0.,.019,2.**u(-12,2),.019*(i%2))[j//8%4]
                e.append((q,x,y,mu))
            yield 'local' if local else 'broad',j//8%4,tuple(e)
    elif name=='stress':
        for cat,n in [('broad',32),('broad',64),('broad',128),('wide',32),('shared',64),
                      ('near',32),('near',64),('islands',64),('islands',32)]:
            e=[]
            for i in range(n):
                q=2.**(u(-80,80) if cat=='wide' else u(-1,7))
                x,y=u(-1,1),u(-1,1)
                mu=0. if i%3==0 else .019
                if cat=='shared':
                    x,y=(i%4)/8,0.
                if cat=='near':
                    x,y,mu=.6+x*1e-6,-.3+y*1e-6,mu*1e-16
                if cat=='islands':
                    x,y=(i%3)*.4+.002*x,.002*y
                e.append((q,x,y,mu))
            yield cat,'mixed',tuple(e)
    elif name=='factorial':
        for n in (8,16,32):
            base=[(2.**u(-1,7),u(-1,1),u(-1,1)) for _ in range(n)]
            for s in (1.,.01,1e-6):
                for mu in (0.,1e-18,.019,10000.):
                    yield s,mu,tuple((q,.5+s*x,-.25+s*y,mu) for q,x,y in base)
    else:
        raise ValueError(name)


def dataset(name):
    rows=list(sample(name))
    return tuple(r[2] for r in rows)


def init():
    MAN.mkdir(parents=True,exist_ok=True)
    TMP.mkdir(parents=True,exist_ok=True)
    # Original digest inventory predates additions. Check frozen codec dependencies.
    for path,digest in json.loads((MAN/'baseline.json').read_text()).items():
        if path!='PhysCompress/Audit.lean' and sha(Path(path).read_bytes().replace(b'\r\n',b'\n'))!=digest:
            raise ArithmeticError(path)
    for name,seed in SEEDS.items():
        rows=list(sample(name))
        b=canonical(rows)
        (MAN/(name+'.json')).write_bytes(b)
        print(name,seed,len(rows),sum(len(e) for _,_,e in rows),sha(b))


def measure(name,tol,method,fn,reps):
    events=dataset(name)
    g=Guarantees(Fraction(tol))
    p=float(100*g.epsilon)
    count=sum(map(len,events))
    history=[]
    for rep in range(reps):
        t=clock()
        blob,info=fn(events,g)
        enc=clock()-t
        t=clock()
        inner=v4.unwrap(blob)
        if inner.startswith(b'PX5'):
            from physcompress.experimental import decode
            output,masks,records,version=decode(blob)
        else:
            output,masks,records,version=v4.decode(blob)
        dec=clock()-t
        t=clock()
        verdict=verify(events,output,g,masks)
        ver=clock()-t
        if not verdict.accepted or (history and digest!=sha(blob)):
            raise ArithmeticError((method,verdict))
        digest=sha(blob)
        if not rep:
            (TMP/f'{name}_{p}_{method}.bin').write_bytes(blob)
        sections=Counter(header=77 if version==4 else 10)
        for r in records:
            sections.update(r['sections'])
        if sum(sections.values())!=len(inner):
            raise ArithmeticError(sections)
        history.append(dict(corpus=name,percent=p,method=method,rep=rep,events=len(events),
            particles=count,inner=len(inner),wrapped=len(blob),bpp=8*len(blob)/count,
            ratio=(20+4*len(events)+32*count)/len(blob),encode=enc,decode=dec,verify=ver,
            pairs=verdict.pairs,max_relative=float(verdict.max_relative),max_q=float(verdict.max_q_factor),
            max_x=float(verdict.max_x),max_y=float(verdict.max_y),peak=peak(),sha256=digest,
            escapes=sum(len(a or ()) for a in masks),raw=sum(a is None for a in masks),
            modes=json.dumps(Counter(str(r['kind']) for r in records),sort_keys=True),
            **info,**sections))
    print(name,p,method,len(blob),round(median(r['encode'] for r in history[-3:]),4),flush=True)
    return history


def baseline(policy):
    def run(events,g):
        blob,log=encode(events,g,policy,True,32)
        return blob,dict(generation=sum(v['seconds'] for row in log for v in row['search'].values()))
    return run


if __name__=='__main__':
    init()
    log=[]
    for name in SEEDS:
        for tol in TOLS if name=='ordinary' else TOLS[:1]:
            for method in ('scalar-hybrid','hybrid'):
                log.extend(measure(name,tol,method,baseline(method),4 if name=='ordinary' else 1))
                save(OUT/'baseline.csv',log)
