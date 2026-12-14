"""E5 publication audit. Read-only w.r.t. all frozen measurements."""
from pathlib import Path
import csv,hashlib,json,gzip,sys,math,random,subprocess
from collections import Counter,defaultdict
from fractions import Fraction
from benchmarks.b42.report import record,PLAN,ALL,C,group,performance
from benchmarks.b42.stats import paired
from physcompress.atlas.windows42 import canonical,sha

BASE="8504beab203beff39c779bd3ee6efe9f8e26caf7"
B=Path("results/e2_4_2_b")
E=Path("results/e3_3")
O=Path("paper/supplementary")
def require(ok,what):
    if not ok:
        raise ValueError(what)


def load(p):
    return json.loads(p.read_bytes())


def table(p):
    with p.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def dump(name,obj):
    (O/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")


def freeze():
    base=load(Path("results/e4/verification/frozen.json"))
    for k,v in base.items():
        if k.endswith(".exe"):
            continue
        require(sha(Path(k).read_bytes().replace(b"\r\n",b"\n"))==v,k)
    files=[B/"manifests/plan.json",E/"manifests/config.json",E/"manifests/input.json",
           E/"manifests/sources.json",Path("studio/resources/policies.json"),Path("results/e2_4_2_bounded/manifests/plan.json"),
           B/"verification/ledger.json",Path("studio/accounting.py"),Path("scripts/e4_recover.py"),
           Path("lean-toolchain"),Path("lake-manifest.json"),*Path("PhysCompress").rglob("*.lean")]
    for p in files:
        base[p.as_posix()]=sha(p.read_bytes().replace(b"\r\n",b"\n"))
    for p in PLAN["policies"]:
        require(sha(canonical(p["policy"]))==p["digest"],"policy")
    dump("freeze.json",dict(commit=BASE,files=base,linux={k:PLAN["software"][k] for k in ("bridge","native")}))


def audit(local):
    freeze()
    rows=[record(i) for i in range(200)]
    ledger=load(B/"verification/ledger.json")
    require(len(ledger)==208,"ledger")
    for name,h in ledger.items():
        data=(B/"benchmarks"/name).read_bytes()
        require(sha(data)==h,name)
        x=json.loads(gzip.decompress(data))
        w=x["window"]
        suffix=name[3:].split(".")[0]
        ref=rows[int(name[:3])]
        require(ref["window"]==w and x["input"]==ref["input"],"repetition")
        for k,r in x["methods"].items():
            require(r["sha"]==ref["methods"][k]["sha"],"repetition digest")
            if local:
                p=Path("tmp/b42/outputs")/suffix/sha(canonical(w))/(k+".mw")
                require(p.stat().st_size==r["bytes"] and sha(p.read_bytes())==r["sha"],str(p))
    seen=set()
    for f in PLAN["files"]:
        b=(B/"manifests"/(f["file"]+".json.gz")).read_bytes()
        require(sha(b)==f["ids"],"identities")
        ids=json.loads(gzip.decompress(b))
        require([i[0] for i in ids]==[k for a in f["starts"] for k in range(a,a+1000)],"ranges")
        seen.update((i[1],i[2]) for i in ids)
    require(len(seen)==200000 and len({f["run"] for f in PLAN["files"]})==40,"unique sample")
    raw=table(Path("results/e4/accounting/windows.csv"))
    require(len(raw)==len(rows),"raw coverage")
    for i,(x,r) in enumerate(zip(raw,rows)):
        require(int(x["index"])==i and all(int(x[k])==r["methods"][k]["bytes"] for k in ALL),"size")
        if local:
            from benchmarks.e33.codec import decode,fields
            from studio.accounting import serialize
            w=r["window"]
            events,_=decode((Path("tmp/b42/outputs")/sha(canonical(w))/"z19.mw").read_bytes())
            side,g=fields(events)
            words,blob=serialize(events,w)
            require(sha(side+b"".join(v.tobytes() for v in g))==r["input"] and words==int(x["native_bytes"])
                and len(blob)==int(x["raw_bytes"]) and sha(blob)==x["raw_sha"],"lossless reconstruction")
    numbers={k:sum(int(x[k]) for x in raw) for k in (*ALL,"raw_bytes","native_bytes","met_bytes")}
    numbers["source_bytes"]=sum(f["size"] for f in PLAN["files"])
    numbers["historical_transfer"]=sum(a["local"] for q in ("blind","execution") for a in load(B/"logs"/(q+"-transfer.json")))
    size=numbers["strict"]
    numbers.update(complete_bytes=size,saved_bytes=numbers["raw_bytes"]-size,ratio=numbers["raw_bytes"]/size,reduction_pct=100*(1-size/numbers["raw_bytes"]))
    require(numbers==load(Path("results/e4/accounting/summary.json")),"accounting")
    for k,v in group("all",rows).items():
        require(str(v)==table(B/"statistics/aggregate.csv")[-1][k],k)
    for k in ("window","cluster"):
        for item in table(B/("statistics/"+k+".csv")):
            label=item["unit"]
            selected=[rows[int(label)]] if k=="window" else [r for r in rows if r["window"]["cluster"]==label]
            require(all(str(v)==item[j] for j,v in group(label,selected).items()),label)
    for n in (1,2,4):
        result,sims=paired(rows,n)
        require(canonical(result)==canonical(load(B/"statistics/bounds.json")[str(n)]),"bounds")
        if n==1:
            require(sims==[list(map(float,x.values())) for x in table(B/"figures/05_bootstrap.csv")],"bootstrap")
    checks={}
    for k in C:
        ms=[r["methods"][k] for r in rows]
        totals=Counter()
        changes=Counter()
        for m in ms:
            s=m["stats"]
            require(s["events"]==1000 and sum(s.get(key,0) for key in ("causal","signed_enum","signed_reserve","signed_exact"))==1000,"universal")
            require(m["max_errors"]["mass"]==0 and not s.get("violations"),"final")
            totals.update(s)
            for j,v in m["migration"].items():
                require(sum(v.values())==1000 and not v.get("undefined"),"selection denominator")
                changes[j]+=v.get("into",0)+v.get("out",0)
        for v in table(B/"verification/selection.csv"):
            if v["method"]==k:
                require(int(v["entered"])+int(v["left"])==changes[v["selection"]] and int(v["defined"])==200000,"migration")
        for j,v in totals.items():
            if not j.startswith("max"):
                require(load(B/"verification/physical.json")[k][j]==v,j)
        pairs=sum(totals[j] for j in ("SS","SE","EE"))
        require(pairs==12880786 and totals["objects"]==1866832,"scope")
        checks[k]=dict(pairs=pairs,masks=totals["masks"],whole=totals["whole"],changes=changes)
    for exp,actual in zip(table(B/"statistics/performance.csv"),performance(rows),strict=True):
        require(all(str(v)==exp[k] for k,v in actual.items()),"time")
    resources=load(B/"statistics/resources.json")
    sessions=[load(p) for p in (B/"logs").glob("session-*")]
    require(math.isclose(sum(x["end"]-x["start"] for x in sessions),resources["wall"]) and
            max(x["rss"] for x in sessions)==resources["rss"],"wall/RSS")
    rates=table(E/"figures/05-tolerance.csv")
    for item in rates:
        data=load(E/"benchmarks"/(item["job"]+".json"))
        vals=[data["1-"+str(i)] for i in range(1,21)]
        require(sum(v["size"] for v in vals)==int(item["bytes"]),"rate "+item["job"])
    dump("audit.json",dict(measurements=numbers,checks=checks,savings={k:100*(1-size/numbers[k]) for k in ALL},
        events=len(seen),configurations=sum(len(x["methods"]) for x in rows),rate_points=len(rates)))
    print("Reconciled 200 windows, 208 records,",len(rates),"rate points. Local binary verification:",local)


if __name__=="__main__":
    audit("--local" in sys.argv)
