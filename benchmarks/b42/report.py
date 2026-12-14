"""Rebuild all descriptive tables and figures from immutable completion records."""
from .sample import *
from .stats import *
from collections import Counter
from statistics import median
from itertools import groupby

B=OUT/"benchmarks"
S=OUT/"statistics"
V=OUT/"verification"
F=OUT/"figures"
D=("px_fast","strict","lossless","athena","szRel","zfp")
C=("strict","athena","szRel","zfp")
NAMES=dict(zip(ALL,["PX5","MXB1","Rows","Columns","Shuffle","Matched","Z19","Athena","SZ3 rel","ZFP"]))
PLAN=load(M/"plan.json")


def table(p,rows):
    with p.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def record(i,suffix=""):
    path=B/(str(i).zfill(3)+suffix+".json.gz")
    r=json.loads(gzip.decompress(path.read_bytes()))
    check(r["verified"] and r["window"]==PLAN["windows"][i] and set(r["methods"])==set(ALL),"incomplete")
    return r


def group(label,rows):
    vec=total(map(vector,rows))
    return dict(unit=label,events=len(rows)*1000,objects=sum(x["objects"] for x in rows),
        **dict(zip(ALL+("old","new"),vec)),**dict(zip(LABELS[:2]+tuple("vs_"+k for k in LABELS[2:]),
        (None if x is None else float(x) for x in metrics(vec)))))


def diagnostics(rows):
    summary={}
    selections=[]
    obs=[]
    for k in D:
        vals=[r["methods"][k] for r in rows]
        counts=Counter()
        for m in vals:
            for j,n in m.get("stats",{}).items():
                if j.startswith("max"):
                    counts[j]=max(counts[j],n)
                else:
                    counts[j]+=n
            if "native" in m:
                counts["before"]+=m["native"]["stats"].get("violations",0)
        summary[k]=dict(counts)
        for key in ("pt25","eta25","close04","mass90"):
            c=Counter()
            for v in vals:
                c.update(v["transitions"].get(key,{}))
            n=sum(v for j,v in c.items() if "None" not in j)
            entered,left=c["False->True"],c["True->False"]
            selections.append(dict(method=k,selection=key,source=sum(v for j,v in c.items() if j.startswith("True")),
                decoded=sum(v for j,v in c.items() if j.endswith("True")),entered=entered,left=left,
                defined=n,migration=(entered+left)/n,undefined=sum(c.values())-n,
                lost_definition=c["True->None"]+c["False->None"],gained_definition=c["None->True"]+c["None->False"],
                unavailable=len(rows)*1000-sum(c.values())))
        for key in sorted({j for v in vals for j in v["distribution"]}):
            vs=[m["distribution"][key] for m in vals if key in m["distribution"]]
            for name in ("source","decoded","absolute","relative"):
                bins=total(v[name] for v in vs)
                obs.append(dict(method=k,observable=key,quantity=name,defined=sum(bins),
                    source_undefined=sum(v["undefined"].get(key,0) for v in vals),
                    decoded_undefined=sum(v["decoded_undefined"].get(key,0) for v in vals),
                    zero_changed=sum(v["zero_changed"] for v in vs),
                    maximum_absolute=max(v["max_errors"].get(key,0) for v in vals),
                    maximum_relative=max(v["max_relative"] for v in vs),
                    **dict(zip(["zero",*["le1e"+str(i) for i in range(-16,11)],"overflow"],bins,strict=True))))
    table(V/"selection.csv",selections)
    table(V/"observables.csv",obs)
    atomic(V/"physical.json",summary)
    return summary,selections,obs


def performance(rows):
    out=[]
    for k in ALL:
        ms=[r["methods"][k] for r in rows]
        dec=sum(m.get("dec",m.get("readback",r["phases"].get(k,{})).get("decode_s",0)) for r,m in zip(rows,ms))
        enc=sum(m["encode"] for m in ms)
        out.append(dict(method=k,seconds=sum(m["seconds"] for m in ms),candidate_encode=enc,
            decode=dec,final_audit=sum(m["verify"] for m in ms)-dec,
            screening=sum(m.get("screening",0) for m in ms),repair=sum(m.get("repair",0) for m in ms),
            encode_rate=len(rows)*1000/enc,decode_rate=len(rows)*1000/dec))
    return out


def report():
    for p in (S,V,F):
        p.mkdir(exist_ok=True)
    rows=[record(i) for i in range(200)]
    bywindow=[dict(**group(i,[r]),cluster=r["window"]["cluster"],start=r["window"]["start"],
                   input_sha=r["input"],seconds=r["seconds"],peak=r["peak"]) for i,r in enumerate(rows)]
    clusters=sorted([dict(**group(f["cluster"],rows[j*5:j*5+5]),run=f["run"],file=f["file"])
                     for j,f in enumerate(PLAN["files"])],key=lambda x:x["unit"])
    years=[group(y,[r for r in rows if r["window"]["stratum"]==y]) for y in ("2015","2016")]
    allrow=group("all",rows)
    for name,data in [("window",bywindow),("cluster",clusters),("aggregate",years+[allrow])]:
        table(S/(name+".csv"),data)
    bounds={}
    for width in (1,2,4):
        bounds[width],draws=paired(rows,width)
        if width==1:
            table(F/"05_bootstrap.csv",[dict(zip(LABELS,d)) for d in draws])
            sims=draws
    atomic(S/"bounds.json",bounds)
    phys,sel,obs=diagnostics(rows)
    perf=performance(rows)
    table(S/"performance.csv",perf)
    timing=[]
    for i in PLAN["timing"]:
        reps=[record(i,"-t"+str(j)) for j in range(1,4)]
        for k in ALL:
            timing.append(dict(index=i,method=k,median=median(r["methods"][k]["seconds"] for r in reps),
                **{f"rep{n+1}":r["methods"][k]["seconds"] for n,r in enumerate(reps)}))
    table(S/"timing.csv",timing)
    sessions=[load(p) for p in LOG.glob("session-*.json")]
    costs={k:sum(r[k] for r in rows) for k in ("seconds","ingestion")}
    costs.update(wall=sum(r["end"]-r["start"] for r in sessions),rss=max(r["rss"] for r in sessions),
        phases={section:{key:sum(r["phases"][section].get(key,0) for r in rows)
            for key in sorted({j for r in rows for j in r["phases"][section]})} for section in rows[0]["phases"]})
    for phase in ("blind","execution"):
        a=load(LOG/(phase+"-transfer.json"))
        costs[phase]={k:sum(r[k] for r in a) for k in ("local","charge","seconds")}
    atomic(S/"resources.json",costs)
    figures(allrow,years,clusters,bywindow,bounds[1],sims,phys,sel,obs,perf)

def figures(agg,years,clusters,windows,bound,sims,phys,sel,obs,perf):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    import numpy as np
    plt.rcParams.update({"svg.hashsalt":"b42","axes.spines.top":False,"axes.spines.right":False,
        "axes.edgecolor":"#c5cbd3","font.size":10,"text.color":"#18304b","axes.labelcolor":"#18304b"})
    palette=["#157875","#dd6538","#465b96","#ab4e7c","#887740"]
    names=list(NAMES.values())
    def start(title,unit):
        fig,ax=plt.subplots(figsize=(10,5))
        ax.set_title(title,loc="left",weight="bold",fontsize=15,pad=18)
        ax.set_ylabel(unit)
        ax.set_axisbelow(True)
        ax.grid(axis="y",alpha=.2)
        return ax
    def save(ax,file,data=None):
        if data:
            table(F/(file+".csv"),data)
        fig=ax.figure
        if ax.get_legend_handles_labels()[1]:
            ax.legend(frameon=False,ncols=3,fontsize=9)
        fig.tight_layout()
        for ext in (".svg",".png"):
            fig.savefig(F/(file+ext),dpi=170,metadata={"Date":None} if ext==".svg" else None)
        svg=F/(file+".svg")
        svg.write_text("".join(line.rstrip()+chr(10) for line in svg.read_text().splitlines()))
        plt.close(fig)
    def bars(file,title,unit,keys,series):
        ax=start(title,unit)
        n=len(series)
        x=np.arange(len(keys))
        for j,(label,vals) in enumerate(series.items()):
            ax.bar(x+(j-(n-1)/2)*.8/n,vals,width=.78/n,color=palette[j],label=label if n>1 else None)
        if file=="14_throughput":
            ax.set_yscale("log")
        ax.set_xticks(x,keys,rotation=18)
        save(ax,file,[dict(item=k,**{l:v[i] for l,v in series.items()}) for i,k in enumerate(keys)])
    bars("01_complete","Complete storage across all registered windows","MB (decimal)",names,
         {"MB":[agg[k]/1e6 for k in ALL]})
    bars("02_year","Equal event allocation by year","MB (decimal)",names,
         {y["unit"]:[y[k]/1e6 for k in ALL] for y in years})
    for file,title,d,k in [("03_cluster","Original control by block",clusters,"saving"),
                            ("04_window","Original control by window in registration order",windows,"saving"),
                            ("07_athena","Verified Athena wrapper by block",clusters,"vs_athena"),
                            ("08_external","Best verified external total within each block",clusters,"vs_external"),
                            ("09_fallback","Reduction in nonempty whole copies versus PX5",clusters,"reduction")]:
        ax=start(title,"MXB1 reduction (%)")
        for j,y in enumerate(("2015","2016")):
            x=np.arange(len(d)//2)+j*len(d)//2
            ax.scatter(x,[100*d[i][k] if d[i][k] is not None else np.nan for i in x],s=18,label=y,color=palette[j])
        ax.set_xlabel("Index in source CSV (zero based)")
        ax.axhline(0,color="#486177",lw=.8)
        save(ax,file,d)
    fig,axs=plt.subplots(1,2,figsize=(10,4))
    for i,ax in enumerate(axs):
        ax.hist([100*d[i] for d in sims if d[i] is not None],bins=40,color=palette[i])
        ax.set_xlabel(["Savings (%)","Fallback reduction (%)"][i])
        ax.set_ylabel("Paired draws")
        if bound["lower"][i] is not None:
            ax.axvline(100*bound["lower"][i],color="black",ls="--")
    fig.suptitle("10,000 stratified draws and one-sided lower bounds",weight="bold")
    save(axs[0],"05_bootstrap")
    bars("06_bounds","Conditional paired bounds and exploratory estimates","Percent",
         ["Original","Fallback","Z19","Athena","SZ3","ZFP","Best external"],
         {k:[100*x if x is not None else np.nan for x in bound[k]] for k in ("estimate","lower")})
    bars("10_certificates","Universal certificates by proof path","Events",[NAMES[k] for k in C],
         {j:[phys[k].get(j,0) for k in C] for j in ("causal","signed_enum","signed_reserve","signed_exact")})
    ax=start("Absolute pair-mass error on jointly defined pairs","Combinations (log)")
    subset=[x for x in obs if x["method"] in C and x["quantity"]=="absolute" and x["observable"]=="pair"]
    keys=["zero",*["le1e"+str(i) for i in range(-16,11)],"overflow"]
    for j,r in enumerate(subset):
        ax.plot(range(len(keys)),[r[x] or np.nan for x in keys],".-",label=NAMES[r["method"]],color=palette[j])
    ax.set_yscale("log")
    ax.set_xticks(range(0,len(keys),3),[x.replace("le","") for x in keys[::3]])
    ax.set_xlabel("Upper bin edge (GeV)")
    save(ax,"11_errors",subset)
    bars("12_migration","Decisions entering or leaving each selection","Changed decisions",
         ["pT 25","|eta| 2.5","Delta R 0.4","Pair mass 90"],
         {NAMES[k]:[v["entered"]+v["left"] for v in sel if v["method"]==k] for k in C})
    bars("13_verified","Verified method time summed over windows","Worker seconds",names,
         {"seconds":[p["seconds"] for p in perf]})
    bars("14_throughput","Stage throughput excluding final audit","Events per second",names,
         {k:[p[k] for p in perf] for k in ("encode_rate","decode_rate")})
    sessions=[load(p) for p in LOG.glob("session-*.json")]
    bars("15_memory","Sampled process-tree RSS including shared pages","Peak MiB",
         ["Session "+str(i+1) for i in range(len(sessions))],{"MiB":[x["rss"]/2**20 for x in sessions]})
    data=[dict(method=k,MB=agg[k]/1e6,seconds=v["seconds"]) for k,v in zip(ALL,perf)]
    ax=start("Storage and verified runtime by contract","Complete MB")
    for j,(label,groupkeys) in enumerate([("Strict",C),("Lossless",ALL[2:7]),("Legacy",["px_fast"])]):
        points=sorted([r for r in data if r["method"] in groupkeys],key=lambda r:r["seconds"])
        best=float("inf")
        front=[]
        for i,r in enumerate(points):
            x,y=r["seconds"],r["MB"]
            r["frontier"]=y<best
            if y<best:
                best=y
                front.append((x,y))
            ax.scatter(x,y,color=palette[j])
            ax.annotate(NAMES[r["method"]],(x,y),xytext={"athena":(7,-14),"szRel":(6,7),"zfp":(-29,0),"strict":(-35,-8),"native":(-27,9),"columns":(6,6),"shuffle":(4,-12),"lossless":(-43,-9)}.get(r["method"],(4,6)),textcoords="offset points",fontsize=9)
        ax.plot(*zip(*front),color=palette[j],label=label,lw=1)
    ax.set_xscale("log")
    ax.margins(.14)
    ax.set_xlabel("Summed worker seconds (log)")
    save(ax,"16_pareto",data)


if __name__=="__main__":
    report()
