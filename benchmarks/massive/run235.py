"""Serial frozen standalone measurement and independent file audit."""
import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key]="1"

import cProfile
import pstats
import struct
import sys
import subprocess
import time
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import dist

import controls
from smoke import peak,save
from frozen235 import (ROOT,MAN,PLAN,STREAMS,METHODS,DENOMS,OPTIONS,sha,audit,write,inputs,json,Path)
from physcompress import codec_v4 as v4, experimental as px, massive_hybrid as old
from physcompress.codec import zstd_wrap
from physcompress.verify_massive import Guarantees,verify,cartesian

clock=time.perf_counter
TMP=Path("tmp/e235")
BUDGET=7200


def check(condition,detail):
    if not condition:
        raise ArithmeticError(detail)


def encode(method,events,g):
    if method.startswith("v4"):
        policy="hybrid" if method=="v4_geometric" else "scalar-hybrid"
        return old.encode(events,g,policy,True,32)
    return px.encode(events,g,style="fast" if method=="px5_fast" else "scalar",**OPTIONS)


def describe(e):
    a=[]
    nearest=float("inf")
    for p,q in combinations(e,2):
        nearest=min(nearest,dist(p[1:3],q[1:3]))
        r,x,y,m=map(F,p)
        s,u,v,n=map(F,q)
        angular=r*s*((x-u)**2+(y-v)**2)
        total=angular+m*s/r+n*r/s
        if total:
            a.append(float(angular/total))
    alpha=sum(a)/len(a) if a else 0
    return dict(n=len(e),minimum=nearest,alpha=alpha,zero_pairs=len(e)*(len(e)-1)//2-len(a),
                separation="tiny" if nearest<1e-5 else "close" if nearest<.01 else "wide",
                fraction="mass" if alpha<.25 else "balanced" if alpha<.75 else "angular")


def subsets(e):
    # Each appended entry contains the new ordinal plus one prior subset.
    sums=[(F(),)*5]
    for p in e:
        v=(*cartesian(p),F(p[3]))
        sums.extend([tuple(a+b for a,b in zip(row,v)) for row in sums])
    return [(t*t-x*x-y*y-z*z,m) for t,x,y,z,m in sums]


def subset_check(source,out,eps):
    for (a,m),(b,n) in zip(source,subsets(out),strict=True):
        check(m==n and abs(a-b)<=eps*(a-m)<=eps*a,"Cartesian subset")
    return len(source)


def inspect(data,method,events,g,inner):
    raw=method=="raw"
    t=clock()
    output,masks,records,version=(controls.decode if raw else px.decode)(data)
    decoding=clock()-t
    check(version==(0 if raw else 4 if method.startswith("v4") else 5),"version")
    check(v4.unwrap(data)==inner,"wrapper")
    header={0:20,4:77,5:10}[version]
    totals=Counter(header=header)
    details=[]
    t=clock()
    for a,b,mask,row in zip(events,output,masks,records,strict=True):
        verdict=verify([a],[b],g,[mask])
        check(verdict.accepted,verdict)
        check(all(struct.pack("<d",p[3])==struct.pack("<d",q[3]) for p,q in zip(a,b,strict=True)),"mass")
        sections=row["sections"]
        totals.update(sections)
        stats={k:float(v) if isinstance(v,F) else v for k,v in vars(verdict).items()}
        details.append(dict(mode=str(row["kind"]),record=sum(sections.values())-sections.get("block_header",0),
                            literals=len(mask or ()),lossless=int(mask is None),**stats,**sections))
    elapsed=clock()-t
    check(sum(totals.values())==len(inner),"sections")
    stats={k:(max if k.startswith("max_") else sum)(r[k] for r in details) for k in vars(verdict)}
    return dict(decode_s=decoding,verify_s=elapsed,literals=sum(d["literals"] for d in details),
                lossless=sum(d["lossless"] for d in details),**stats,**totals),details,output


def profile(events,dest):
    log=[]
    for n in sorted(set(map(len,events))):
        sample=(next(e for e in events if len(e)==n),)
        for method in METHODS:
            pr=cProfile.Profile()
            blob,_=pr.runcall(encode,method,sample,Guarantees())
            inspect(blob,method,sample,Guarantees(),v4.unwrap(blob))
            stats=pstats.Stats(pr)
            for (path,line,fn),v in stats.stats.items():
                if 'physcompress' in path.lower() and fn in (
                    'record','generate','features','accept','choose','verify','assemble','block',
                    'zstd_wrap','decode','candidates','plans','feasible','sensitivity'):
                    log.append(dict(n=n,method=method,file=Path(path).name,function=fn,
                                    calls=v[1],self_s=v[2],inclusive_s=v[3],total_s=stats.total_tt))
    save(dest/"profile.csv",log)


def run(name):
    start=clock()
    dest=ROOT/name
    work=TMP/name
    work.mkdir(exist_ok=True,parents=True)
    dest.mkdir(exist_ok=True,parents=True)
    labels,events,data=inputs(name)
    (dest/"input.json").write_bytes(data)
    manifest=dict(events=len(events),particles=sum(map(len,events)),sha256=sha(data),
                  pairs=sum(len(e)*(len(e)-1)//2 for e in events))
    write(dest/"dataset.json",manifest)
    print(name,manifest,flush=True)
    features=[dict(event=i,**r,**describe(e)) for i,(r,e) in enumerate(zip(labels,events))]
    cart={i:subsets(e) for i,e in enumerate(events) if len(e)<=8}
    hashes={}
    audited=set()
    with (dest/"audit.jsonl").open("w",encoding="utf8",newline="\n") as log, (
          dest/"events.jsonl").open("w",encoding="utf8",newline="\n") as detail:
        for denominator in DENOMS:
            g=Guarantees(F(1,denominator))
            for method in ("raw",*METHODS):
                for rep in range(1 if method=="raw" else 4):
                    t=clock()
                    if method=="raw":
                        blob=zstd_wrap(controls.encode(events,g,False)[0])
                        extra={}
                    else:
                        blob,info=encode(method,events,g)
                    seconds=clock()-t
                    rss=peak()
                    if method.startswith('v4'):
                        extra=dict(generation=sum(v['seconds'] for r in info for v in r['search'].values()))
                    elif method.startswith('px5'):
                        extra=info
                    inner=v4.unwrap(blob)
                    check(zstd_wrap(inner)==blob,"frame settings")
                    if method=="raw":
                        check(inner.startswith(b'SM64') and len(inner)==20+4*len(events)+32*manifest["particles"],"raw")
                    for wrapped,b in enumerate((inner,blob)):
                        key=f"{denominator}_{method}_{wrapped}"
                        path=work/(key+".bin")
                        path.write_bytes(b)
                        data=path.read_bytes()
                        digest=sha(data)
                        check(b==data and hashes.setdefault(key,digest)==digest,key)
                        stats,records,out=inspect(data,method,events,g,inner)
                        check(stats["pairs"]==manifest["pairs"],"pairs")
                        count=0
                        t=clock()
                        if not wrapped and not rep:
                            for i,ref in cart.items():
                                token=(denominator,i,out[i])
                                if token not in audited:
                                    count+=subset_check(ref,out[i],g.epsilon)
                                    audited.add(token)
                            for feat,r in zip(features,records,strict=True):
                                detail.write(json.dumps(dict(denom=denominator,method=method,**feat,**r))+"\n")
                            detail.flush()
                        row=dict(denom=denominator,method=method,rep=rep,wrapped=wrapped,
                                 size=len(data),inner=len(inner),sha256=digest,encode_s=seconds,
                                 peak=rss,audit_peak=peak(),subset_checks=count,elapsed=clock()-start,
                                 supplemental_s=clock()-t,**extra,**stats)
                        log.write(json.dumps(row)+"\n")
                        log.flush()
                    print(name,denominator,method,rep,len(inner),len(blob),round(seconds,4),
                          round(clock()-start,2),flush=True)
    profile(events,dest)


def main():
    write(MAN/"before.json",audit())
    for name in STREAMS:
        start=clock()
        dest=ROOT/name
        dest.mkdir(exist_ok=True,parents=True)
        try:
            with (dest/"benchmark.log").open("wb") as f:
                subprocess.run([sys.executable,"-u",__file__,name],stdout=f,stderr=subprocess.STDOUT,
                               check=True,timeout=BUDGET)
            status="complete"
        except subprocess.TimeoutExpired:
            status="INCOMPLETE"
        write(dest/"status.json",dict(status=status,wall_s=clock()-start))
        print(name,status,flush=True)
    write(MAN/"after.json",audit())


if __name__=="__main__":
    audit()
    if len(sys.argv)==1:
        main()
    else:
        run(sys.argv[1])
