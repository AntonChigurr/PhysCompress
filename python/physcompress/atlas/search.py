"""Strict search only. The published object always goes through mixed_audit.audit."""
from collections import Counter
from dataclasses import replace
from itertools import combinations
from time import perf_counter as clock
from flint import arb,ctx
from .mxb import flat,guarantees,encode_block,wrap,px,check,Reader,seal
from .mixed_encode import classify
from .mixed_audit import original,vector,certificate,decide
from .conversion import export,source,cross
from ..verify_massive import verify

def endpoint(x,up):
    m,e=(x.upper() if up else x.lower()).man_exp()
    shift=int(e)+128
    if abs(shift)>8192:
        raise OverflowError
    v=int(m) << shift if shift>=0 else (-((-int(m)) >> -shift) if up else int(m) >> -shift)
    return v.to_bytes(32,'little',signed=True)

def boxes(a,edges,codes):
    buf=bytearray((1,len(a),sum(1<<i for i,c in enumerate(codes) if c)))
    for j,p in enumerate(a):
        for i in range(j+1):
            pair=(p[4],arb(0)) if i==j else edges[i,j]
            for x in pair:
                buf.extend(endpoint(x,False))
                buf.extend(endpoint(x,True))
    return bytes(buf)

def subsets(a,edges,codes,eps):
    # Add the largest ordinal to a smaller entry. Never subtract an old interval.
    sums=[(arb(0),arb(0))]
    fixed=sum(1<<i for i,c in enumerate(codes) if c)
    for j,p in enumerate(a):
        for sub in range(1<<j):
            r,d=sums[sub]
            r=r+p[4]
            for i in range(j):
                if sub>>i&1:
                    x,y=edges[i,j]
                    r=r+x
                    d=d+y
            sums.append((r,d))
            if sub and (sub|(1<<j))&~fixed and not abs(d)<=eps*abs(r):
                return False
    return True

class Reference:
    def __init__(self,e,plan):
        self.rows=tuple(original(k,r) for k,r in flat(e))
        self.initial=plan[1]
        self.cache={}

    def prepare(self,precision):
        if precision not in self.cache:
            chart=[source(r) if p is not None else None for r,p in zip(self.rows,self.initial)]
            pairs={(i,j):cross(x,y) for (i,x),(j,y) in combinations(enumerate(chart),2)
                   if x is not None and y is not None}
            self.cache[precision]=chart,pairs,tuple(map(vector,self.rows))
        return self.cache[precision]

    def inspect(self,codes,q,g,accelerator,stats):
        ids=[i for i,c in enumerate(codes) if not c]
        out=list(self.rows)
        for i,p in zip(ids,q,strict=True):
            out[i]=(*export(p)[:3],self.rows[i][3])
        for bits in (160,320):
            if bits==320:
                stats['refinements']+=1
            with ctx.workprec(bits):
                chart,pairs,vec=self.prepare(bits)
                eps=arb(g.epsilon.numerator)/g.epsilon.denominator
                actual={i:source(out[i]) for i in ids}
                status=set()
                for i,b in actual.items():
                    a=chart[i]
                    status.update((decide(100*a[0],101*b[0]),decide(100*b[0],101*a[0]),
                        decide(1000*abs(a[1]-b[1]),arb(1)),decide(1000*abs(a[2]-b[2]),arb(1))))
                for key in combinations(ids,2):
                    i,j=key
                    status.add(decide(abs(cross(actual[i],actual[j])-pairs[key]),eps*pairs[key]))
                if 'fail' in status:
                    return 'fail','source'
                if 'unresolved' in status:
                    result='unresolved','source'
                    continue
                if not any(codes):
                    return 'pass','causal'
                result=certificate(self.rows,out,codes,g,'strict',stats,reference=vec,accelerator=accelerator)
                if result[0]!='unresolved':
                    return result
        return result

def split(blob):
    events,masks,records,_=px.decode(blob)
    buf=px.v4.unwrap(blob)
    check(buf[:4]==b'PX5\x0a','Unexpected layout')
    rd=Reader(buf[6:-4])
    cols=[Reader(px.transpose(bytes(rd.take(px.number(rd))),2,True)) for _ in range(6)]
    keys=('metadata','mass_payload','esc_bytes','energy','xbytes','ybytes')
    parts=[tuple(bytes(r.take(rec['sections'][k])) for r,k in zip(cols,keys)) for rec in records]
    check(all(r.pos==len(r.data) for r in [rd,*cols]),'Column extent')
    return events,masks,parts

def join(parts):
    cols=[px.transpose(b''.join(x),2) for x in zip(*parts,strict=True)]
    return seal(px.HEAD.pack(b'PX5',10,len(parts))+b''.join(px.var(len(c))+c for c in cols))

def fast_encode(source_windows,count,tol,tick,native,level='combined',binding=None):
    check(native is not None,'Persistent backend required')
    g=guarantees(tol)
    acct,stats=Counter(),Counter()
    blocks=[]
    promotions=[]
    done=0
    def accelerated(a,edges,codes,eps):
        stats['enum_calls']+=1
        if level=='signed':
            try:
                native.invoke('signed',boxes(a,edges,codes),g)
                return native.results[-1]['pass']
            except OverflowError:
                return False
        return subsets(a,edges,codes,eps)

    for events in source_windows:
        tick(done,count,'Preparing immutable source window')
        t=clock()
        plans=[classify(e,'combined') for e in events]
        refs=[Reference(e,p) for e,p in zip(events,plans)]
        stats['classification_s']+=clock()-t
        parts=[None]*len(events)
        dirty=list(range(len(events)))
        for attempt in range(4):
            bounds=replace(g,epsilon=g.epsilon/2) if attempt else g
            active=[tuple(p for c,p in zip(*plans[i]) if not c) for i in dirty]
            t=clock()
            # Native writer fully decodes and checks each emitted PX5 batch.
            blob=native.invoke('compress',dict(unit='GeV',events=active),bounds)
            check(native.results[-1].get('verified'),'Missing exact check')
            q,masks,records=split(blob)
            stats['compression_s']+=clock()-t
            stats['rebuilt']+=len(dirty)
            if level in ('cache','incremental'):
                check(verify(active,q,bounds,masks).accepted,'Candidate Fraction check')
            failed=[]
            for i,dec,part in zip(dirty,q,records,strict=True):
                parts[i]=part
                if not dec:
                    continue
                cs=plans[i][0]
                acc=None if level in ('cache','incremental','exact') else accelerated
                status,reason=refs[i].inspect(cs,dec,g,acc,stats)
                if status!='pass':
                    failed.append(i)
                    promote=[]
                    if attempt:
                        promote=[k for k,c in enumerate(cs) if not c]
                        if attempt==1:
                            promote=promote[:1]
                        for k in promote:
                            cs[k]=4
                    promotions.append((events[i].entry,attempt,reason,status,promote))
            if not failed:
                break
            # First retry changes epsilon for the entire block.
            dirty=list(range(len(events))) if not attempt or level=='cache' else failed
        else:
            raise ValueError('Refinement exhausted')
        t=clock()
        blocks.append(encode_block(events,[p[0] for p in plans],join(parts),2,True,acct))
        stats['escape_frame_s']+=clock()-t
        done+=len(events)
    check(done==count,'Event count')
    t=clock()
    blob=wrap(blocks,count,tol,'strict',2,True,acct,binding)
    stats['serialization_s']+=clock()-t
    return blob,acct,stats,promotions
