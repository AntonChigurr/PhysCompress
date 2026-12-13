"""Summarize the registered outcomes without re-opening a source."""
import csv
import json
from collections import Counter
from scripts.a3_run import (DEST, MAN, WORK, LOG, METHODS, PIN, admission, load,
                            canonical, sha, verify_record, require, runner)

BENCH = DEST/"benchmarks"


def summarize(rows):
    totals = Counter()
    sizes = Counter()
    maxima = {}
    diagnostic = {}
    times = Counter()
    audit = Counter()
    counts = Counter()
    undefined = Counter()
    peak = elapsed = 0
    for rec,log in rows:
        elapsed += log["seconds"]
        peak = max(peak,log["log"]["peak"])
        strict = rec["methods"]["strict"]
        for k,method in rec["methods"].items():
            sizes[k] += method["bytes"]
            counts[k] += method["fallback"]
            t,r = log["log"]["times"][k]
            times[k] += t
            audit[k] += r
        for k,v in strict["stats"].items():
            if k.startswith("max_"):
                maxima[k] = max(maxima.get(k,0),v)
            else:
                totals[k] += v
        for k,v in strict["max_errors"].items():
            diagnostic[k] = max(diagnostic.get(k,0),v)
        undefined.update(strict["undefined"])
    best = min(METHODS[2:],key=sizes.get)
    return dict(sizes=sizes,best=best,stats=totals,peak=peak,seconds=elapsed,
                times=times,readback=audit,maximum=maxima,diagnostic=diagnostic,
                diagnostic_undefined=undefined,fallback=counts,
                strict_ratio=sizes[best]/sizes["strict"],
                saving=1-sizes["strict"]/sizes[best],
                versus_px=1-sizes["strict"]/sizes["px_fast"],
                reduction=1-counts["strict"]/counts["px_fast"] if counts["px_fast"] else None)


def main():
    m=admission((MAN/"plan.json").read_bytes())
    complete=load(LOG/"complete.json")
    require(complete["manifest"]==PIN,"wrong plan")
    rows=[]
    identities=set()
    chart=[]
    for w in m["windows"]:
        key=sha(canonical(w))
        rec=load(DEST/"verification"/(key+".json"))
        log=load(LOG/(key+".json"))
        require(rec["window"]==w and log["record"]==sha(canonical(rec)),"integrity")
        if (WORK/key).exists():
            require(rec==verify_record(WORK,w),"worker record")
        for method in METHODS:
            name=method+".mw"
            target=BENCH/"outputs"/key/name
            target.parent.mkdir(parents=True,exist_ok=True)
            if not target.exists():
                runner.publish(target,(WORK/key/name).read_bytes())
            require(runner.svc.digest(target)==rec["methods"][method]["sha"],"output")
        require(len(rec["events"])==w["count"],"event loss")
        objects=pairs=0
        for i,(entry,run,lb,num,counts) in enumerate(rec["events"]):
            require(entry==i+w["start"] and str(run)==w["cluster"] and (run,num) not in identities,"identity")
            identities.add((run,num))
            n=sum(counts)
            objects+=n
            pairs+=n*(n-1)//2
        s=Counter(rec["methods"]["strict"]["stats"])
        require(objects==s["objects"]==s["canonical"]+s["escaped"] and pairs==s["pairs"],"coverage")
        require(s["events"]==1000==s["causal"]+s["signed"]+s["undefined"],"certificate scope")
        rows.append((rec,log))
        a=summarize(rows[-1:])
        chart.append(dict(run=w["cluster"],start=w["start"],**a["sizes"],best=a["best"],
                          saving=a["saving"],versus_px=a["versus_px"],old=a["fallback"]["px_fast"],
                          new=s["whole"],reduction=a["reduction"],objects=objects,canonical=s["canonical"],
                          pairs=pairs,undefined=s["undefined"],seconds=a["seconds"],peak=a["peak"]))
    with (BENCH/"windows.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(chart[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(chart)
    groups={w["cluster"]:summarize([r for r in rows if r[0]["window"]["cluster"]==w["cluster"]])
            for w in m["windows"]}
    groups["pooled"]=summarize(rows)
    (BENCH/"summary.json").write_bytes((json.dumps(groups,sort_keys=True,indent=2)+"\n").encode())
    plot(chart)


def plot(chart):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(1,2,figsize=(10,7),sharey=True,layout="constrained")
    for ax,key,threshold,title in zip(axes,["saving","reduction"],[2,50],
                                     ["Complete-file savings","Whole-event fallback reduction"]):
        for i,row in enumerate(chart):
            if row[key] is not None:
                ax.scatter(100*row[key],i,color="#155672" if i<10 else "#b84e1d",s=43)
        ax.axvline(threshold,color="#444444",ls="--",lw=1)
        ax.axhline(9.5,color="#cccccc")
        ax.set_title(title)
        ax.set_xlabel("Percent")
        ax.grid(axis="x",alpha=.15)
    axes[0].set_yticks(range(len(chart)),[f"{r['run']} / {r['start']:,}" for r in chart])
    axes[0].invert_yaxis()
    axes[0].set_ylabel("Run / first entry")
    fig.suptitle("Track B   |   1,000 events per window     -     Dashed lines mark descriptive targets")
    fig.savefig(DEST/"figures/windows.png",dpi=150)


if __name__=="__main__":
    main()
