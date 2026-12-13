"""Process-local instrumentation around the frozen A and E3.3 drivers."""
from .sample import *
from benchmarks.scale import runner as a
from benchmarks.e33 import trial, audit, codec
from physcompress.atlas import mixed_obs as obs
from unittest.mock import patch
from types import SimpleNamespace
from collections import Counter
import numpy as np
import psutil

PARAM={"athena":14,"szRel":1e-5,"zfp":[5,5e-5,5e-5]}
EXTRA=["z19",*PARAM]
EDGES=[0.]+[10.**i for i in range(-16,11)]
now=time.perf_counter


class Distribution(obs.Diagnostics):
    def __init__(self):
        super().__init__()
        self.transitions=defaultdict(Counter)
        self.nulls=Counter()

    def visit(self,e,f,kind):
        refs=[]
        def capture(*args):
            result=values(*args)
            refs.append(result)
            return result
        values=obs.values
        with patch.object(obs,"values",capture):
            super().visit(e,f,kind)
        if refs:
            (before,p,u),(after,q,v)=refs
            self.nulls.update(v)
            for k,x in p.items():
                self.transitions[k][str(x)+"->"+str(q[k])]+=1

    def summary(self):
        out={}
        def hist(x):
            return np.bincount(np.searchsorted(EDGES,x),minlength=len(EDGES)+1).tolist()
        for k,items in self.series.items():
            x,y=np.array(items).T
            err=np.array(self.errors[k])
            nz=x!=0
            rel=err[nz]/abs(x[nz])
            out[k]=dict(source=hist(abs(x)),decoded=hist(abs(y)),absolute=hist(err),
                        relative=hist(rel),max_relative=float(rel.max(initial=0)),
                        zero_changed=int(np.count_nonzero(err[~nz])))
        return dict(distribution=out,transitions=self.transitions,decoded_undefined=self.nulls)


def job(w,path,folder,ids=None):
    folder.mkdir(exist_ok=True,parents=True)
    guard(64<<20)
    t=now()
    batches=list(a.stream.windows(path,a.Scope(start=w["start"],count=1000),lambda *_:None))
    events=[e for ev,_ in batches for e in ev]
    if ids is not None:
        check(ids==[[e.entry,e.run,e.number,e.lumi] for e in events],"registered identities")
    data=codec.fields(events)
    def fingerprint():
        side,groups=codec.fields(events)
        return digest(side+b"".join(g.tobytes() for g in groups))
    fp=fingerprint()
    independent=list(a.stream.windows(path,a.Scope(start=w["start"],count=1000),lambda *_:None))
    check([e.native for e in events]==[e.native for group,_ in independent for e in group],"repeat ingestion")
    ingest=now()-t
    traces=[]
    def factory():
        traces.append(Distribution())
        return traces[-1]
    # Same immutable ingestion batches. All container decoders read actual files.
    readback=a.svc.readback
    legacy={}
    px=Distribution()
    def record(*args):
        r=readback(*args)
        legacy[r["method"]]={k:r[k] for k in ("decode_s","verify_s","objects","physical","lossless","pairs","errors")}
        if r["method"]=="px_fast":
            for e,v in zip(events,r["records"],strict=True):
                px.visit(e,SimpleNamespace(rows=v["selected_MeV"]),"legacy")
        return r
    timing={}
    def instrument(fn,name):
        def call(*args,**kw):
            r=fn(*args,**kw)
            timing[name]={k:v for k,v in (r[2] if name=="search" else r).items() if k.endswith("_s")}
            return r
        return call
    def audited(*args,**kw):
        return instrument(original,"strict" if "strict" not in timing else "lossless")(*args,**kw)
    original=a.mixed_audit.audit
    with (patch.object(a.stream,"windows",lambda *args,**kw:iter(batches)),
          patch.object(a.svc,"windows",lambda *args,**kw:iter(independent)),
          patch.object(a.svc,"readback",record),patch.object(a,"Diagnostics",factory),
          patch.object(a.search,"fast_encode",instrument(a.search.fast_encode,"search")),
          patch.object(a.mixed_audit,"audit",audited)):
        rec,perf=a.window((w,path,folder,1,END))
    dest=folder/digest(pack(w))
    rec.pop("events")
    methods=rec["methods"]
    for k,(total,verify) in perf["times"].items():
        methods[k].update(seconds=total,encode=total-verify,verify=verify)
    for name,d in zip(("strict","lossless"),traces,strict=True):
        methods[name].update(d.summary())
    methods["px_fast"].update(px.summary(),migration=px.migration,undefined=px.undefined,
        max_errors={k:max(v) for k,v in px.errors.items() if v})
    for k,v in legacy.items():
        methods[k]["readback"]=v
    rec["phases"]=timing
    for k in EXTRA:
        guard()
        traces.clear()
        target=dest/(k+".mw")
        def persist(blob):
            target.write_bytes(blob)
            actual=target.read_bytes()
            check(blob==actual,"serialized readback")
            return codec.decode(actual)
        start=now()
        with patch.object(trial,"decode",persist),patch.object(audit,"Diagnostics",factory):
            if k=="z19":
                r=trial.raw(events,data,w,"shuffle","z19")
            else:
                r=trial.trial(events,data,w,k,PARAM[k],"1")
        r.update(seconds=now()-start,bytes=target.stat().st_size,sha=a.svc.digest(target),
                 fallback=r.get("stats",{}).get("whole",0),encode=r["enc"],verify=r["audit"]+r["dec"])
        check(r["sha"]==r["digest"] and r["bytes"]==r["size"],"accounting")
        if traces:
            r.update(traces[-1].summary())
        methods[k]=r
        perf["peak"]=max(perf["peak"],a.guard(folder,END))
    check(fp==fingerprint(),"input mutation")
    rec.update(ingestion=ingest,input=fp,objects=sum(sum(e.counts) for e in events),
               seconds=now()-t,peak=perf["peak"],verified=True)
    return rec


if __name__=="__main__":
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        row=job(load(a.HERE/"pilot.json")[0],next(Path("tmp/e241").glob("80001*.root")),Path(tmp))
        print([(k,r["bytes"],r["seconds"]) for k,r in row["methods"].items()])
        ref=load(a.HERE/"pilot_records.json")[0]
        for k,r in ref["methods"].items():
            check(r["sha"]==row["methods"][k]["sha"],"pilot "+k)
        print("Six historical digests reproduced")
        atomic(CACHE/"pilot.json",row)

