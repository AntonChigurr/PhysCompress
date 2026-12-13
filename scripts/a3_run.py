"""Pinned offline Track B orchestration. Scientific worker unchanged."""
import os, shutil, tempfile, time, subprocess
from contextlib import contextmanager
from pathlib import Path
from scripts.a3_review import DEST, MAN, EXE, load, require, verify_code, sha, canonical
from benchmarks.scale import runner
from physcompress.atlas.windows42 import METHODS, registry, select, validate, publish

PIN = "fda7a1d9fb8014da4b639e0205fd47cf88773ac01f273f747d3dd78e26cba249"
WORK = Path("tmp/a3-output")
LOG = DEST/"logs"


def admission(data, pin=PIN):
    import json
    require(sha(data)==pin, "manifest integrity")
    m = json.loads(data)
    ws = m["windows"]
    validate(ws)
    require(m["track"]=="B" and len(ws)==20 and all(w["count"]==1000 for w in ws), "scope")
    require(len({w["cluster"] for w in ws})==2 and all(w["cluster"]!="296939" for w in ws), "runs")
    index = registry(m["policies"], {p["digest"] for p in m["policies"]})
    require(len(index)==len(m["files"])==2, "policy count")
    for f in m["files"]:
        group = [w for w in ws if w["file"]==f["file"]]
        require(len(group)==10, "allocation")
        for w in group:
            p = select(w,index)
            require(p and p.get("metadata") and p.get("index") and p.get("evidence")
                    and w["start"]+1000<=f["entries"], "policy evidence")
    return m


def gate():
    data = (MAN/"plan.json").read_bytes()
    m = admission(data)
    git = ["git","-c","safe.directory=C:/Research/PhysCompress","show"]
    for path in (MAN/"plan.json",Path("docs/E2_4_2_BOUNDED_VALIDATION_PROTOCOL.md"),
                 Path("docs/E2_4_2_A3_SOURCE_ADMISSION.md"),Path(__file__).relative_to(Path.cwd())):
        remote = subprocess.check_output(git+["origin/main:"+path.as_posix()])
        require(remote==path.read_bytes().replace(b"\r\n",b"\n"),"unpublished registration")
    require(verify_code()==m["code"] and not os.getenv("PHYSCOMPRESS_NATIVE"),"implementation")
    return m


@contextmanager
def stage(src, expected, root=Path("tmp")):
    size = src.stat().st_size
    require(size <= 4<<30 and shutil.disk_usage(root).free-size>=12<<30, "reserve")
    require(sum(p.stat().st_size for p in root.rglob("*.root"))+size<=12<<30,"cache")
    with tempfile.NamedTemporaryFile(dir=root,prefix="a3-",suffix=".root",delete=False) as out:
        path = Path(out.name)
        owned = path.stat()
        try:
            with src.open("rb") as stream:
                shutil.copyfileobj(stream,out,2**20)
            out.close()
            require(path.stat().st_size==size and runner.svc.digest(path)==expected,"checksum")
            yield path
        finally:
            out.close()
            if path.exists() and not path.is_symlink() and os.path.samestat(owned,path.stat()):
                path.unlink()


def verify_record(folder,w):
    d = folder/sha(canonical(w))
    r = load(d/"record.json")
    require(r["window"]==w and set(r["methods"])==set(METHODS),"incomplete")
    for method,row in r["methods"].items():
        require(runner.svc.digest(d/(method+".mw"))==row["sha"],"damaged")
    return r


def process(path,ws,folder,end):
    for w in ws:
        key = sha(canonical(w))
        done = folder/(key+".done")
        if not done.exists():
            started = time.monotonic()
            r,log = runner.window((w,path,folder,2,end))
            require(verify_record(folder,w)==r,"record")
            publish(done,canonical(dict(record=sha(canonical(r)),log=log,seconds=time.monotonic()-started)))
        require(sha(canonical(verify_record(folder,w)))==load(done)["record"],"completion")


def historical():
    ref=load(Path("results/e2_4_1/manifests/80001.json"))
    ws=load(runner.HERE/"pilot.json")
    folder=Path("tmp/a3-history")
    folder.mkdir(exist_ok=True)
    with stage(Path("tmp/e241")/ref["local"],ref["sha256"]) as path:
        for _ in range(2):
            process(path,ws,folder,time.time()+600)
    require(not path.exists(),"eviction")
    r=verify_record(folder,ws[0])
    require(r==load(runner.HERE/"pilot_records.json")[0],"pilot drift")
    print("Historical replay, resumption and eviction passed")


def main():
    from datetime import datetime
    end=datetime.fromisoformat("2026-12-14T04:03:00+04:00").timestamp()
    started=time.time()
    m=gate()
    WORK.mkdir(exist_ok=True)
    try:
        for f in m["files"]:
            runner.guard(WORK,end)
            ws=[w for w in m["windows"] if w["file"]==f["file"]]
            with stage(Path("tmp")/(f["file"]+".root"),ws[0]["sha"]) as path:
                process(path,ws,WORK,end)
                for w in ws:
                    k=sha(canonical(w))
                    runner.commit(DEST/"verification"/(k+".json"),canonical(verify_record(WORK,w)),lambda:runner.guard(WORK,end))
                    runner.commit(LOG/(k+".json"),(WORK/(k+".done")).read_bytes(),lambda:runner.guard(WORK,end))
            print(f["file"],"verified",flush=True)
        publish(LOG/"complete.json",canonical(dict(manifest=PIN,started=started,seconds=time.time()-started)))
    except Exception as exc:
        publish(LOG/(str(time.time_ns())+".failure"),canonical(dict(error=repr(exc),started=started,seconds=time.time()-started)))
        raise


if __name__=="__main__":
    main()
