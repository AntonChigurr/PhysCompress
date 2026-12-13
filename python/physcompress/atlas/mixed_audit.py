"""Independent checks of MXB1 decoded exports against native source rows."""
import math,struct
from time import perf_counter as clock
from itertools import combinations
from collections import Counter
from flint import arb,ctx
from ..verify_massive import verify
from .conversion import convert,external,export
from .ingest import check
from .mxb import flat,MU,decode,guarantees

def original(k,r):
    return (*map(float,r),MU) if k==1 else tuple(map(float,r))

def vector(row):
    pt,h,f,m=row
    if not all(map(math.isfinite,row)) or pt<=0 or abs(f)>math.pi or abs(h)>700:
        raise ValueError('undefined')
    p=pt*math.cosh(h)
    if not math.isfinite(p) or (m<0 and p*p-m*m<=0):
        raise ValueError('guard')
    t=arb(pt)/1000
    z=t*arb(h).sinh()
    mu=(arb(m)/1000)**2
    if m<0:
        mu=-mu
    sq=t*t+z*z+mu
    if not sq>0:
        raise ValueError('energy')
    return sq.sqrt(),t*arb(f).cos(),t*arb(f).sin(),z,mu

def cross(a,b):
    return 2*(a[0]*b[0]-a[1]*b[1]-a[2]*b[2]-a[3]*b[3])

def decide(d,cap):
    if d<=cap:
        return 'pass'
    return 'fail' if d>cap else 'unresolved'

def reserve(edges,codes,debt,eps):
    for (i,j),(ref,diff) in edges.items():
        status=decide(abs(diff),eps*(ref if codes[i] and codes[j] else ref-debt))
        if status!='pass':
            return status
    return 'pass'

def certificate(rows,out,codes,g,scope,stats,diagnostics=None,*,reference=None,accelerator=None):
    t=clock()
    a=list(map(vector,rows)) if reference is None else reference
    b=[p if c else vector(q) for p,c,q in zip(a,codes,out,strict=True)]
    eps=arb(g.epsilon.numerator)/g.epsilon.denominator
    signed=any(p[4]<0 for p in a)
    edges={}
    debt=sum((-p[4] for p in a if p[4]<0),arb(0))
    status='pass'
    for i,j in combinations(range(len(a)),2):
        r=cross(a[i],a[j])
        if codes[i] and codes[j]:
            diff=arb(0)
            stats['EE']+=1
        else:
            diff=cross(b[i],b[j])-r
            if codes[i] or codes[j]:
                stats['SE']+=1
                verdict=decide(abs(diff),eps*abs(r))
                if verdict!='pass':
                    return verdict,'mixed pair'
            else:
                stats['SS']+=1
        edges[i,j]=r,diff
        if diagnostics is not None and signed:
            diagnostics['cross'].append(float(r))
    stats['signed_pair_s']+=clock()-t
    if not signed:
        return 'pass','causal'
    if all(codes):
        return 'pass','signed_exact'
    t=clock()
    kind='signed'
    if scope=='absolute':
        # Explicit experimental global absolute contract, in GeV squared.
        status=decide(sum((abs(d) for _,d in edges.values()),arb(0)),arb(1))
        kind='absolute'
    elif scope=='selected' or len(a)<=8:
        kind='selected' if scope=='selected' else 'signed_enum'
        n=len(a)
        if scope=='strict' and accelerator and accelerator(a,edges,codes,eps):
            stats['fast_pass']+=1
            stats['subset_s']+=clock()-t
            return 'pass',kind
        for mask in ([2**n-1] if scope=='selected' else range(1,2**n)):
            ids=[i for i in range(n) if mask>>i&1]
            if len(ids)<2 or all(codes[i] for i in ids):
                continue
            ref=sum((a[i][4] for i in ids),arb(0))
            diff=arb(0)
            weight=sum((abs(a[i][4]) for i in ids),arb(0))
            for key in combinations(ids,2):
                r,d=edges[key]
                ref+=r
                diff+=d
                weight+=abs(r)
            if diagnostics is not None and weight>0:
                diagnostics['ratio'].append(float(abs(ref)/weight))
            stats['masks']+=1
            status=decide(abs(diff),eps*abs(ref))
            if status!='pass':
                break
    else:
        # Reserve all negative diagonals against any single moving edge.
        kind='signed_reserve'
        status=reserve(edges,codes,debt,eps)
    stats['subset_s']+=clock()-t
    return status,kind

def inspect_event(event,codes,decoded,mask,g,scope,stats,actual=None,diagnostics=None):
    rows=[original(k,r) for k,r in flat(event)]
    active=[r for r,c in zip(rows,codes,strict=True) if not c]
    points=tuple(map(convert,active))
    check(len(points)==len(decoded),'Active count')
    if not verify([points],[decoded],g,[mask]).accepted:
        return 'fail','canonical'
    it=iter(decoded)
    out=[r if c else (*export(next(it))[:3],r[3]) for r,c in zip(rows,codes)]
    if actual is not None:
        for r,c,v in zip(out,codes,actual,strict=True):
            if not c:
                check(tuple(r)==tuple(v),'Export mismatch')
    for precision in (160,320):
        with ctx.workprec(precision):
            t=clock()
            status,metrics=external(active,points,decoded,[v for v,c in zip(out,codes) if not c],g)
            stats['arb_s']+=clock()-t
            for k,v in metrics.items():
                stats['max_'+k]=max(stats['max_'+k],v)
            if status=='pass':
                if any(c==6 for c in codes):
                    check(all(codes),'Partial undefined event')
                    return 'pass','undefined'
                if all(not c for c in codes):
                    stats['SS']+=len(rows)*(len(rows)-1)//2
                    return 'pass','causal'
                status,kind=certificate(rows,out,codes,g,scope,stats,diagnostics)
            else:
                kind='source'
            if status!='unresolved':
                return status,kind
    return status,kind

def audit(blob,source,tick,native=None,visit=None,diagnostics=None,binding=None):
    from .mxb import _decode
    n,tol,scope,blocks=_decode(blob,binding)
    g=guarantees(tol)
    stats=Counter()
    t=clock()
    for frames,payload in blocks:
        stats['decode_s']+=clock()-t
        tick(stats['events'],n,'Independent MXB1 audit')
        events=next(source)
        check(len(events)==len(frames),'Source boundary')
        originals=[]
        for event,f in zip(events,frames,strict=True):
            x=f.event
            check((x.entry,x.run,x.lumi,x.number,x.counts,x.auxiliary)==
                  (event.entry,event.run,event.lumi,event.number,event.counts,event.auxiliary),'Source identity')
            active=[]
            for (k,r),(_,v),c in zip(flat(event),flat(x),f.codes,strict=True):
                if k!=1:
                    check(r[3:].tobytes()==v[3:].tobytes(),'Source mass word')
                if c:
                    check(c!=1 or (k==3 and r[3]<0),'Signed reason')
                    check(c!=2 or k==1,'Muon reason')
                    if c==6:
                        try:
                            vector(original(k,r))
                            if k!=3 and r[3]<0:
                                raise ValueError('Unknown signed convention')
                            if k!=3 or r[3]>=0:
                                convert(original(k,r))
                        except (ValueError,ArithmeticError):
                            pass
                        else:
                            raise ValueError('Spurious undefined classification')
                    check(r.tobytes()==v.tobytes(),'Escape word')
                else:
                    active.append(convert(original(k,r)))
                stats['derived']+=int(k==1)
                stats['signed_objects']+=int(k==3 and r[3]<0)
            originals.append(active)
            status,kind=inspect_event(event,f.codes,f.points,f.mask,g,scope,stats,f.rows,diagnostics)
            check(status=='pass',('Independent rejection',x.entry,status,kind))
            stats[kind]+=1
            stats['events']+=1
            stats['objects']+=len(f.codes)
            stats['canonical']+=len(active)
            stats['escaped']+=len(f.codes)-len(active)
            stats['whole']+=int(bool(f.codes) and all(f.codes))
            stats['mixed']+=int(any(f.codes) and not all(f.codes))
            stats['pairs']+=len(f.codes)*(len(f.codes)-1)//2
            if visit:
                visit(event,f,kind)
        if native:
            native.compare(payload,[(None,f.points,f.mask,{}) for f in frames],originals,g)
        t=clock()
    check(next(source,None) is None and stats['events']==n,'Missing events')
    stats['signed']=sum(stats[k] for k in ('signed_exact','signed_enum','signed_reserve'))
    return stats
