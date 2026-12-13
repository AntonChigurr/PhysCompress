"""B42 blinded screen, shared bounded acquisition and immutable input records."""
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime
from collections import defaultdict
import csv,gzip,hashlib,json,os,shutil,subprocess,tempfile,time,zlib
from scripts.atlas_a2 import FRAME, IDENTITY, read_identity, rank, digest, SEED

OUT=Path("results/e2_4_2_b")
M=OUT/"manifests"
LOG=OUT/"logs"
CACHE=Path("tmp/b42")
END=datetime.fromisoformat("2026-12-15T03:06:00+04:00").timestamp()
PROD=Path("results/e2_4_2_a/manifests/policies.json")
EXPOSED={296939,283608,300487}
BUDGET=40_000_000_000


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def load(path):
    return json.loads(path.read_bytes())


def pack(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def atomic(path,obj):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(pack(obj))
        f.flush()
        os.fsync(f.fileno())
    Path(f.name).replace(path)


def blocks(runs,prior):
    runs=sorted(set(runs))
    for i in range(0,len(runs)-4,5):
        if not set(runs[max(0,i-1):i+6])&prior:
            yield i//5,runs[i:i+5]


def screen():
    prior=EXPOSED.union(*(v["mini/runNumber"] for v in load(M/"prior.json").values()))
    refs=load(Path("results/e2_4_2_a2/metadata/sources.json"))
    check(digest(FRAME.read_bytes())==refs["frame"],"frame")
    rows=list(csv.DictReader(gzip.open(FRAME,"rt")))
    result={}
    for year,source,client in [("2015","tmp/scale/80000.json","tmp/a380000"),
                               ("2016","tmp/b/record.json","tmp/a380001")]:
        data=Path(source).read_bytes()
        check(digest(data)==refs["cached"][year]["sha256"],"CERN index")
        files={f["file_id"]:f for g in json.loads(data)["metadata"]["_file_indices"] for f in g["files"]}
        locations=set(Path(client).read_text().splitlines())
        groups=defaultdict(list)
        for r in rows:
            if r["year"]!=year:
                continue
            run=int(r["run"])
            groups[run].append(r)
            r["reason"]="prior" if run in prior else "block exclusion or incomplete"
        order=[]
        for number,runs in blocks(groups.keys(),prior):
            b=dict(year=year,cluster=year+"-"+str(number).zfill(2),runs=runs,candidates=[])
            for run in sorted(runs,key=lambda x:rank("run",year,str(x))):
                for r in sorted(groups[run],key=lambda x:rank("file",year,str(run),x["file"])):
                    f=files[r["file"]]
                    check(f["key"]==r["key"] and f["size"]==int(r["size"]) and f["checksum"]==r["checksum"],"index mismatch")
                    r["cluster"]=b["cluster"]
                    if run not in runs[1:4]:
                        r["reason"]="guard"
                    elif not 55_000_000<=f["size"]<=150_000_000:
                        r["reason"]="size"
                    elif f["uri"] not in locations or r["availability"]!="online":
                        r["reason"]="location"
                    else:
                        r["reason"]="ranked"
                        b["candidates"].append(dict(file=r["file"],run=run,record=int(r["record"]),
                            key=r["key"],size=f["size"],uri=f["uri"],checksum=r["checksum"]))
            order.append(b)
        result[year]=sorted(order,key=lambda b:rank("cluster",year,b["cluster"]))
    atomic(M/"order.json",result)
    (M/"frame.json.gz").write_bytes(gzip.compress(pack(rows),mtime=0))
    print([(y,len(bs),sum(bool(b["candidates"]) for b in bs)) for y,bs in result.items()])


def guard(amount=0):
    check(time.time()<END and shutil.disk_usage(".").free>=12*2**30+amount,"deadline or disk reserve")


def allowance(used,amount):
    check(used+amount<=BUDGET,"source transfer ceiling")


@contextmanager
def acquire(r,phase,baseline=None):
    size=r["size"]
    guard(size)
    usage=sum(p.stat().st_size for p in Path("tmp").rglob("*.root")) if baseline is None else baseline+150_000_000
    check(usage+size<=12*2**30,"cache")
    log=LOG/(phase+"-transfer.json")
    hist=load(log) if log.exists() else []
    used=sum(a["charge"] for p in LOG.glob("*-transfer.json") for a in load(p))
    allowance(used,size)
    start=time.monotonic()
    a=dict(file=r["file"],charge=size,status="started")
    hist.append(a)
    atomic(log,hist)
    with tempfile.TemporaryDirectory(prefix="xrd-",dir=CACHE) as tmp:
        path=Path(tmp)/"source.root"
        try:
            proc=subprocess.run(["xrdcp","--retry","0",r["uri"],str(path)],capture_output=True,
                env=dict(os.environ,XRD_CONNECTIONRETRY="1",XRD_CONNECTIONWINDOW="15",XRD_REQUESTTIMEOUT="40"),
                timeout=min(240,max(1,END-time.time())))
            check(proc.returncode==0,proc.stderr.decode(errors="replace")[-350:])
            check(path.stat().st_size==size,"length")
            h=hashlib.sha256()
            ad=1
            with path.open("rb") as f:
                for chunk in iter(lambda:f.read(2**20),b""):
                    h.update(chunk)
                    ad=zlib.adler32(chunk,ad)
            check(r["checksum"]==f"adler32:{ad:08x}","Adler-32")
            a.update(status="verified",sha=h.hexdigest())
        except Exception as ex:
            a.update(status="failed",error=repr(ex))
            raise
        finally:
            a.update(seconds=time.monotonic()-start,local=path.stat().st_size if path.exists() else 0)
            atomic(log,hist)
        yield path,a["sha"]


def inspect(r,path,report):
    import uproot
    template=next(x["policy"] for x in load(PROD) if x["policy"]["id"].startswith("d661"))
    log=report["reads"]
    with uproot.open(path) as f:
        tree=f["CollectionTree"]
        meta=f["MetaData"]
        sizes=tree.typenames()
        report.update(entries=tree.num_entries,uuid=str(f.file.uuid),writer=f.file.root_version,
                      schema=digest(pack(sizes)),missing=[k for k,v in template["schema"].items() if sizes.get(k)!=v])
        for k in ["FileMetaDataAux./FileMetaDataAux.productionRelease","FileMetaDataAux./FileMetaDataAux.dataType",
                  "FileMetaDataAuxDyn.amiTag","FileMetaDataAuxDyn.conditionsTag","FileMetaDataAuxDyn.geometryVersion",
                  "FileMetaDataAux./FileMetaDataAux.runNumbers","FileMetaDataAux./FileMetaDataAux.lumiBlocks",
                  "CutBookkeepersAux./CutBookkeepersAux.inputStream"]:
            log.append("MetaData/"+k)
            report[k.split(".")[-1]]=meta[k].array().to_list()
        check(not report["missing"],"unsupported schema")
        check(report["entries"]>=5000,"short")
        check(report["productionRelease"]==template["release"] and report["writer"]==template["writer"]
              and report["dataType"]==["StreamDAOD_PHYSLITE"] and report["amiTag"]==["r13286_p4910_p6026"],"policy")
        ids=[read_identity(tree,k,log.append) for k in IDENTITY]
        check(all(len(x)==tree.num_entries for x in ids),"identity count")
        check(set(ids[0])==set(report["runNumbers"][0])=={r["run"]},"run")
        check(len(set(ids[1]))==tree.num_entries,"duplicate")
        check(set(ids[2])==set(report["lumiBlocks"][0]),"lumi")
        report["identity"]=digest(b"".join(x.tobytes() for x in ids))
        starts=sorted(range(0,tree.num_entries-999,1000),key=lambda i:rank("start",report["sha"],i))[:5]
        report["starts"]=starts
        return [[int(i),int(ids[0][i]),int(ids[1][i]),int(ids[2][i])] for start in starts for i in range(start,start+1000)]


def run():
    order=load(M/"order.json")
    path=M/"inspections.json"
    ledger=load(path) if path.exists() else {}
    for y,groups in order.items():
        n=0
        for b in groups:
            if n==20:
                break
            for r in b["candidates"][:3]:
                file=r["file"]
                if file not in ledger:
                    report=dict(reads=[],cluster=b["cluster"])
                    try:
                        with acquire(r,"blind") as (p,h):
                            report["sha"]=h
                            rows=inspect(r,p,report)
                            buf=gzip.compress(pack(rows),mtime=0)
                            (M/(file+".json.gz")).write_bytes(buf)
                            report.update(ids=digest(buf),status="eligible")
                            ledger[file]=report
                            atomic(path,ledger)
                    except Exception as ex:
                        report.update(status="rejected",error=repr(ex))
                        ledger[file]=report
                        atomic(path,ledger)
                        if "ceiling" in str(ex) or "reserve" in str(ex):
                            raise
                    print(b["cluster"],file,report.get("error","eligible"),flush=True)
                if ledger[file]["status"]=="eligible":
                    n+=1
                    break
        print(y,n,flush=True)


if __name__=="__main__":
    import sys
    screen() if "--frame" in sys.argv else run()
