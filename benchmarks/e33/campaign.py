"""Frozen E3.3 campaign. One process per method/setting, sequential windows."""
import sys, subprocess, traceback
from concurrent.futures import ThreadPoolExecutor
from .trial import *


def select():
    chosen={}
    for name,params in GRID.items():
        rows=json.loads((OUT/"benchmarks"/f"dev-{name}.json").read_bytes())
        check(len(params)==len(rows),"incomplete pilot")
        chosen[name]=min(range(len(params)),key=lambda j:rows[j]["size"])
    root={}
    for p in (OUT/"benchmarks").glob("dev-*-*-*.json"):
        r=json.loads(p.read_bytes())
        k=r["fmt"]+"-"+r["codec"]
        if k not in root or r["size"]<root[k]["size"]:
            root[k]=r
    return dict(index=chosen,grid=GRID,root={k:v["chunk"] for k,v in root.items()},
                lossless=LOSS,input=sha((OUT/"manifests/input.json").read_bytes()),plan=PIN)


def settings():
    frozen=json.loads((OUT/"manifests/config.json").read_bytes())
    check(canonical(frozen)==canonical(select()),"configuration drift")
    jobs={"boa":("boa","1",None,3)}
    for key in ["mx","athena","sz","zfp","qpet","szRel","zfpPrecision","zfpRate"]:
        main=key in ("mx","athena","sz","zfp","qpet")
        for i,tol in enumerate(TOLS if main else ["1"]):
            param=None
            if key!="mx":
                ix=frozen["index"][key] if tol=="1" else ([4,3,2,1,0][i] if key=="athena" else i)
                param=GRID[key][ix]
            jobs[key+"-"+tol]=(key,tol,param,3 if main and tol=="1" else 1)
    for key,chunk in frozen["root"].items():
        jobs[key]=(key,"0",chunk,3)
    jobs["zfpExact"]=("zfpExact","0",0,3)
    for l,c in LOSS:
        jobs[l+"-"+c]=("raw","0",(l,c),3)
    return jobs


def step(method,i,tol,p):
    guard()
    t=now()
    if method.startswith(("tree-","ntuple-")):
        from .roots import measure
        r=measure([0] if not i else list(range(i,i+10)),*method.split("-"),p)
    else:
        w,e=load(i)
        data=fields(e)
        prep=timer(t)
        if method=="mx":
            from .mx import run
            r=run(e,w,tol)
        elif method=="boa":
            from .boa import measure
            r=measure(e,data,w)
        elif method=="raw":
            r=raw(e,data,w,*p)
        else:
            r=trial(e,data,w,method,p,tol)
        r.update(prep=prep)
    r.update(wall=timer(t),rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
    return r


def worker(job):
    method,tol,p,reps=settings()[job]
    path=OUT/"benchmarks"/(job+".json")
    data=json.loads(path.read_bytes()) if path.exists() else {}
    if "warm" not in data:
        data["warm"]=step(method,0,tol,p)
        save(path,data)
    for rep in range(1,reps+1):
        for i in ([1,11] if method.startswith(("tree-","ntuple-")) else range(1,21)):
            k=f"{rep}-{i}"
            if k in data:
                continue
            r=step(method,i,tol,p)
            if rep>1:
                ref=data[f"1-{i}"]
                check(ref["size"]==r["size"] and ref.get("digest")==r.get("digest"),"repeat drift")
            data[k]=r
            save(path,data)
    print(job,"complete",flush=True)


def launch(key):
    env=dict(os.environ)
    if key=="boa":
        env["PYTHONPATH"]+=":"+str(next((Path.home()/"e33/boa/v/lib").glob("python*/site-packages")))
    guard()
    with (TMP/(key+".log")).open("w") as f:
        cmd=[sys.executable,"-m","benchmarks.e33.campaign",key]
        r=subprocess.run(cmd,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=DEADLINE-time.time())
    print(key,r.returncode,flush=True)


if __name__=="__main__":
    if len(sys.argv)>1:
        worker(sys.argv[1])
    else:
        jobs=settings()
        order=["boa","mx-1","athena-1","sz-1","zfp-1","qpet-1"]
        order+=[k for k in jobs if k not in order and jobs[k][-1]==3]
        order+=[k for k in jobs if jobs[k][-1]==1]
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(launch,order))
