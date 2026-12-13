"""Offline A3 review. Candidate reads are exclusively schema and identity."""
from scripts.atlas_a2 import OUT, plan, read_identity, IDENTITY, digest
from pathlib import Path
import json, hashlib, zlib, subprocess, uproot
from benchmarks.scale.design import rank
from physcompress.atlas.windows42 import canonical, sha

BASE = "d10887eecc5a28ef69a65d371bf28ec83cf711de"
DEST = Path("results/e2_4_2_bounded")
MAN = DEST/"manifests"
EXE = Path("build/windows-release/physcompress.exe")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def load(path):
    return json.loads(path.read_bytes())


def verify_code():
    git = ["git", "-c", "safe.directory=C:/Research/PhysCompress"]
    paths = (OUT/"manifests/baseline.sha256").read_text().splitlines()
    for line in paths:
        h, p = line.split(" ", 1)
        data = Path(p).read_bytes()
        require(h in (digest(data), digest(data.replace(b"\r\n", b"\n"))), p)
    subprocess.run(git+["diff","--exit-code",BASE,"--","studio","cpp","python/physcompress","benchmarks/scale"],check=True)
    return dict(files=len(paths), native=digest(EXE.read_bytes()),
                baseline=digest((OUT/"manifests/baseline.sha256").read_bytes().replace(b"\r\n",b"\n")))


def prepare():
    code = verify_code()
    print(code)
    template = next(x["policy"] for x in load(Path("results/e2_4_2_a/manifests/policies.json"))
                    if x["policy"]["id"].startswith("d661cf42"))
    sources = load(OUT/"metadata/sources.json")["cached"]
    for k,v in template["sources"].items():
        require(digest((Path("tmp/b")/k).read_bytes()) == v["sha256"], k)
    rows, policies, windows, seen = [], [], [], set()
    for r,a in zip(plan(),load(OUT/"logs/access.json")):
        if "sha256" not in a:
            continue
        f = r["file"]
        m = load(OUT/"metadata"/(f+".json"))
        b = Path("tmp/scale/80000.json" if r["year"]=="2015" else "tmp/b/record.json").read_bytes()
        src = sources[r["year"]]
        require(digest(b)==src["sha256"],"index")
        item, = [i for g in json.loads(b)["metadata"]["_file_indices"] for i in g["files"] if i["file_id"]==f]
        require(item["key"]==r["key"] and item["checksum"]==a["adler"]==r["checksum"],"index identity")
        path = Path("tmp")/(f+".root")
        h, ad = hashlib.sha256(), 1
        with path.open("rb") as stream:
            for part in iter(lambda: stream.read(2**20),b""):
                h.update(part)
                ad = zlib.adler32(part,ad)
        require(h.hexdigest()==a["sha256"] and f"adler32:{ad:08x}"==r["checksum"]
                and path.stat().st_size==item["size"],"integrity")
        with uproot.open(path) as root:
            t = root["CollectionTree"]
            require(str(root.file.uuid)==m["guid"] and t.typenames()==m["schema"]
                    and t.num_entries==m["entries"],"file drift")
            missing = [k for k,v in template["schema"].items() if m["schema"].get(k)!=v]
            print(r["run"], missing, t.aliases, [k for k in m["schema"] if ("lectron" in k or "uon" in k) and missing][:12])
            if missing:
                require(r["run"]=="266904","schema")
                continue
            reads = []
            arrays = [read_identity(t,k,reads.append) for k in IDENTITY]
            require(digest(b"".join(x.tobytes() for x in arrays))==m["identity_sha256"],"ids")
            for run,event in zip(*arrays[:2],strict=True):
                key = int(run),int(event)
                require(key not in seen and int(run)==int(r["run"])!=296939,"overlap")
                seen.add(key)
        require(m["FileMetaDataAux./FileMetaDataAux.productionRelease"]==template["release"]
                and m["writer"]==template["writer"] and m["block_agreement"]
                and m["FileMetaDataAuxDyn.amiTag"]==["r13286_p4910_p6026"],"producer")
        p = dict(template, source=a["sha256"], id=f, record=int(r["record"]), doi=src["doi"],
                 dataset=r["name"].split(":")[0]+" DAOD_PHYSLITE", review="E2_4_2_A3_SOURCE_ADMISSION.md",
                 evidence=m["guid"], metadata=sha(canonical(m)), index=src,
                 sources={k:v for k,v in template["sources"].items() if k!="record.json"})
        key = sha(canonical(p))
        policies.append(dict(policy=p,digest=key))
        rows.append(dict(file=f,url=a["url"],uri=item["uri"],size=item["size"],checksum=r["checksum"],
                         entries=m["entries"],identity=m["identity_sha256"],reads=reads))
        for start in sorted(range(0,m["entries"]-999,1000),key=lambda i:rank("start",p["source"],i))[:10]:
            windows.append(dict(sha=p["source"],file=f,record=p["record"],policy=key,
                                stratum=r["year"],cluster=r["run"],start=start,count=1000))
    data = canonical(dict(track="B",code=code,files=rows,policies=policies,windows=windows))
    (MAN/"plan.json").write_bytes(data)
    print(sha(data),len(windows))


if __name__=="__main__":
    prepare()
