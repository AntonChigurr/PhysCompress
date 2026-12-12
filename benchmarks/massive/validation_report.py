"""Rebuild audit tables and plots without running a codec."""
from collections import Counter, defaultdict
from statistics import median
import csv
import json
import math
from smoke import save, METHODS, TOLS, Fraction
from isolated import ROOT, POLICIES, check

NAMES = ("stress","generalization")
PCTS = sorted(float(Fraction(t)*100) for t in TOLS)


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def groups(rows,*keys):
    out = defaultdict(list)
    for row in rows:
        out[tuple(row[k] for k in keys)].append(row)
    return out


def med(rows,key):
    return median(float(r[key]) for r in rows if int(r["rep"]))


def endpoint(s,h):
    return "PASS" if 10*(s-h)>=s else "FAIL"


def paired(rows):
    ds = [r["delta"] for r in rows]
    s = sum(r["scalar"] for r in rows)
    return dict(events=len(rows),wins=sum(d>0 for d in ds),ties=ds.count(0),
                losses=sum(d<0 for d in ds),median=median(ds),scalar=s,
                hybrid=s-sum(ds),delta=sum(ds),saving=100*sum(ds)/s)


def report(name):
    dest = ROOT/name
    manifest = json.loads((ROOT/f"manifests/{name}.json").read_text())
    runs = read(dest/"runs.csv")
    events = read(dest/"events.csv")
    scope_count = 2 if name=="stress" else 1
    check(len(runs)==40*(len(METHODS)+2*(scope_count-1)), "incomplete")
    summary, comparisons, pairs, strata, selections, capacity, speeds = [],[],[],[],[],[],[]
    sizes = {}
    for key,rr in groups(runs,"percent","scope","method","wrapped").items():
        p,scope,m,w = key
        check([r["rep"] for r in rr]==list("0123") and len({r["sha256"] for r in rr})==1,key)
        check(not any(int(v) for r in rr for k,v in r.items() if k.endswith("_violations")),key)
        r = rr[0].copy()
        del r["rep"]
        for k in r:
            if k.endswith("_s"):
                r[k] = med(rr,k)
        size = sizes[float(p),scope,m,int(w)] = int(r["size"])
        r.update(decode_Bps=size/r["decode_s"],decode_particles_s=int(r["particles"])/r["decode_s"],
                 verify_pairs_s=int(r["pairs"])/r["verify_s"],wrapper_delta=size-int(r["inner"]))
        if scope=="full":
            check(all(int(r[k])==manifest[k] for k in ("particles","pairs","events")),key)
            r.update(raw_ratio=sizes[float(p),scope,"raw",0]/size)
        summary.append(r)
    for (p,scope),rr in groups(events,"percent","scope").items():
        methods = groups(rr,"method")
        data = []
        for (m,),records in methods.items():
            check(sum(int(r["size"]) for r in records)+(20 if m in ("raw","float32") else 77)
                  == sizes[float(p),scope,m,0],m)
            for mode,count in Counter(r["mode"] for r in records).items():
                selections.append(dict(percent=p,scope=scope,method=m,mode=mode,count=count,
                                       frequency=count/len(records)))
        for a,b in zip(*(methods[m,] for m in POLICIES), strict=True):
            check(a["event"]==b["event"],"order")
            s,h = int(a["size"]),int(b["size"])
            data.append(dict(**{k:a[k] for k in ("percent","scope","event","category","composition",
                                                  "n","mass_range","separation","ratio_mu","min_distance")},
                             scalar=s,hybrid=h,delta=s-h,scalar_mode=a["mode"],hybrid_mode=b["mode"]))
        pairs.extend(data)
        s,h = (sizes[float(p),scope,m,1] for m in POLICIES)
        confirm = scope=="full" and float(p) in (.01,.1,1)
        comparisons.append(dict(percent=p,scope=scope,scalar_z=s,hybrid_z=h,
                                saving_z=100*(s-h)/s,outcome=endpoint(s,h) if confirm else "descriptive",
                                **paired(data)))
        for key in ("category","composition","n","mass_range","separation"):
            for (label,),sub in groups(data,key).items():
                strata.append(dict(percent=p,scope=scope,group=key,label=label,**paired(sub)))
    for (m,),rr in groups(read(dest/"isolated.csv"),"method").items():
        seconds = med(rr,"seconds")
        size = int(rr[0]["size"])
        speeds.append(dict(method=m,seconds=seconds,size=size,ratio=sizes[1,"full","raw",0]/size,
                           events_s=manifest["events"]/seconds,particles_s=manifest["particles"]/seconds,
                           files_s=1/seconds,output_Bps=size/seconds,input_Bps=sizes[1,"full","raw",0]/seconds,
                           peak=max(int(r["peak"]) for r in rr)))
    searches = read(dest/"search.csv")
    primary = [r for r in searches if float(r["percent"])==1 and r["scope"]=="full" and int(r["rep"])]
    for (n,),rr in groups(primary,"n").items():
        by_rep = groups(rr,"rep")
        charges = [sum(float(r["seconds"]) for r in sub if r["method"]!="tree-convex")
                   for sub in by_rep.values()]
        count = len(rr)//18
        capacity.append(dict(n=n,events=count,seconds=median(charges),events_s=count/median(charges),
                             particles_s=int(n)*count/median(charges)))
    solvers = []
    for (p,scope,m),rr in groups(searches,"percent","scope","method").items():
        totals = [dict(rep=rep,**{k:sum(float(r[k]) for r in sub) for k in ("solver_s","seconds")})
                  for (rep,),sub in groups(rr,"rep").items()]
        solvers.append(dict(percent=p,scope=scope,method=m,solver_s=med(totals,"solver_s"),
                            seconds=med(totals,"seconds")))
    for filename,data in (("summary",summary),("comparisons",comparisons),("paired",pairs),
                          ("strata",strata),("selection",selections),("capacity",capacity),
                          ("throughput",speeds),("charges",solvers)):
        save(dest/(filename+".csv"),data)

def figures():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"svg.hashsalt":"phys233","axes.spines.top":False,"axes.spines.right":False,
                         "axes.edgecolor":"#bac5cf","text.color":"#17354a","font.size":10,
                         "axes.titleweight":"bold","axes.titlelocation":"left",
                         "axes.labelcolor":"#274352","axes.axisbelow":True})
    palette = ["#175887","#d55a32","#008578","#9d5995","#947322","#596475"]
    out = ROOT/"figures"
    out.mkdir(exist_ok=True)

    def collect(file):
        return [dict(corpus=name,**r) for name in NAMES for r in read(ROOT/name/f"{file}.csv")
                if r.get("scope","full")=="full" or file=="comparisons"]

    def panels(title):
        fig,axes = plt.subplots(1,2,figsize=(11,4.9),layout="constrained")
        fig.suptitle(title,fontsize=15,weight="bold")
        for ax,name in zip(axes,NAMES):
            ax.set_title(name.capitalize(),pad=12)
            ax.grid(axis="y",color="#e3e9ef")
        return fig,axes

    def finish(fig,key,data):
        save(out/(key+".csv"),data)
        fig.savefig(out/(key+".png"),dpi=175)
        path = out/(key+".svg")
        fig.savefig(path,metadata={"Date":None})
        path.write_text("\n".join(line.rstrip() for line in path.read_text(encoding="utf8").splitlines())+"\n",
                        encoding="utf8")
        plt.close(fig)

    def lineplot(key,title,data,field,unit):
        fig,axes = panels(title)
        for ax,name in zip(axes,NAMES):
            sub = [r for r in data if r["corpus"]==name]
            for i,((label,),rr) in enumerate(groups(sub,"series").items()):
                rr.sort(key=lambda r:float(r["percent"]))
                ax.plot(range(5),[float(r[field]) for r in rr],marker="o",label=label,color=palette[i])
            if field=="saving_z":
                ax.axhline(10,ls="--",color="#596475",label="10% reference")
                ax.axhline(0,lw=.8,color="black")
            ax.set_xticks(range(5),[f"{p:g}" for p in PCTS])
            ax.set(xlabel="Tolerance (%)",ylabel=unit)
            ax.legend(fontsize=8,frameon=False)
        finish(fig,key,data)

    summary = collect("summary")
    lineplot("01_bytes","Complete wrapped file size",
             [dict(series=r["method"],**r) for r in summary if r["wrapped"]=="1"
              and r["method"] in (*POLICIES,"raw","float32","tree-greedy","hybrid-convex")],"size","Bytes")
    comp = [dict(series=r["scope"],**r) for r in collect("comparisons")]
    lineplot("02_savings","Default hybrid versus scalar hybrid",
             [r for r in comp if r["scope"]=="full"],"saving_z","Wrapped savings (%)")
    for i,(key,title) in enumerate([("category","Event category"),("n","Particle count"),
                                     ("composition","Mass composition"),("separation","Minimum slope distance")],3):
        data = [r for r in collect("strata") if r["group"]==key]
        fig,axes = panels(title+"   /   bare record savings (%)")
        for ax,name in zip(axes,NAMES):
            rows = [r for r in data if r["corpus"]==name]
            labels = list(dict.fromkeys(r["label"] for r in rows))
            if key=="separation":
                labels = [l for l in ("zero","tiny","close","wide") if l in labels]
            grid = [[float(next(r["saving"] for r in rows if float(r["percent"])==p and r["label"]==l))
                     for p in PCTS] for l in labels]
            ax.grid(False)
            ax.imshow(grid,aspect="auto",cmap="Blues",vmin=0,vmax=55)
            ax.set_xticks(range(5),[f"{p:g}" for p in PCTS])
            ax.set_xlabel("Tolerance (%)")
            ax.set_yticks(range(len(labels)),labels)
            for y,row in enumerate(grid):
                for x,v in enumerate(row):
                    ax.text(x,y,f"{v:.1f}",ha="center",va="center",color="white" if v>30 else "#17354a")
        finish(fig,f"{i:02}_{key}",data)
    fig,ax = plt.subplots(figsize=(8,4.6),layout="constrained")
    data = [r for r in comp if r["corpus"]=="stress"]
    for i,scope in enumerate(("full","filtered")):
        rr = sorted([r for r in data if r["scope"]==scope],key=lambda r:float(r["percent"]))
        ax.bar([x+.38*i for x in range(5)],[float(r["saving_z"]) for r in rr],.36,
               color=palette[i],label=("All events","Excluding near")[i])
    ax.axhline(10,ls="--",color="#596475")
    ax.set_xticks([x+.19 for x in range(5)],[f"{p:g}" for p in PCTS])
    ax.set(title="Stress sensitivity   /   complete re-encodes",xlabel="Tolerance (%)",ylabel="Wrapped savings (%)")
    ax.legend(frameon=False)
    finish(fig,"07_sensitivity",data)
    data = [r for r in summary if r["method"] in POLICIES and r["wrapped"]=="0" and float(r["percent"])==1]
    fig,axes = panels("Inner bytes at 1%   /   mass and framing costs")
    for name,ax in zip(NAMES,axes):
        rr = [r for r in data if r["corpus"]==name]
        base = [0,0]
        for i,key in enumerate(("mass_payload","mass_metadata","event_metadata","header","remaining")):
            heights = [int(r[key]) if key!="remaining" else int(r["size"])-b for r,b in zip(rr,base)]
            ax.bar(POLICIES,heights,bottom=base,label=key.replace("_"," "),color=palette[i])
            base = [a+b for a,b in zip(base,heights)]
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.09),ncol=3,frameon=False,fontsize=8)
    finish(fig,"08_mass",data)
    data = [r for r in collect("events") if r["method"] in POLICIES and float(r["percent"])==1]
    fig,axes = panels("Event maxima   /   exact relative cross error at 1%")
    for name,ax in zip(NAMES,axes):
        for i,m in enumerate(POLICIES):
            x = sorted(100*float(r["max_relative"]) for r in data if r["method"]==m and r["corpus"]==name)
            ax.step([0,*x,1],[0,*[(j+1)/len(x) for j in range(len(x))],1],where="post",
                    color=palette[i],label=m)
        ax.set(xlabel="Maximum relative error (%)",ylabel="Cumulative event fraction")
        ax.legend(frameon=False)
    finish(fig,"09_errors",data)
    fig,axes = panels("Isolated wrapped encoding at 1%")
    data = collect("throughput")
    for name,ax in zip(NAMES,axes):
        for i,r in enumerate(r for r in data if r["corpus"]==name):
            ax.scatter(float(r["ratio"]),float(r["particles_s"]),s=90,label=r["method"],color=palette[i])
        ax.set(xlabel="Raw bytes / wrapped bytes",ylabel="Particles per second")
        ax.margins(.22)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.15),frameon=False)
    finish(fig,"10_speed",data)
    data = [r for r in collect("selection") if r["method"]=="hybrid"]
    fig,axes = panels("Default selection   /   fraction of events")
    for name,ax in zip(NAMES,axes):
        base = [0.]*5
        for i,mode in enumerate(("scalar-global","scalar-local","scalar-shared","tree-uniform","tree-greedy","raw")):
            y = [sum(float(r["frequency"]) for r in data if r["corpus"]==name and r["mode"]==mode
                     and float(r["percent"])==p) for p in PCTS]
            if any(y):
                ax.bar(range(5),y,bottom=base,label=mode,color=palette[i])
                base = [a+b for a,b in zip(base,y)]
        ax.set_xticks(range(5),[f"{p:g}" for p in PCTS])
        ax.set_xlabel("Tolerance (%)")
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.16),frameon=False,ncol=2,fontsize=8)
    finish(fig,"11_modes",data)
    data = [r for r in collect("charges") if float(r["percent"])==1]
    fig,axes = panels("Shared search at 1%   /   median worker seconds")
    for name,ax in zip(NAMES,axes):
        rr = [r for r in data if r["corpus"]==name]
        solver = [float(r["solver_s"]) for r in rr]
        ax.barh([r["method"] for r in rr],solver,label="Solver",color=palette[1])
        ax.barh([r["method"] for r in rr],[float(r["seconds"])-s for r,s in zip(rr,solver)],
                left=solver,label="Other incl. verification",color=palette[0])
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.08),frameon=False,ncol=2,fontsize=8)
    finish(fig,"12_cost",data)


if __name__=="__main__":
    for name in NAMES:
        report(name)
    figures()
