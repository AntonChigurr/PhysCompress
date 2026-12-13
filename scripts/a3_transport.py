"""WSL historical-only transport probe. No independent data URLs accepted."""
from pathlib import Path
import hashlib, json, subprocess, tempfile, time, urllib.request
import uproot
from XRootD import client

ref = json.loads(Path("results/e2_4_1/manifests/80001.json").read_bytes())
uri = ref["source"]["uri"]
assert uri in Path("tmp/a380001").read_text().splitlines()
spec = json.loads(Path("results/e3_2_b/manifests/producer.json").read_bytes())["schema"]
log = dict(uri=uri,url=ref["url"])
clock = time.monotonic


def inspect(path, row):
    start = clock()
    options = dict(handler=uproot.source.xrootd.XRootDSource) if path==uri else {}
    with uproot.open(path,timeout=15,num_workers=1,**options) as f:
        t = f["CollectionTree"]
        assert all(t.typenames().get(k)==v for k,v in spec.items())
        row.update(entries=t.num_entries, guid=str(f.file.uuid))
        t.arrays([k for k in spec if k.startswith("EventInfoAuxDyn.")],entry_stop=1000)
        row.update(metadata_s=clock()-start, logical_metadata=f.file.source.num_requested_bytes)
        start = clock()
        t.arrays(list(spec),entry_stop=1000)
        row.update(window_s=clock()-start,logical_total=f.file.source.num_requested_bytes)


def probe(mode, row, p):
    start = clock()
    if mode=="remote":
        f = client.File()
        status,_ = f.open(uri,timeout=15)
        row["connect_s"] = clock()-start
        if not status.ok:
            raise OSError(str(status))
        status,info = f.stat(timeout=15)
        assert status.ok and info.size==ref["source"]["size"]
        f.close()
        return inspect(uri,row)
    if mode=="xrdcp":
        result = subprocess.run(["xrdcp","--retry","0",uri,str(p)],timeout=75,capture_output=True)
        if result.returncode:
            raise OSError(result.stderr.decode()[-280:])
    else:
        headers = {"Range":"bytes=0-402"} if mode=="range" else {}
        with urllib.request.urlopen(urllib.request.Request(ref["url"],headers=headers),timeout=30) as resp:
            row.update(connect_s=clock()-start,status=resp.status)
            if headers:
                if resp.status!=206 or resp.headers.get("Content-Range")!=f"bytes 0-402/{ref['source']['size']}":
                    raise ValueError("range rejected")
                assert resp.read(403)[:4]==b"root"
                row["bytes"]=403
                return
            with p.open("xb") as out:
                while out.tell()<ref["source"]["size"]:
                    data=resp.read(min(1048576,ref["source"]["size"]-out.tell()))
                    if not data:
                        break
                    out.write(data)
    row.update(transfer_s=clock()-start,bytes=p.stat().st_size)
    assert hashlib.sha256(p.read_bytes()).hexdigest()==ref["sha256"]
    inspect(p,row)


import sys
retry = "--remote" in sys.argv
output = "remote.json" if retry else "transport.json"
for name in (("remote",) if retry else ("remote","xrdcp","range","https")):
    row = log[name] = {}
    start = clock()
    with tempfile.TemporaryDirectory(dir="tmp") as d:
        path=Path(d)/"dev.root"
        try:
            probe(name,row,path)
        except Exception as e:
            row["error"]=repr(e)
        row.update(seconds=clock()-start,storage=path.stat().st_size if path.exists() else 0)
        print(name,row,flush=True)
        (Path("results/e2_4_2_bounded/logs")/output).write_text(json.dumps(log,indent=2))
