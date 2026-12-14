from pathlib import Path
from contextlib import ExitStack,closing,contextmanager
from collections import Counter
import tempfile,time,json,sqlite3,os,shutil,uuid,zlib,urllib.request
from .release_engine import *
from . import release_engine as eng


def reserve(where,r,need=0):
    check(shutil.disk_usage(where).free>=r.get("reserve",2)*2**30+need,"Free-space reserve reached")


def policy(info,kind):
    check(not info["missing"],"Missing or incompatible fields: "+", ".join(info["missing"]))
    if kind=="strict":
        check(info["policy"],"No reviewed producer binding. Use lossless records.")


def meta(info,r,kind,a,n,total):
    return dict(version=1,sha=info["sha256"],policy=info["policy"],start=a,count=n,total=total,
                groups=r["scope"]["groups"],method=kind,tol=r["scope"]["tol"] if kind=="strict" else None)


def expected(m,info):
    check(m["sha"]==info["sha256"],"Matching original source required")
    policy(info,m["method"])
    if m["method"] in ("strict","lossless"):
        check(m["policy"]==info["policy"],"Wrong producer policy")
    return Scope(start=m["start"],count=m["count"],groups=m.get("groups","1111"),tol=m.get("tol") or "1")


def observed(totals,method):
    get=totals.__getitem__
    return dict(method=method,events=get("events"),objects=get("objects"),
        physical=get("signed")+get("causal"),lossless=get("whole") if method=="strict" else get("events"),
        pairs=get("pairs"),coverage=dict(totals),errors={k:v for k,v in totals.items() if k.startswith("max")})


def unique(db,events):
    try:
        db.executemany("insert into ids values(?,?)",((e.run,str(e.number)) for e in events))
    except sqlite3.IntegrityError as exc:
        raise ValueError("Duplicate run and event") from exc


@contextmanager
def identities(folder):
    with tempfile.TemporaryDirectory(dir=folder) as tmp,closing(sqlite3.connect(Path(tmp)/"ids")) as db:
        db.execute("create table ids(run integer,event text,primary key(run,event))")
        yield db


def compress(r,info,kind,dest,tick):
    start=clock()
    path=Path(r["source"])
    policy(info,kind)
    sc=r["scope"]
    size=r["window"]
    first=sc["start"]
    n=info["entries"]-first if r.get("all") else r.get("length",sc["count"])
    check(1<=size<=1000 and 0<n<=info["entries"]-first,"Range outside source")
    check(not dest.exists(),"Output exists. Choose another destination.")
    dest.parent.mkdir(exist_ok=True,parents=True)
    reserve(dest.parent,r)
    config=sha(canonical([str(dest.absolute()),info["sha256"],first,n,size,sc,kind]))
    work=Path(r["temp"])/("pc-"+config)
    work.mkdir(exist_ok=True)
    check(not work.is_symlink(),"Unexpected staging link")
    totals=Counter()
    raw=words=enc=verify=resumed=0
    with ExitStack() as stack:
        db=stack.enter_context(identities(r["temp"]))
        native=None
        if kind=="strict":
            native=stream.Persistent(r,tick)
            stack.callback(native.close)
        staging=stack.enter_context(tempfile.TemporaryDirectory(dir=dest.parent))
        tmp=Path(staging)/"stream"
        parts=[]
        with tmp.open("xb") as out:
            for i in range(0,n,size):
                tick(i,n,"Reading selected records")
                reserve(work,r,2*LIMIT)
                reserve(dest.parent,r,2*LIMIT)
                m=meta(info,r,kind,first+i,min(size,n-i),n)
                scope=expected(m,info)
                def step(*args):
                    tick(i,n,args[-1])
                ev=list(batches(path,scope,step))
                events=flatten(ev)
                unique(db,events)
                w,b=serialize(events,{k:v for k,v in m.items() if k not in ("method","tol")})
                words+=w
                raw+=len(b)
                p=work/(str(i)+".mw")
                parts.append(p)
                if p.exists():
                    resumed+=1
                else:
                    t=clock()
                    block=frame(m,encode(m,ev,native,step))
                    from physcompress.atlas.windows42 import publish
                    publish(p,block)
                    enc+=clock()-t
                t=clock()
                data=p.read_bytes() if p.stat().st_size<=LIMIT+65580 else b""
                check(len(data)>=HEAD.size+32,"Invalid checkpoint")
                header=canonical(m)
                payload=data[HEAD.size+len(header):-32]
                check(frame(m,payload)==data,"Checkpoint mismatch")
                stats=examine(m,payload,ev,native,step)
                merge(totals,stats)
                out.write(data)
                verify+=clock()-t
                tick(i+m["count"],n,"Verified window")
            out.flush()
            os.fsync(out.fileno())
        check(svc.digest(path)==info["sha256"],"Source changed")
        check(sum(x["count"] for x,_ in frames(tmp))==n,"Final frame count")
        with tmp.open("rb") as f:
            for p in parts:
                check(f.read(p.stat().st_size)==p.read_bytes(),"Assembled stream mismatch")
        digest=svc.digest(tmp)
        tick(n,n,"Publishing")
        os.link(tmp,dest)
        for p in parts:
            p.unlink(missing_ok=True)
        try:
            work.rmdir()
        except OSError:
            pass
    cost=accounting(info["source_bytes"],words,raw,dest.stat().st_size)
    elapsed=clock()-start
    return dict(**observed(totals,kind),**cost,accounting=cost,original=raw,bytes=cost["complete_bytes"],
        artifact=str(dest),artifact_sha256=digest,source_hash=info["sha256"],backend="MW42 / native strict" if native else "MW42 / exact",
        encode_s=enc,verify_s=verify,elapsed_s=elapsed,events_s=n/elapsed,peak_MiB=svc.peak()/2**20,
        scope=dict(sc,count=n,block=64),resumed=resumed,format="MW42 v1",status="Source audit passed" if native else "Exact words verified")


def process(r,tick):
    mode=r["mode"]
    path=Path(r["source"])
    dest=Path(r["artifact"])
    if mode=="fetch":
        return download(r,tick)
    if mode=="inspect":
        with path.open("rb") as f:
            if f.read(4)==b"MW42":
                first=next(frames(path))[0]
                return dict(source=str(path),format="MW42",entries=sum(m["count"] for m,_ in frames(path)),
                    header=first,status="Frame integrity only",source_bytes=path.stat().st_size)
        try:
            return inspect(path)
        except (OSError,ValueError,KeyError,struct.error) as exc:
            raise ValueError("Invalid or unsupported input: "+str(exc)) from exc
    if mode in ("decode","external","analysis","canonical","export"):
        with dest.open("rb") as f:
            mw=f.read(4)==b"MW42"
        if mw:
            return read_job(r,tick)
        check(mode!="export","Use legacy JSON export after Decode")
        if mode!="decode" and svc.root(path):
            policy(inspect(path),"strict")
        check(dest.stat().st_size<=128<<20,"Legacy container limit 128 MiB")
        return svc.PythonBackend().run(dict(r,backend=0),tick)
    info=inspect(path)
    if not svc.root(path) and path.resolve()!=DEMO.resolve():
        check(info["format"].startswith("Canonical"),"Choose ROOT, demo or canonical JSON")
        check(not r.get("all") and r["length"]<=1000,"Canonical JSON supports explicit ranges up to 1000")
        check(r["method"] in svc.PACK,"Choose PX5 or PHYC for canonical JSON")
        scope=r["scope"]
        start=scope["start"]
        events=svc.massive.read(path)[start:start+scope["count"]]
        native=sum(32*len(e) for e in events)
        payload=b"".join(struct.pack("<I",len(e))+b"".join(struct.pack("<4d",*v) for v in e) for e in events)
        raw=frame(dict(method="canonical-raw-v1",sha=info["sha256"],start=start,count=len(events),unit="GeV"),payload)
        reserve(Path(r["temp"]),r)
        if mode=="compress":
            dest.parent.mkdir(parents=True,exist_ok=True)
            reserve(dest.parent,r)
        t=clock()
        res=svc.PythonBackend().run(dict(r,backend=0),tick)
        for x in [res,*res["table"]]:
            cost=accounting(info["source_bytes"],native,len(raw),x["bytes"])
            x.update(cost)
            x.update(accounting=cost,elapsed_s=clock()-t,coverage=dict(canonical=x["physical"],pairs=x["pairs"]))
        return res
    if mode=="benchmark":
        result=[]
        with tempfile.TemporaryDirectory(dir=r["temp"]) as tmp:
            for k in ("rows","shuffle","strict"):
                if k=="strict" and not info["policy"]:
                    continue
                x=compress(r,info,k,Path(tmp)/k,tick)
                x["saving_pct"]=100*(1-x["bytes"]/result[0]["bytes"]) if result else 0
                result.append(x)
        return dict(table=result,backend="MW42",status="Verified benchmarks")
    check(mode=="compress" and r["method"] in MODES,"Choose MW42 strict or lossless for ROOT")
    return compress(r,info,r["method"],dest,tick)


def download(r,tick):
    key=r["catalog"]
    record,name,size,adler,uri=catalog()[key]
    folder=Path(r["cache"])
    target=folder/(key+".root")
    check(not target.exists(),"Already cached. Open local file.")
    check(sum(p.stat().st_size for p in folder.glob("*.root"))+size<=r["cache_limit"]*2**30,"Cache limit")
    reserve(folder,r,size)
    with tempfile.TemporaryDirectory(dir=folder) as d:
        p=Path(d)/"part"
        url=f"https://opendata.cern.ch/record/{record}/files/{name}"
        with urllib.request.urlopen(url,timeout=45) as src,p.open("xb") as out:
            while chunk:=src.read(1<<20):
                out.write(chunk)
                check(out.tell()<=size,"Oversized transfer")
                tick(out.tell(),size,"Downloading CERN data")
        check(p.stat().st_size==size and checksum(p)==adler,"CERN transfer mismatch")
        tick(size,size,"Publishing verified transfer")
        os.link(p,target)
    return dict(source=str(target),artifact=str(target),status="Verified download")

def event_row(e,rows,codes,points):
    return dict(entry=e.entry,run=e.run,lumi=e.lumi,event=e.number,counts=list(e.counts),
        selected_MeV=rows,escape_codes=codes,met_hex=e.auxiliary.hex(),canonical=points,
        exact_words_hex=e.native.hex() if not codes and points is None else None)


def export_records(path,r,tick):
    import awkward as ak
    out=Path(r["destination"])
    check(not out.exists() and out.suffix.lower() in (".json",".root"),"Choose a new .root or .json file")
    reserve(out.parent,r)
    root=out.suffix.lower()==".root"
    original_hash=svc.digest(path)
    head=next(frames(path))[0]
    header=dict(format="PhysCompress selected records v1",source=head,collections=svc.GROUPS,
                units="pt and m MeV, eta dimensionless, phi rad",muon_MeV=105.6583715)
    def records():
        for m,b in frames(path):
            rows=[]
            for i,x in enumerate(decoded(m,b)):
                check(x[0].entry==m["start"]+i,"Entry mismatch")
                rows.append(event_row(*x))
            check(len(rows)==m["count"],"Export length")
            yield rows
    def columns(rows):
        cols={k:np.array([x[k] for x in rows],dtype="<u8") for k in ("entry","run","event","lumi")}
        for j,k in enumerate(svc.GROUPS):
            cols["n"+k]=np.array([x["counts"][j] for x in rows],dtype="<u4")
        for j,k in enumerate(("pt","eta","phi","mass")):
            values=[float(obj[j]) if len(obj)>j else 105.6583715 for x in rows for obj in x["selected_MeV"]]
            cols[k]=ak.unflatten(np.asarray(values,dtype="<f8"),[sum(x["counts"]) for x in rows])
        cols["record_json"]=[canonical(x).decode() for x in rows]
        return cols
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        tmp=Path(folder)/"export"
        n=0
        total=head.get("total",head["count"])
        with (uproot.recreate(tmp) if root else tmp.open("xb")) as f:
            if root:
                f["scope"]=canonical(header).decode()
                tree=f.mktree("Selected",{**{k:"uint64" for k in ("entry","run","event","lumi")},
                    **{"n"+k:"uint32" for k in svc.GROUPS},**{k:"var * float64" for k in ("pt","eta","phi","mass")},"record_json":"string"})
            else:
                f.write(canonical(header)[:-1]+b',"records":[\n')
            for rows in records():
                reserve(out.parent,r)
                tick(n,total,"Exporting records")
                if root:
                    tree.extend(columns(rows))
                else:
                    for j,row in enumerate(rows):
                        f.write(canonical(row)+(b",\n" if n+j+1<total else b"\n"))
                n+=len(rows)
            if not root:
                f.write(b"]}")
        n=0
        with (uproot.open(tmp) if root else tmp.open("rb")) as f:
            if root:
                check(str(f["scope"])==canonical(header).decode() and f["Selected"].num_entries==total,"ROOT header")
            else:
                check(f.readline()==canonical(header)[:-1]+b',"records":[\n',"JSON header")
            for rows in records():
                tick(n,total,"Checking exported records")
                if root:
                    for k,v in columns(rows).items():
                        a=f["Selected"][k].array(entry_start=n,entry_stop=n+len(rows))
                        check(ak.to_list(a)==ak.to_list(v),"ROOT readback "+k)
                else:
                    for j,row in enumerate(rows):
                        check(f.readline()==canonical(row)+(b",\n" if n+j+1<total else b"\n"),"JSON readback")
                n+=len(rows)
            if not root:
                check(f.read(3)==b"]}","JSON trailer")
        check(n==total and svc.digest(path)==original_hash,"Incomplete export or container changed")
        tick(n,total,"Export verified")
        os.link(tmp,out)
    return dict(artifact=str(out),events=n,status="Selected-record export verified")


def read_job(r,tick):
    path=Path(r["artifact"])
    if r["mode"]=="export":
        return export_records(path,r,tick)
    original=Path(r["source"])
    standalone=r["mode"]=="decode"
    info=None if standalone else inspect(original)
    diag=mixed_obs.Diagnostics() if r["mode"]=="analysis" else None
    records=[]
    def sink(*args):
        if len(records)<100:
            records.append(event_row(*args))
    counts=Counter()
    begin=clock()
    h=svc.digest(path)
    with identities(r["temp"]) as db:
        for m,body in frames(path):
            total=m.get("total",m["count"])
            a=m["start"]-counts["events"]
            if diag:
                check(total<=1000 and m["method"]=="strict","Analysis supports strict streams up to 1000 events")
            def step(*args):
                tick(counts["events"],total,"Checking window")
            step()
            ev=None
            if info:
                scope=expected(m,info)
                ev=list(batches(original,scope,step))
                unique(db,flatten(ev))
            merge(counts,examine(m,body,ev,None,step,diag,sink))
    check(svc.digest(path)==h and (not info or svc.digest(original)==info["sha256"]),"Input changed")
    status="Structural integrity only" if standalone else ("Source-relative audit passed" if m["method"]=="strict" else "Exact words verified")
    result=observed(counts,m["method"])
    if standalone:
        result["lossless"]=None
    return dict(**result,artifact=str(path),artifact_sha256=h,source_hash=m["sha"],format="MW42 v1",header=m,
        scope=dict(start=a,count=total,groups=m.get("groups","1111"),tol=m.get("tol")),status=status,records=records,
        elapsed_s=clock()-begin,peak_MiB=svc.peak()/2**20,series=diag.series if diag else {},
        migration=diag.migration if diag else {},undefined=diag.undefined if diag else {})
