"""CERN record and bounded individual file retrieval. Never request archives."""
import hashlib
import json
from pathlib import Path
import subprocess
import time
import zlib
import uproot

CACHE=Path("tmp/e241")
OUT=Path("results/e2_4_1")
M=OUT/"manifests"
CERN="https://opendata.cern.ch"
LIMIT=5*1024**3


def write(path,data):
    path.write_bytes((json.dumps(data,indent=2,sort_keys=True)+"\n").encode())


def get(url,path,maximum):
    if not url.startswith(CERN+"/") or sum(p.stat().st_size for p in CACHE.rglob('*') if p.is_file())+maximum>LIMIT:
        raise ValueError("host or disk quota")
    t=time.perf_counter()
    result=subprocess.run(["curl.exe","-fsSL","--max-time","240","--max-filesize",str(maximum),
                           "-o",str(path),url],capture_output=True,text=True)
    if result.returncode:
        raise OSError(result.stderr)
    return time.perf_counter()-t


def select(n):
    path=CACHE/f"{n}.json"
    if not path.exists():
        get(f"{CERN}/api/records/{n}",path,50000000)
    record=json.loads(path.read_bytes())["metadata"]
    if n==80020:
        write(M/"parent.json",dict(title=record["title"],doi=record["doi"]))
        return
    files=([f for group in record["_file_indices"] for f in group["files"]][:3] if n==80001
           else sorted([f for f in record["files"] if f["key"].startswith("data_") and f["key"].endswith(".root")],
                       key=lambda f:f["key"])[:3])
    attempts=[]
    for f in files:
        url=f"{CERN}/record/{n}/files/{f['key']}"
        local=CACHE/f"{n}_{f['key']}.root"
        try:
            if f["size"]>500*1024**2:
                raise ValueError("per-file cap")
            def valid():
                if not local.exists() or local.stat().st_size!=f['size']:
                    return False
                adler=1
                with local.open('rb') as src:
                    for chunk in iter(lambda:src.read(1024**2),b''):
                        adler=zlib.adler32(chunk,adler)
                return f"adler32:{adler:08x}"==f["checksum"]
            elapsed=0 if valid() else get(url,local,f["size"])
            if not valid():
                raise ValueError("size/checksum")
            with local.open("rb") as src:
                digest=hashlib.file_digest(src,"sha256").hexdigest()
            with uproot.open(local) as root:
                print(n,root.keys()[:12],flush=True)
                schema={key:dict(entries=obj.num_entries,types=obj.typenames())
                        for key,cls in root.classnames().items() if cls=="TTree"
                        for obj in [root[key]]}
            write(M/f"{n}_schema.json",schema)
            write(M/f"{n}.json",dict(record=n,doi=record["doi"],title=record["title"],url=url,
                    source=f,local=local.name,sha256=digest,seconds=elapsed,failures=attempts))
            return
        except Exception as ex:
            attempts.append(dict(url=url,error=str(ex)))
            write(M/f"{n}_failures.json",attempts)
            print(attempts[-1],flush=True)
    raise RuntimeError(n)


if __name__=="__main__":
    M.mkdir(parents=True,exist_ok=True)
    CACHE.mkdir(parents=True,exist_ok=True)
    for n in (80020,80001,15005,15006,15003):
        select(n)
