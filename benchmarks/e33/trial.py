from collections import Counter
from .common import *
from .codec import unframe
from .audit import audit,aligned,pairs

TOLS=["0.01","0.1","0.5","1","5"]
GRID={
 "athena":[8,10,12,14,16],
 "sz":[[1,1e-5,1e-5],[5,5e-5,5e-5],[20,2e-4,2e-4],[50,5e-4,5e-4],[100,1e-3,1e-3]],
 "szRel":[1e-5,5e-5,1e-4],
 "zfp":[[1,1e-5,1e-5],[5,5e-5,5e-5],[20,2e-4,2e-4],[50,5e-4,5e-4],[100,1e-3,1e-3]],
 "zfpRate":[12,16,20],
 "zfpPrecision":[12,16,20],
 "qpet":[[20000,1e-5,1e-5],[100000,5e-5,5e-5],[400000,2e-4,2e-4],[1e6,5e-4,5e-4],[2e6,1e-3,1e-3]]}
LOSS=[(l,c) for l in ("row","col","shuffle") for c in ("z1","z3","z5","z9","z19","lz4","zlib","lzma")]


def timer(t):
    return now()-t


def raw(events,data,w,l,c):
    meta=dict(w,version=1,codec="raw",layout=l,zip=c)
    t=now()
    blob,parts=encode(data,meta)
    enc=timer(t)
    t=now()
    result,_=decode(blob)
    dec=timer(t)
    t=now()
    for a,b in zip(events,result,strict=True):
        aligned(a,b,True)
    return dict(size=len(blob),parts=parts,enc=enc,dec=dec,audit=timer(t),digest=sha(blob))


def trial(events,data,w,name,p,tol,diag=True):
    p=p if isinstance(p,list) else [p]*3
    meta=dict(w,version=1,codec=name,param=p,strict=False,tol=tol)
    t=now()
    blob,parts=encode(data,meta)
    enc=timer(t)
    t=now()
    result,mask=decode(blob)
    dec=timer(t)
    t=now()
    if name=="zfpExact":
        for e,f in zip(events,result,strict=True):
            aligned(e,f,True)
        return dict(size=len(blob),parts=parts,enc=enc,dec=dec,audit=timer(t),digest=sha(blob))
    before,repair=audit(events,result,mask,tol,diag)
    first=timer(t)
    active=np.concatenate([x[:,:3] if x.shape[1]==3 else x[x[:,3]>=0,:3] for x in data[1]]).astype(float)
    out=np.concatenate([x[:,:3] if x.shape[1]==3 else x[x[:,3]>=0,:3] for x in fields(result)[1]]).astype(float)
    diff=np.abs(active-out)
    before["absolute"]=diff.max(axis=0).tolist()
    before["range"]=np.ptp(active,axis=0).tolist()
    before["square"]=np.abs(active**2-out**2).max(axis=0).tolist()
    before.update(size=len(blob),parts=parts,enc=enc,dec=dec,audit=first,digest=sha(blob))
    t=now()
    meta["strict"]=True
    final,parts=encode(data,meta,repair)
    patch=timer(t)
    t=now()
    restored,applied=decode(final)
    decode_s=timer(t)
    t=now()
    after,_=audit(events,restored,applied,tol,diag)
    after.update(size=len(final),parts=parts,enc=enc,dec=decode_s,audit=timer(t),
                 screening=first+dec,repair=patch,native=before,digest=sha(final))
    check(not after["stats"].get("violations"),"failed repair")
    return after


def pilot():
    w,e=load(0)
    d=fields(e)
    for k,ps in GRID.items():
        out=[]
        for p in ps:
            guard()
            r=trial(e,d,w,k,p,"1",False)
            print(k,p,r["size"],r["native"]["stats"].get("violations",0),flush=True)
            out.append(r)
            save(OUT/"benchmarks"/("dev-"+k+".json"),out)


if __name__=="__main__":
    pilot()
