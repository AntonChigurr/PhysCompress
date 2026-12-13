"""AT1 selected-payload frames. Ordinals are implicit in consecutive rows."""
from collections import Counter
from dataclasses import replace
import struct
import sys
import time
import zlib
import numpy as np
from .. import experimental as px, massive_hybrid as old, codec_v4 as v4
from ..codec import Reader,seal,zstd_wrap
from ..verify_massive import verify
from .ingest import Event,WIDTH,check

HEAD=struct.Struct("<3sB32sI")
ITEM=struct.Struct("<IIIQ4IIB")
BLOCK=struct.Struct("<III")
METHODS=("native","columns","shuffle","canonical","v4_scalar","v4_geo","px_scalar","px_fast")
clock=time.perf_counter


def batches(events):
    start=total=0
    for i,e in enumerate(events):
        n=sum(e.counts)
        if i>start and (i-start>=64 or total+n>4096):
            yield slice(start,i)
            total=0
            start=i
        total+=n
    if len(events)>start:
        yield slice(start,len(events))


def native(events,method):
    if method=="native":
        return b''.join(e.native for e in events)
    data=bytearray()
    for j,w in enumerate(WIDTH):
        a=np.concatenate([e.groups[j] for e in events]).T.copy()
        data.extend(a.tobytes() if method=="columns" else a.view('u1').reshape(-1,4).T.tobytes())
    return bytes(data)


def restore(source,method,events):
    r=Reader(source)
    groups=[[] for e in events]
    if method=="native":
        for i,e in enumerate(events):
            for n,w in zip(e.counts,WIDTH):
                groups[i].append(np.frombuffer(r.take(4*n*w),'<f4').reshape(n,w))
    else:
        for j,w in enumerate(WIDTH):
            n=sum(e.counts[j] for e in events)
            raw=r.take(4*n*w)
            if method=="shuffle":
                raw=np.frombuffer(raw,'u1').reshape(4,n*w).T.copy().tobytes()
            a=np.frombuffer(raw,'<f4').reshape(w,n).T
            start=0
            for e,row in zip(events,groups):
                row.append(a[start:start+e.counts[j]])
                start+=e.counts[j]
    check(r.pos==len(source),"native size")
    return [replace(e,groups=tuple(g)) for e,g in zip(events,groups)]


def monitored(fn):
    # Local CPython instrumentation only for the unchanged Fraction verifier.
    monitor=sys.monitoring
    slot=4
    monitor.use_tool_id(slot,"AT1 time")
    start=elapsed=0.
    def enter(*args):
        nonlocal start
        start=clock()
    def leave(*args):
        nonlocal elapsed
        elapsed+=clock()-start
    try:
        monitor.register_callback(slot,monitor.events.PY_START,enter)
        monitor.register_callback(slot,monitor.events.PY_RETURN,leave)
        monitor.set_local_events(slot,verify.__code__,monitor.events.PY_START|monitor.events.PY_RETURN)
        value=fn()
        return value,elapsed
    finally:
        monitor.set_local_events(slot,verify.__code__,0)
        monitor.register_callback(slot,monitor.events.PY_START,None)
        monitor.register_callback(slot,monitor.events.PY_RETURN,None)
        monitor.free_tool_id(slot)


def encode(events,points,method,g,source,px_writer=None):
    start=clock()
    mode=METHODS.index(method)
    buffer=bytearray(HEAD.pack(b'AT1',mode,bytes.fromhex(source),len(events)))
    costs=Counter(format=HEAD.size+4)
    internal=0.
    check(len(events)==len(points),"alignment")
    for sl in batches(events):
        block=events[sl]
        side=bytearray()
        active=[]
        for e,p in zip(block,points[sl]):
            skip=mode>=3 and p is None
            side.extend(ITEM.pack(e.entry,e.run,e.lumi,e.number,*e.counts,len(e.auxiliary),skip))
            side.extend(e.auxiliary)
            costs.update(identity=36,auxiliary=len(e.auxiliary),format=5)
            if skip:
                side.extend(e.native)
                costs['fallback']+=len(e.native)
            elif mode>=3:
                check(len(p)==sum(e.counts),"count")
                active.append(p)
        if mode<3:
            payload=native(block,method)
            costs['native_coords']+=len(payload)
        elif mode==3:
            payload=b''.join(struct.pack('<4d',*p) for e in active for p in e)
            costs.update(mass=8*sum(map(len,active)),coordinates=24*sum(map(len,active)))
        elif not active:
            payload=b''
        else:
            if mode<6:
                policy="hybrid" if mode==5 else "scalar-hybrid"
                (payload,_),seconds=monitored(lambda:old.encode(active,g,policy,False,32))
            elif px_writer is not None:
                payload=v4.unwrap(px_writer(active,g,method))
                seconds=0.
            else:
                style="fast" if mode==7 else "scalar"
                (frame,_),seconds=monitored(lambda:px.encode(active,g,style=style,strategy="discrete",
                                   pred=0,shared=False,layout=2,size=64,portfolio=False))
                payload=v4.unwrap(frame)
            internal+=seconds
        buffer.extend(BLOCK.pack(len(block),len(side),len(payload))+side+payload)
        costs["blocks"]+=BLOCK.size
    inner=seal(bytes(buffer))
    before=clock()
    blob=zstd_wrap(inner)
    stop=clock()
    return blob,costs,dict(encode_s=stop-start,internal_s=internal,wrap_s=stop-before)


def decode(blob):
    data=v4.unwrap(blob)
    check(len(data)>=HEAD.size+4 and zlib.crc32(data[:-4])==int.from_bytes(data[-4:],'little'),"CRC")
    r=Reader(data[:-4])
    magic,mode,source,count=r.fields(HEAD)
    check(magic==b'AT1' and mode<len(METHODS) and count<=100000,"header")
    method=METHODS[mode]
    output=[]
    while len(output)<count:
        n,s,k=r.fields(BLOCK)
        check(1<=n<=min(64,count-len(output)),"block")
        meta=Reader(r.take(s))
        payload=r.take(k)
        block=[]
        flags=[]
        for _ in range(n):
            entry,run,lumi,number,*values=meta.fields(ITEM)
            counts=values[:4]
            length,skip=values[4:]
            check(sum(counts)<=1000000 and skip in (0,1) and (not skip or mode>=3),"event metadata")
            aux=bytes(meta.take(length))
            groups=tuple(np.frombuffer(meta.take(4*j*w),'<f4').reshape(j,w) if skip else range(j)
                         for j,w in zip(counts,WIDTH))
            block.append(Event(entry,run,lumi,number,groups,aux))
            flags.append(skip)
        check(meta.pos==s,"side length")
        if mode<3:
            block=restore(payload,method,block)
        active=[sum(e.counts) for e,skip in zip(block,flags) if not skip and mode>=3]
        if mode==3:
            raw=Reader(payload)
            decoded=[tuple(struct.iter_unpack('<4d',raw.take(32*j))) for j in active]
            check(raw.pos==len(payload),"canonical length")
            records=[dict(kind="canonical",sections=dict(coordinates=24*j,mass_payload=8*j)) for j in active]
            masks=[None]*len(active)
        elif mode>=4 and active:
            decoded,masks,records,version=px.decode(bytes(payload))
            check(version==(4 if mode<6 else 5),"codec version")
            check(sum(sum(rec['sections'].values()) for rec in records)+(77 if mode<6 else 10)==k,"codec sum")
        else:
            check(mode<3 or not k,"unexpected payload")
            decoded=masks=records=[]
        check(list(map(len,decoded))==active and len(records)==len(masks)==len(active),"boundaries")
        it=iter(zip(decoded,masks,records))
        for e,skip in zip(block,flags):
            if mode<3 or skip:
                output.append((e,None,None,dict(kind="native" if mode<3 else "fallback",sections={})))
            else:
                p,mask,rec=next(it)
                output.append((e,p,mask,rec))
    check(r.pos==len(data)-4,"trailing bytes")
    return method,source.hex(),output,len(data)


def reconcile(blob,expected,source,method,points,costs,g):
    start=clock()
    label,digest,output,length=decode(blob)
    elapsed=clock()-start
    check(label==method and digest==source,"identity")
    packed=METHODS.index(method)>=4
    if packed:
        for sl in batches(expected):
            if any(p is not None for p in points[sl]):
                costs["format"]+=77 if method.startswith('v4') else 10
    begin=clock()
    result=Counter()
    errors=Counter()
    for e,p,(restored,q,mask,rec) in zip(expected,points,output,strict=True):
        check((e.entry,e.run,e.lumi,e.number,e.counts,e.auxiliary)==
              (restored.entry,restored.run,restored.lumi,restored.number,restored.counts,restored.auxiliary),"metadata")
        check((q is None)==(p is None or METHODS.index(method)<3),"routing")
        if q is None:
            check(e.native==restored.native,"lossless")
            result["source_events"]+=1
            continue
        if packed:
            for key,size in rec["sections"].items():
                bucket=("mass" if key=="mass_payload" else "blocks" if key=="block_header" else
                        "coordinates" if key in ("fallback","angles","energy","xbytes","ybytes","escape","esc_bytes")
                        else "codec_metadata")
                costs[bucket]+=size
        verdict=verify([p],[q],g,[mask])
        check(verdict.accepted and all(struct.pack('<d',a[3])==struct.pack('<d',b[3])
              for a,b in zip(p,q,strict=True)),"canonical verification")
        result.update(pairs=verdict.pairs,objects=verdict.particles,eligible=1)
        for key in ('max_relative','max_absolute','max_q_factor','max_x','max_y'):
            errors[key]=max(errors[key],float(getattr(verdict,key)))
    check(sum(costs.values())==length,("accounting",costs,length))
    return output,dict(decode_s=elapsed,verify_s=clock()-begin,inner=length,wrapped=len(blob),
                       delta=len(blob)-length,**costs,**result,**errors)
