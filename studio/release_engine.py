"""Bounded selected-record jobs. Scientific decisions stay in the accepted modules."""
from collections import Counter
from dataclasses import asdict
from functools import lru_cache
from pathlib import Path
from time import perf_counter as clock
import gzip,json,os,shutil,sqlite3,tempfile,struct,hashlib,zlib
import numpy as np
import uproot
import zstandard as zs
from physcompress.atlas import mxb,search,mixed_audit,mixed_obs
from physcompress.atlas.ingest import Event,WIDTH,check
from physcompress.atlas.windows42 import HEAD,LIMIT,canonical,sha,frame
from .models import RES,Scope
from . import services as svc,stream
from .accounting import ITEM,serialize,accounting

MODES=("strict","rows","shuffle")
DEMO_SHA='bec62bee3312542a3866851afd2998e94d3ab1742f632aab4ea8e0789a58923b'
DEMO=RES/"synthetic.json"
REG=json.loads((RES/"policies.json").read_bytes())
SCHEMA=next(iter(REG.values()))["policy"]["schema"]


@lru_cache(1)
def catalog():
    return json.loads(gzip.decompress((RES/"catalog.gz").read_bytes()))


def inspect(path):
    if path.resolve()==DEMO.resolve():
        data=json.loads(path.read_bytes())
        info=svc.provenance(path)
        check(info["sha256"]==DEMO_SHA,"Demo was modified")
        return dict(info,format="Synthetic selected records",entries=len(data),policy=DEMO_SHA,
                    status="Verified synthetic convention",trees={},missing=[])
    if not svc.root(path):
        check(path.stat().st_size<128<<20,"Legacy input exceeds 128 MiB")
        return svc.inspect(path)
    info=svc.inspect(path)
    tree=info["trees"].get("CollectionTree",{})
    missing=[k for k,v in SCHEMA.items() if tree.get("types",{}).get(k)!=v]
    h=info["sha256"]
    with uproot.open(path) as f:
        uid=str(f.file.uuid)
        meta={}
        if "MetaData" in f:
            t=f["MetaData"]
            for k in t.keys():
                if k.endswith(".inputStream") and k!="CutBookkeepersAux./CutBookkeepersAux.inputStream": continue
                if k.split(".")[-1] in ("productionRelease","dataType","amiTag","conditionsTag","geometryVersion","runNumbers","inputStream"):
                    try:
                        meta[k.split(".")[-1]]=t[k].array(entry_stop=1).to_list()
                    except Exception:
                        pass
    inputs=set((meta.get("inputStream") or [[]])[0])
    meta["inputStream"]=sorted(inputs)
    matched=meta.get("productionRelease")==["Athena-24.0.21"] and meta.get("dataType")==["StreamDAOD_PHYSLITE"] and meta.get("amiTag")==["r13286_p4910_p6026"] and inputs=={"StreamAOD"} and meta.get("conditionsTag")==["CONDBR2-BLKPA-RUN2-09"] and info["format"]=="ROOT 6.28/10"
    policy=""
    if missing:
        status="Incomplete required schema or type mismatch"
    elif h in REG:
        item=REG[h]
        p=item["policy"]
        check(sha(canonical(p))==item["digest"] and p["source"]==h and p["schema"]==SCHEMA,"Registry integrity")
        check("evidence" not in p or p["evidence"]==uid,"Registered UUID mismatch")
        policy=item["digest"]
        status="Verified and compatible / registered SHA-256"
    else:
        status="Lossless only / unknown provenance"
        if matched:
            status="Lossless only / producer matches, file identity unconfirmed"
            for key,(record,name,size,adler,uri) in catalog().items():
                if size!=info["source_bytes"] or meta.get("runNumbers")!=[[int(name.split("_")[3])]]:
                    continue
                if checksum(path)==adler:
                    policy=sha(canonical(dict(version=1,file=key,source=h,uuid=uid,producer=meta,
                        basis="A3 stored interpretation",schema=SCHEMA)))
                    status="Compatible / indexed production group, conditional stored semantics"
                    break
    return dict(info,uuid=uid,producer=meta,missing=missing,status=status,policy=policy,
                required=list(SCHEMA),collections=list(svc.GROUPS))


def checksum(path):
    ad=1
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1<<20),b""):
            ad=zlib.adler32(b,ad)
    return f"adler32:{ad:08x}"


def batches(path,scope,tick):
    if path.resolve()==DEMO.resolve():
        rows=json.loads(path.read_bytes())
        for a in range(scope.start,scope.start+scope.count,scope.block):
            events=[]
            for i in range(a,min(a+scope.block,scope.start+scope.count)):
                groups=tuple(np.asarray(x if flag=="1" else [],dtype="<f4").reshape(-1,w)
                             for x,w,flag in zip(rows[i],WIDTH,scope.groups,strict=True))
                events.append(Event(i,1,1,i+1,groups,bytes(4)))
            yield events
    else:
        for ev,_ in stream.windows(path,scope,tick):
            yield ev


def frames(path):
    with path.open("rb") as f:
        first=None
        done=0
        while prefix:=f.read(HEAD.size):
            magic,h,n=HEAD.unpack(prefix)
            check(magic==b"MW42" and 0<h<=65536 and 0<n<=LIMIT,"MW42 sizes or version")
            header=f.read(h)
            body=f.read(n)
            check(len(body)==n and hashlib.sha256(prefix+header+body).digest()==f.read(32),"MW42 checksum or extent")
            m=json.loads(header)
            check(canonical(m)==header,"Noncanonical MW42 header")
            if first is None:
                first=m
            check(type(m["count"])==int and 1<=m["count"]<=1000 and m["start"]==first["start"]+done,"Window order")
            check(dict(m,start=0,count=0)==dict(first,start=0,count=0),"Changed stream binding")
            check(m.get("version",1)==1 and m.get("method") in (*MODES,"lossless","native","columns","px_fast"),"Unsupported MW42 profile")
            check(type(m["start"])==int and 0<=m["start"]<2**32 and len(bytes.fromhex(m["sha"]))==32,"Source binding")
            done+=m["count"]
            check(done<=first.get("total",first["count"]),"Excess windows")
            yield m,body
        check(first and done==first.get("total",first["count"]),"Incomplete stream")


def binding(m):
    key=bytes.fromhex(m["policy"])
    check(len(key)==32,"Policy digest")
    return b"MI42",m["sha"],key,m["start"]


def unpack_raw(payload,m):
    p=zs.get_frame_parameters(payload)
    check(p.has_checksum and p.content_size<=LIMIT and p.window_size<=LIMIT,"Lossless frame limit")
    data=zs.ZstdDecompressor().decompress(payload,allow_extra_data=False)
    offset=0
    for i in range(m["count"]):
        entry,run,lumi,num,*counts,size=ITEM.unpack_from(data,offset)
        offset+=ITEM.size
        check(entry==m["start"]+i and offset+size<=len(data),"Invalid entry or MET length")
        aux=data[offset:offset+size]
        offset+=size
        groups=[]
        for n,w in zip(counts,WIDTH):
            words=np.frombuffer(data,"<f4",count=n*w,offset=offset).reshape(n,w)
            offset+=words.nbytes
            groups.append(words)
        yield Event(entry,run,lumi,num,tuple(groups),aux)
    check(offset==len(data),"Trailing lossless data")


def encode(m,ev,native,tick):
    if m["method"]=="strict":
        return search.fast_encode(iter(ev),m["count"],m["tol"],tick,native,binding=binding(m))[0]
    if m["method"]=="rows":
        buf=bytearray()
        for group in ev:
            for e in group:
                buf.extend(ITEM.pack(e.entry,e.run,e.lumi,e.number,*e.counts,len(e.auxiliary)))
                buf.extend(e.auxiliary)
                buf.extend(e.native)
        return zs.ZstdCompressor(level=3,write_checksum=True).compress(buf)
    return b"".join(svc.U.pack(len(blob))+blob for group in ev
        for blob in [svc.at.encode(group,[None]*len(group),"shuffle",Scope().guarantees(),m["sha"])[0]])


def decoded(m,body):
    kind=m["method"]
    if kind in ("strict","lossless"):
        n,tol,contract,blocks=mxb._decode(body,binding(m))
        check(contract=="strict" and n==m["count"] and tol==m.get("tol","1"),"Strict contract")
        for batch,_ in blocks:
            for f in batch:
                yield f.event,f.rows,list(f.codes),f.points
    elif kind=="rows":
        for e in unpack_raw(body,m):
            yield e,svc.rows(e),[],None
    else:
        offset=0
        if body.startswith(b"PCS1"):
            prefix,_,_=body[4:].partition(b"\n")
            hdr=json.loads(prefix)
            check(hdr["source"]==m["sha"] and hdr["method"]==kind,"PCS1 binding")
            offset=5+len(prefix)
        while offset<len(body):
            n=svc.U.unpack_from(body,offset)[0]
            offset+=4
            check(0<n<=len(body)-offset,"AT1 block size")
            method,token,items,_=svc.unpack(body[offset:offset+n])
            check(method==kind and token==m["sha"],"AT1 method")
            offset+=n
            for e,q,_,_ in items:
                yield e,svc.rows(e) if q is None else [svc.export(x) for x in q],[],q


def flatten(ev):
    return [e for group in ev for e in group]


def examine(m,body,ev,native,tick,diag=None,sink=None):
    stats=Counter()
    physical=m["method"]=="strict"
    if ev and physical:
        stats.update(mixed_audit.audit(body,iter(ev),tick,native,diag.visit if diag else None,binding=binding(m)))
    else:
        refs=flatten(ev) if ev else []
        if ev:
            check(m["method"]!="px_fast","Legacy MW42 PX5 supports structural decode only")
        for i,(e,rows,codes,points) in enumerate(decoded(m,body)):
            check(e.entry==m["start"]+i and i<m["count"],"Decoded entry")
            if ev:
                ref=refs[i]
                check((ref.entry,ref.run,ref.lumi,ref.number,ref.counts,ref.auxiliary,ref.native)==
                      (e.entry,e.run,e.lumi,e.number,e.counts,e.auxiliary,e.native),"Source-word mismatch")
            stats["events"]+=1
            stats["objects"]+=sum(e.counts)
            if sink:
                sink(e,rows,codes,points)
    check(stats["events"]==m["count"],"Window count")
    return stats


def merge(totals,stats):
    for k,v in stats.items():
        if k.startswith("max_"):
            totals[k]=max(totals[k],v)
        else:
            totals[k]+=v
