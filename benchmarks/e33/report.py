"""Build the E3.3 reports from archived, hash-bound observations only."""
import csv,json,statistics
from pathlib import Path
from collections import Counter
from hashlib import sha256

OUT=Path("results/e3_3")
BENCH=OUT/"benchmarks"
V=OUT/"verification"
GROUPS=["283608","300487","total"]
MAIN=["athena","sz","zfp","qpet","mx"]


def read(path):
    return json.loads(path.read_bytes())


def write(path,rows):
    with path.open("w",newline="") as f:
        obj=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator="\n")
        obj.writeheader()
        obj.writerows(rows)


def collect(job,data,run,native=False):
    root=job.startswith(("tree-","ntuple-"))
    name=job.rsplit("-",1)[0] if job not in ("boa","zfpExact") else job
    lossy=name in MAIN+["szRel","zfpPrecision","zfpRate"]
    tol=job.rsplit("-",1)[1] if lossy else "0"
    cat="D" if root else ("C" if native else "B") if lossy else "A"
    ii=([1,11] if root else list(range(1,21)))
    if run!="total":
        ii=[x for x in ii if GROUPS[int(x>10)]==run]
    reps=3 if not lossy or (name in MAIN and tol=="1") else 1
    results=[]
    for j in range(1,reps+1):
        rr=[data[f"{j}-{i}"] for i in ii]
        results.append([r["native"] if native else r for r in rr])
    count=20000 if run=="total" else 10000
    def timing(k):
        return statistics.median(sum(x.get(k,0.) for x in rr) for rr in results)
    rows=results[0]
    sizes=[sum(x["size"] for x in rr) for rr in results]
    assert len(set(sizes))==1
    size=sizes[0]
    for rep in results[1:]:
        assert [x.get("digest") for x in rep]==[x.get("digest") for x in rows]
    stats=Counter()
    parts=Counter()
    diag=Counter()
    maxima={}
    transitions=Counter()
    for x in rows:
        stats.update(x.get("stats",{}))
        parts.update(x.get("parts",{"file":x["size"]}))
        diag.update(x.get("undefined",{}))
        for k,v in x.get("migration",{}).items():
            transitions[k]+=v.get("into",0)+v.get("out",0)
        for k,v in x.get("max_errors",{}).items():
            maxima[k]=max(v,maxima.get(k,0.))
    parts["frame"]=size-sum(parts.values())
    assert parts["frame"]>=0
    raw=[[data[f"{j}-{i}"] for i in ii] for j in range(1,reps+1)]
    prep=statistics.median(sum(x["prep"] for x in rr) for rr in raw)
    peak=max(x["rss"] for rr in raw for x in rr)
    wall=timing("wall") if not native else statistics.median(sum(x["enc"]+x["dec"]+x["audit"]+r["prep"] for x,r in zip(rr,orig)) for rr,orig in zip(results,raw))
    st=stats
    if lossy:
        assert st["events"]==count
        assert st["objects"]==[61449,74162,135611][GROUPS.index(run)]
        assert st["violations"]==0 or native
    bad=st["violations"]
    signed=sum(st[k] for k in ("signed_enum","signed_reserve","signed_exact"))
    changed=st["escaped"] if name=="mx" else st["fixed"]+st["repaired"]
    row=dict(job=job,category=cat,run=run,method=name if lossy else job,tolerance=tol,
             reps=reps,events=count,bytes=size,prep=prep,enc=timing("enc"),dec=timing("dec"),
             screening=timing("screening"),repair=timing("repair"),audit=timing("audit"),wall=wall,
             compute=timing("enc")+timing("dec")+timing("repair"),
             peak_MiB=peak/2**20,events_s=count/wall,
             objects_s=[61449,74162,135611][GROUPS.index(run)]/wall,
             violations=bad,whole=st["whole"],repaired=st["repaired"],exact_objects=changed,
             signed=signed,masks=st["masks"],causal=st["causal"],unresolved=st["unresolved"],
             invalid_domain=st["invalid_domain"],undefined=st["undefined"],
             zero_or_enclosed=st["zero_or_enclosed"],
             max_pair_pct=100*max(x.get("stats",{}).get("max_pair",0) for x in rows),
             migrations=sum(transitions.values()))
    if lossy and not native:
        assert signed+st["causal"]+st["undefined"]==count
        assert st["SS"]+st["SE"]+st["EE"]==[213855,307787,521642][GROUPS.index(run)]
    return row,dict(parts=parts,observable_max=maxima,undefined=diag,transitions=transitions)


def nondominated(rows,metric):
    return [r for r in rows if not any(a["bytes"]<=r["bytes"] and a[metric]<=r[metric]
        and (a["bytes"]<r["bytes"] or a[metric]<r[metric]) for a in rows)]


def run():
    config=read(OUT/"manifests/config.json")
    jobs=[a+"-"+b for a,b in config["lossless"]]+list(config["root"])+["zfpExact","boa"]
    jobs+=[k+"-"+tol for k in MAIN for tol in ("0.01","0.1","0.5","1","5")]
    jobs+=["szRel-1","zfpRate-1","zfpPrecision-1"]
    records=[]
    extra={}
    details=[]
    for job in jobs:
        data=read(BENCH/(job+".json"))
        assert "warm" in data
        for group in GROUPS:
            for native in ([False,True] if "native" in data["1-1"] else [False]):
                row,d=collect(job,data,group,native)
                records.append(row)
                extra["/".join([group,row["category"],job])]=d
        for i in range(1,21):
            key=f"1-{i}"
            if key in data and "native" in data[key]:
                r=data[key]["native"]
                details.append(dict(job=job,window=i,absolute=r["absolute"],square=r["square"],
                                    field_range=r["range"],violations=r["stats"].get("violations",0)))
    for group in GROUPS:
        rr=[x for x in records if x["run"]==group]
        ref=min(r["bytes"] for r in rr if r["category"]=="A")
        mx=next(r["bytes"] for r in rr if r["job"]=="mx-1")
        for r in rr:
            r.update(saving_vs_mx=100*(1-r["bytes"]/mx),saving_vs_lossless=100*(1-r["bytes"]/ref))
    write(V/"measurements.csv",records)
    (V/"diagnostics.json").write_text(json.dumps(extra,sort_keys=True,indent=1)+"\n")
    write(V/"native_errors.csv",details)
    write(V/"pareto.csv",[dict(r,axis=k) for cat in "ABCD" for k in ("wall","max_pair_pct")
        for r in nondominated([x for x in records if x["run"]=="total" and x["category"]==cat
                               and x["tolerance"] in ("0","1")],k)])
    return records,extra


if __name__=="__main__":
    run()
