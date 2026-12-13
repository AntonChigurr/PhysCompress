"""Metadata-only registration. No independent physics access."""
from .sample import *
from .worker import PARAM
from physcompress.atlas.windows42 import registry,select,validate
from collections import Counter
import platform,sys

PLAN=M/"plan.json"
BASE="d521649106d630553f05c2da8ff2d9335292ba10"


def software():
    paths=[p for root in ("python/physcompress","studio","benchmarks/scale","benchmarks/e33","benchmarks/b42")
        for p in Path(root).rglob("*.py") if "tests" not in p.parts and "build" not in p.parts
        and not (root=="benchmarks/b42" and p.name not in {"sample.py","register.py","stats.py","worker.py","execute.py"})]
    paths+=list(map(Path,["scripts/atlas_a2.py","results/e3_3/manifests/config.json","results/e3_3/manifests/sources.json",
                          "results/e3_3/manifests/wsl.txt","docs/E2_4_2_B_FINAL_PROTOCOL.md","docs/E2_4_2_B_CLUSTER_DESIGN.md"]))
    hashes={str(p):digest(p.read_bytes().replace(b"\r\n",b"\n")) for p in paths}
    hashes["native"]=digest(Path("build/linux-release/physcompress").read_bytes())
    hashes["bridge"]=digest((Path.home()/"e33/bridge.so").read_bytes())
    check(hashes["native"]=="7885d1bfc18e6777d498bc76f4748f5a924666d063e14a27bdb5bf9364d434aa" and
          hashes["bridge"]=="888ade1b17fbdf476c1adaaac6384034ed095adcb6a07fe092b0e51acdec30f4","binary")
    return hashes


def identities(r):
    buf=(M/(r["file"]+".json.gz")).read_bytes()
    check(digest(buf)==r["ids"],"identity manifest")
    rows=json.loads(gzip.decompress(buf))
    check([x[0] for x in rows]==[i for start in r["starts"] for i in range(start,start+1000)]
          and all(x[1]==r["run"] for x in rows) and len({x[2] for x in rows})==5000,"identity conflict")
    return rows


def select_files():
    reports=load(M/"inspections.json")
    templates={int(x["policy"]["record"]):x["policy"] for x in
               load(Path("results/e2_4_2_bounded/manifests/plan.json"))["policies"]}
    files,policies,windows=[],[],[]
    for y,groups in load(M/"order.json").items():
        n=0
        for b in groups:
            if n==20:
                break
            for r in b["candidates"][:3]:
                rep=reports[r["file"]]
                if rep["status"]!="eligible":
                    continue
                p=templates[r["record"]]
                check(rep["cluster"]==b["cluster"] and not rep["missing"] and rep["productionRelease"]==p["release"]
                    and rep["writer"]==p["writer"] and set(rep["inputStream"][0])=={"StreamAOD"}
                    and rep["dataType"]==["StreamDAOD_PHYSLITE"] and rep["amiTag"]==["r13286_p4910_p6026"]
                    and rep["conditionsTag"]==["CONDBR2-BLKPA-RUN2-09"],"policy "+r["file"])
                p=dict(p,source=rep["sha"],id=r["file"],evidence=rep["uuid"],metadata=digest(pack(rep)),
                       review="E2_4_2_B_SOURCE_ADMISSION.md")
                key=digest(pack(p))
                policies.append(dict(policy=p,digest=key))
                w=dict(sha=p["source"],record=r["record"],file=r["file"],policy=key,
                       cluster=b["cluster"],stratum=y,count=1000)
                files.append(dict(r,cluster=b["cluster"],**{k:rep[k] for k in ("uuid","ids","sha","starts","entries")}))
                identities(files[-1])
                windows.extend(dict(w,start=s) for s in rep["starts"])
                n+=1
                break
    return files,policies,windows


def make():
    files,policies,windows=select_files()
    priors=EXPOSED.union(*(x["mini/runNumber"] for x in load(M/"prior.json").values()))
    check(not priors.intersection(r["run"] for r in files),"exposure")
    for k in ("file","uuid","sha","run","cluster"):
        check(len(files)==len({r[k] for r in files})==40,k)
    check(Counter(w["stratum"] for w in windows)=={"2015":100,"2016":100},"allocation")
    validate(windows)
    index=registry(policies,{w["policy"] for w in windows})
    check(all(select(w,index) for w in windows),"binding")
    config=load(Path("results/e3_3/manifests/config.json"))
    check(all(config["grid"][k][config["index"][k]]==v for k,v in PARAM.items()),"settings")
    cost=sum(r["size"] for r in files)
    used=sum(r["charge"] for r in load(LOG/"blind-transfer.json"))
    allowance(used,2*cost)
    check(time.time()+len(windows)*120+len(files)*240<END,"time headroom")
    return dict(files=files,windows=windows,policies=policies,seed=SEED,baseline=BASE,events=200000,
        metadata={p.name:digest(p.read_bytes()) for p in M.iterdir() if p!=PLAN},software=software(),
        secondary=PARAM,lossless="shuffle z19",timing=[0,100],bootstrap=10000,deadline=END,
        source_budget=BUDGET,charge=used,expected=cost,python=sys.version,platform=platform.platform(),
        packages=subprocess.check_output([sys.executable,"-m","pip","freeze"],text=True).splitlines(),
        compiler=subprocess.check_output(["g++","--version"],text=True).splitlines()[0])


if __name__=="__main__":
    check(not PLAN.exists(),"already registered")
    atomic(PLAN,make())
    print(digest(PLAN.read_bytes()))

