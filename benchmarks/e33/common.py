from pathlib import Path
from time import perf_counter as now
import json, os, time, shutil, resource
import numpy as np
from physcompress.atlas.windows42 import canonical, sha, check
from .codec import fields, encode, decode

OUT=Path("results/e3_3")
TMP=Path("tmp/e33")
A3=Path("results/e2_4_2_bounded")
PIN="fda7a1d9fb8014da4b639e0205fd47cf88773ac01f273f747d3dd78e26cba249"
from datetime import datetime
DEADLINE=datetime.fromisoformat("2026-12-14T09:20:00+04:00").timestamp()


def guard():
    check(time.time()<DEADLINE and shutil.disk_usage(".").free>12<<30,"resource stop")


def save(p,data):
    p=Path(p)
    tmp=p.with_suffix(".partial")
    tmp.write_bytes(canonical(data))
    tmp.replace(p)


def inputs():
    b=(A3/"manifests/plan.json").read_bytes()
    check(sha(b)==PIN,"original manifest")
    return json.loads(b)


def load(i):
    row=json.loads((OUT/"manifests/input.json").read_bytes())[i]
    b=(TMP/f"{i}.bin").read_bytes()
    check(sha(b)==row["sha256"],"input")
    return row["window"],decode(b)[0]


def prepare():
    from studio.stream import windows
    from studio.models import Scope
    from studio.services import digest
    import uproot, zlib
    m=inputs()
    ref=json.loads(Path("results/e2_4_1/manifests/80001.json").read_bytes())
    pilot=json.loads(Path("results/e2_4_2_a/manifests/pilot.json").read_bytes())[0]
    manifest=[]
    for i,w in enumerate([pilot]+m["windows"]):
        guard()
        path=Path("tmp/e241")/ref["local"] if not i else Path("tmp")/(w["file"]+".root")
        if i in (0,1,11):
            check(digest(path)==w["sha"],"source hash")
            if i:
                row=next(r for r in m["files"] if r["file"]==w["file"])
                pol=next(r["policy"] for r in m["policies"] if r["digest"]==w["policy"])
                with uproot.open(path) as f:
                    check(str(f.file.uuid)==pol["evidence"] and f["CollectionTree"].num_entries==row["entries"],"UUID")
                ad=1
                with path.open("rb") as f:
                    for b in iter(lambda:f.read(2**20),b""):
                        ad=zlib.adler32(b,ad)
                check(f"adler32:{ad:08x}"==row["checksum"],"checksum")
        t=now()
        events=[e for batch,_ in windows(path,Scope(start=w["start"],count=1000),lambda *_:None) for e in batch]
        ids=[[e.entry,e.run,e.lumi,e.number,list(e.counts)] for e in events]
        if i:
            record=json.loads((A3/"verification"/(sha(canonical(w))+".json")).read_bytes())
            check(ids==record["events"],"identity")
        blob,_=encode(fields(events),dict(w,codec="raw",zip="z3",layout="row",version=1))
        (TMP/f"{i}.bin").write_bytes(blob)
        manifest.append(dict(window=w,sha256=sha(blob),ids=ids,
                             words=sha(b"".join(e.native for e in events)),
                             met=sha(b"".join(e.auxiliary for e in events))))
        print(i,now()-t,flush=True)
        if i==0:
            save(OUT/"manifests/input.json",manifest)
    save(OUT/"manifests/input.json",manifest)


if __name__=="__main__":
    prepare()
