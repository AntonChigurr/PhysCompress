"""Bounded experimental MXB1 encoder. Each choice is subject to final readback."""
from time import perf_counter as clock
from collections import Counter
from dataclasses import replace
from .mxb import flat,guarantees,encode_block,wrap,px,check
from .conversion import convert
from .mixed_audit import original,vector,inspect_event

# muon compression, individual escapes, elide redundant mass column, layout
VARIANTS={'base':(0,0,0,0),'muon':(1,0,0,0),'escape':(0,1,0,0),
          'mass':(0,0,1,0),'columns':(0,1,0,1),'shuffle':(0,1,0,2),
          'combined':(1,1,1,2),'plain':(1,1,1,0),'lossless':(0,0,1,2)}

def classify(event,variant):
    muon,partial,_,_=VARIANTS[variant]
    codes=bytearray()
    projected=[]
    for k,r in flat(event):
        row=original(k,r)
        try:
            vector(row)
            if row[3]<0:
                if k!=3:
                    raise ValueError('Undefined mass policy')
                code=1
            else:
                code=2 if k==1 and not muon else 0
            point=None if code else convert(row)
        except (ValueError,ArithmeticError):
            code,point=6,None
        codes.append(code)
        projected.append(point)
    if 6 in codes:
        codes=bytearray(c or 3 for c in codes)
    elif variant=='lossless':
        codes=bytearray([5]*len(codes))
    elif not partial and any(codes):
        codes=bytearray(c or 3 for c in codes)
    return codes,projected

def encode(source,count,tol,tick,native=None,variant='combined',scope='strict',binding=None):
    _,_,strip,layout=VARIANTS[variant]
    g=guarantees(tol)
    acct=Counter()
    timings=Counter()
    blocks=[]
    promotions=[]
    done=0
    for events in source:
        tick(done,count,'Classifying native rows')
        t=clock()
        plan=[classify(e,variant) for e in events]
        timings['classification_s']+=clock()-t
        codes=[c for c,_ in plan]
        for attempt in range(4):
            active=[tuple(p for c,p in zip(cs,points) if not c) for cs,points in plan]
            bounds=replace(g,epsilon=g.epsilon/2) if attempt else g
            t=clock()
            blob=(native.encode(active,bounds,'px_fast') if native else
                  px.encode(active,bounds,style='fast',strategy='discrete',layout=2,size=64,portfolio=False)[0])
            timings['compression_s']+=clock()-t
            dec,masks,_,_=px.decode(blob)
            failed=False
            for e,cs,q,m in zip(events,codes,dec,masks,strict=True):
                if not q:
                    continue
                verdict,reason=inspect_event(e,cs,q,m,g,scope,Counter())
                if verdict!='pass':
                    failed=True
                    promoted=[]
                    if attempt:
                        promoted=[i for i,c in enumerate(cs) if c==0]
                        if attempt==1:
                            promoted=promoted[:1]
                        for i in promoted:
                            cs[i]=4
                    promotions.append((e.entry,attempt,reason,verdict,promoted))
            if not failed:
                break
        else:
            raise ValueError('Refinement exhausted')
        t=clock()
        blocks.append(encode_block(events,codes,px.v4.unwrap(blob),layout,strip,acct))
        timings['escape_frame_s']+=clock()-t
        done+=len(events)
    check(done==count,'Count')
    t=clock()
    blob=wrap(blocks,count,tol,scope,layout,strip,acct,binding)
    timings['serialization_s']+=clock()-t
    return blob,acct,timings,promotions
