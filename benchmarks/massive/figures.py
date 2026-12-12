"""Measured E2.3.2 development figures and source tables."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from smoke import save


def plot(root):
    with (root/"summary.csv").open() as f:
        summary = list(csv.DictReader(f))
    with (root/"events.csv").open() as f:
        events = list(csv.DictReader(f))
    charts = defaultdict(list)
    fig = root/"figures"
    fig.mkdir(exist_ok=True)

    def point(i, series, x, y):
        charts[i].append(dict(series=series,x=x,y=y))

    for r in sorted(summary,key=lambda r:float(r["percent"])):
        m = r["method"]
        policy = m.removesuffix("+zstd")
        x = float(r["percent"])
        size = int(r["actual_bytes"])
        if policy in ("hybrid","hybrid-convex"):
            if policy == "hybrid":
                point(10,"Wrapped" if m!=policy else "Bare", x,
                      next(int(t["actual_bytes"]) for t in summary
                           if t["percent"]==r["percent"] and t["method"]==m.replace("hybrid","hybrid-convex"))-size)
        if m==policy:
            if m=="hybrid":
                for key in ("mass_metadata","mass_payload"):
                    point(3,key.replace("_"," "),x,int(r[key]))
            continue
        if policy in ("raw","float32","scalar-hybrid","tree-uniform","hybrid"):
            point(1,policy,x,size)
        if policy in ("scalar-hybrid","hybrid"):
            point(2,policy,x,size)
            point(6,policy+" escaped fields",x,int(r["partial_fields"]))
            count = sum(1 for e in events if e["method"]==policy and e["tolerance"]==r["tolerance"]
                        and int(e["n"]) and e["reason"])
            point(6,policy+" raw nonempty events",x,count)
        if policy in ("scalar-hybrid","hybrid","hybrid-convex"):
            point(7,policy,x,100*float(Fraction(r["max_relative"])))
            point(8,policy+" encode",x,float(r["encode_s"]))
            point(8,policy+" decode",x,float(r["decode_s"]))
        if policy=="hybrid":
            point(7,"allowed",x,x)
            counts = Counter(e["mode"] for e in events if e["method"]==policy and e["tolerance"]==r["tolerance"])
            for key in ("raw","scalar-global","scalar-local","scalar-shared","tree-uniform","tree-greedy"):
                if key in counts:
                    point(9,key,x,counts[key])
    for i,axis in [(4,"category"),(5,"n")]:
        for policy in ("scalar-hybrid","hybrid"):
            grouped = defaultdict(list)
            for e in events:
                if e["method"]==policy and e["tolerance"]=="1/100" and int(e["n"]):
                    grouped[e[axis]].append(e)
            for key,group in sorted(grouped.items(),key=lambda kv:int(kv[0]) if i==5 else kv[0]):
                point(i,policy,key,8*sum(int(e["record_bytes"]) for e in group)/sum(int(e["n"]) for e in group))

    specs = [("file_bytes","Complete Zstandard frames","Bytes"),
             ("scalar_tree","Wrapped hybrid comparison","Bytes"),
             ("mass","Hybrid mass blocks and tags","Inner bytes"),
             ("category","Nonempty records by category at 1%","Record bits per particle"),
             ("multiplicity","Nonempty records by multiplicity at 1%","Record bits per particle"),
             ("escapes","Partial fields and whole-event fallbacks","Count"),
             ("error","Maximum verified relative cross error","Relative error (%)"),
             ("runtime","Wrapped benchmark medians","Seconds (log scale)"),
             ("selection","Default hybrid selections including empty events","Event count"),
             ("convex","Convex hybrid minus default hybrid","Byte difference")]
    for i,(stem,title,ylabel) in enumerate(specs,1):
        name = f"{i:02}_{stem}"
        rows = charts[i]
        save(fig/(name+".csv"),rows)
        canvas,ax = plt.subplots(figsize=(8.4,4.9),layout="constrained")
        ax.set_prop_cycle(color=["#086e74","#c35309","#4c62aa","#884379","#74881d","#48576a"])
        labels = list(dict.fromkeys(r["x"] for r in rows))
        series = list(dict.fromkeys(r["series"] for r in rows))
        bottom = [0]*len(labels)
        for j,key in enumerate(series):
            mapping = {r["x"]:r["y"] for r in rows if r["series"]==key}
            values = [mapping.get(k,0) for k in labels]
            if i in (3,9):
                ax.bar(range(len(labels)),values,bottom=bottom,label=key,width=.64)
                bottom = [a+b for a,b in zip(values,bottom)]
            elif i in (4,5,6,10):
                w = .84/len(series)
                ax.bar([k+(j-(len(series)-1)/2)*w for k in range(len(labels))],values,width=w,label=key)
            else:
                ax.plot(labels,values,label=key,marker=["o","s","^","D","x","+"][j],
                        linestyle="--" if j%2 else "-",linewidth=1.8)
        if i in (1,2,7,8):
            ax.set_xscale("log")
            ax.set_xticks(labels,[str(x) for x in labels])
        else:
            ax.set_xticks(range(len(labels)),labels,rotation=35 if i==4 else 0)
        if i in (7,8):
            ax.set_yscale("log")
        if i==10:
            ax.axhline(0,color=".3",lw=.8)
        ax.set(title=title,ylabel=ylabel,xlabel={4:"Category",5:"Particles per event"}.get(i,"Tolerance (%)"))
        ax.set_axisbelow(True)
        ax.grid(axis="y",alpha=.22)
        canvas.legend(*ax.get_legend_handles_labels(),loc="outside lower center",ncol=2,frameon=False,fontsize=9)
        for ext in ("png","svg"):
            canvas.savefig(fig/(name+"."+ext),dpi=165)
        svg = fig/(name+".svg")
        svg.write_text("\n".join(l.rstrip() for l in svg.read_text(encoding="utf8").splitlines())+"\n",encoding="utf8")
        plt.close(canvas)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path("results/e2_3_2"))
    plot(parser.parse_args().out)
