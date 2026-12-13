"""Adapt decoded f32 outputs to the accepted verifier without requantizing them."""
from collections import Counter
from itertools import combinations
from types import SimpleNamespace
from flint import ctx
import numpy as np
from physcompress.atlas import mixed_audit as authority
from physcompress.atlas.mixed_obs import Diagnostics
from physcompress.atlas.conversion import convert,external
from physcompress.atlas.mxb import flat,guarantees
from physcompress.atlas.ingest import check


def aligned(e,f,exact=False):
    check((e.entry,e.run,e.lumi,e.number,e.counts,e.auxiliary)==
          (f.entry,f.run,f.lumi,f.number,f.counts,f.auxiliary),"alignment")
    for x,y in zip(e.groups,f.groups,strict=True):
        check(x.dtype==y.dtype==np.float32,"dtype")
        if exact:
            check(x.tobytes()==y.tobytes(),"word loss")
        elif x.shape[1]==4:
            check(x[:,3].tobytes()==y[:,3].tobytes(),"mass")


def pairs(rows,out,s):
    # Diagnostic only. Decisions are made by the exact and interval authorities.
    a,b=map(lambda seq:list(map(authority.vector,seq)),(rows,out))
    for i,j in combinations(range(len(a)),2):
        r=authority.cross(a[i],a[j])
        d=abs(authority.cross(b[i],b[j])-r)
        if abs(r)>0:
            s["max_pair"]=max(s["max_pair"],float(d/abs(r)))
        else:
            s["zero_or_enclosed"]+=1


def check_event(e,f,mask,g,s,diag):
    xs,ys=flat(e),flat(f)
    rows=[authority.original(k,r) for k,r in xs]
    target=[authority.original(k,r) for k,r in ys]
    active=[]
    codes=[]
    invalid=set()
    for i,(a,b) in enumerate(zip(rows,target,strict=True)):
        code=1 if a[3]<0 else (4 if mask[i] else 0)
        codes.append(code)
        if code:
            check(xs[i][1].tobytes()==ys[i][1].tobytes(),"escaped")
        else:
            try:
                convert(b)
                authority.vector(b)
                active.append(i)
            except (ValueError,ArithmeticError):
                invalid.add(i)
    if invalid:
        s["invalid_domain"]+=1
        return invalid
    if diag is not None:
        diag.visit(e,SimpleNamespace(rows=[tuple(map(float,v)) for _,v in ys]),"external")
        pairs(rows,target,s)
    a=[rows[i] for i in active]
    b=[target[i] for i in active]
    src=list(map(convert,a))
    dst=list(map(convert,b))
    bad=set()
    verdict=authority.verify([src],[dst],g,offenders=bad)
    s["zero_violations"]+=verdict.zero_violations
    if not verdict.accepted:
        return {active[i] for i,_ in bad} or set(active)
    for precision in (160,320):
        local=Counter()
        with ctx.workprec(precision):
            status,metrics=external(a,src,dst,b,g)
            if status=="pass":
                status,kind=authority.certificate(rows,target,codes,g,"strict",local)
            if status!="unresolved":
                break
    if status!="pass":
        s[status]+=1
        return set(active)
    for key in ("SS","SE","EE","masks"):
        s[key]+=local[key]
    s[kind]+=1
    s["passed"]+=1
    return set()


def audit(events,decoded,mask,tol,diagnostics=True):
    g=guarantees(tol)
    s=Counter()
    diag=Diagnostics() if diagnostics else None
    repairs=mask.copy()
    i=0
    for e,f in zip(events,decoded,strict=True):
        aligned(e,f)
        n=sum(e.counts)
        s["objects"]+=n
        s["events"]+=1
        fixed=np.array([k==3 and row[3]<0 for k,row in flat(e)],bool)
        m=mask[i:i+n]
        s["whole"]+=int(n>0 and (m|fixed).all())
        s["repaired_whole"]+=int(n>0 and m.any() and (m|fixed).all())
        s["fixed"]+=int(fixed.sum())
        s["repaired"]+=int(m.sum())
        bad=check_event(e,f,m,g,s,diag)
        if bad:
            s["violations"]+=1
            idx=i+np.array(sorted(bad))
            repairs[idx]=True
            # Retest a localized repair. Mixed edges to restored objects can change.
            if not (repairs[i:i+n]|fixed).all():
                from dataclasses import replace
                groups=[x.copy() for x in f.groups]
                restored=replace(f,groups=tuple(groups))
                for j,((_,x),(_,y)) in enumerate(zip(flat(e),flat(restored))):
                    if j in bad:
                        y[:]=x
                if check_event(e,restored,repairs[i:i+n],g,Counter(),None):
                    repairs[i:i+n]=~fixed
        i+=n
    check(i==len(mask) and s["events"]==s["passed"]+s["violations"],"coverage")
    result=dict(stats=dict(s))
    if diag is not None:
        result.update(max_errors={k:max(v,default=0) for k,v in diag.errors.items()},
                      undefined=dict(diag.undefined),migration=dict(diag.migration))
    return result,repairs
