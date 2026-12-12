"""Aggregate only completed streams. All paired units are events."""
from collections import Counter, defaultdict
import csv
import json
from fractions import Fraction
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from run import csv_write

root = Path("results/e2_2")
fig = root/"figures"
corpora = ("heldout","large")
methods = ("event-v2","scalar-hybrid","hybrid","hybrid-convex")
colors = ["#745096","#bf5700","#006e70","#3758a5"]
markers = dict(zip(("1/10000","1/1000","1/200","1/100","1/20"),("o","^","s","P","D")))
targets = (("1/100","event-v2"),("1/10000","scalar-hybrid"),("1/1000","scalar-hybrid"))


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def grouped(rows, *keys):
    groups = defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in keys)].append(r)
    return groups


def paired(events):
    table, modes = [], []
    for (tol,method),rows in grouped(events,"tolerance","method").items():
        for axis in ("all","category","n"):
            strata = {("all",):rows} if axis == "all" else grouped(rows,axis)
            for (value,), group in strata.items():
                key = dict(tolerance=tol,method=method,axis=axis,value=value)
                for mode,count in Counter(r["mode"] for r in group).items():
                    modes.append(dict(**key,mode=mode,count=count,fraction=count/len(group)))
                for control,col in zip(methods[:2],("bytes_vs_e10a","bytes_vs_scalar_hybrid")):
                    d = [int(r[col]) for r in group]
                    table.append(dict(**key,control=control,events=len(d),wins=sum(x<0 for x in d),
                                      ties=d.count(0),losses=sum(x>0 for x in d),median_delta=median(d),
                                      delta=sum(d),record_bytes=sum(int(r["record_bytes"]) for r in group)))
    return table,modes


def wrapped(rows):
    return {(r["tolerance"],r["method"][:-5]):r for r in rows if r["method"].endswith("+zstd")}


def solver_summary(folder, files):
    grouped_runs = defaultdict(list)
    hashes = {(r["tolerance"],r["method"]):r["sha256"] for r in read(folder/"summary.csv")}
    with (folder/"solver.jsonl").open() as f:
        for tol, rep, compact, method, event, status, cpu, size, kind, *digest in map(json.loads,f):
            policy = method if compact else method+"-literal"
            if (tol,policy) not in files:
                continue
            if digest:
                assert digest[0] == hashes[tol,policy]
            grouped_runs[tol,rep,policy,status].append((size,kind,cpu))
    results = []
    for (tol,rep,policy,status),items in grouped_runs.items():
        results.append(dict(tolerance=tol,rep=rep,method=policy,status=status,
                            events=len(items),record_bytes=sum(v[0] for v in items),
                            raw_records=sum(v[1]==0 for v in items),
                            raw_record_bytes=sum(v[0] for v in items if v[1]==0),
                            cpu_s=sum(v[2] for v in items)))
    csv_write(folder/"solver_summary.csv",results)


def endpoints(corpus,files):
    for tol,control in targets:
        x,y = files.get((tol,control)),files.get((tol,"hybrid"))
        status = "INCOMPLETE"
        a = b = savings = ""
        if x and y:
            a,b = int(x["actual_bytes"]),int(y["actual_bytes"])
            savings = 100*(a-b)/a
            if all(r["stable_bytes"]=="True" and int(r["repetitions"])==3 for r in (x,y)):
                status = "PASS" if 10*b<=9*a else "FAIL"
        yield dict(corpus=corpus,tolerance=tol,control=control,control_bytes=a,
                   hybrid_bytes=b,savings_pct=savings,status=status)


def draw(name,title,xlabel,ylabel,points,kind="line"):
    csv_write(fig/(name+".csv"),points)
    canvas,axes = plt.subplots(1,2,figsize=(12,5),layout="constrained")
    for ax,c in zip(axes,corpora):
        rows = [p for p in points if p["corpus"]==c]
        ax.set(title=c.capitalize(),xlabel=xlabel,ylabel=ylabel)
        ax.grid(axis="y",alpha=.22)
        ax.set_axisbelow(True)
        if not rows:
            ax.text(.5,.5,"Incomplete",ha="center")
            continue
        labels = list(dict.fromkeys(p["x"] for p in rows))
        bottom = [0]*len(labels)
        for i,((series,),group) in enumerate(grouped(rows,"series").items()):
            color = colors[i] if i<len(colors) else plt.cm.Set2(i/8)
            if series in methods:
                color = colors[methods.index(series)]
            if kind=="stack":
                lookup = {r["x"]:r["y"] for r in group}
                vals = [lookup.get(x,0) for x in labels]
                ax.bar(range(len(vals)),vals,bottom=bottom,label=series,color=color)
                bottom = [a+b for a,b in zip(bottom,vals)]
                ax.set_xticks(range(len(vals)),labels)
            elif kind=="scatter":
                for j,r in enumerate(group):
                    ax.scatter(r["x"],r["y"],marker=markers[r["tolerance"]],s=58,
                               label=series if j==0 else None,color=color)
                ax.set_xscale("log")
                ax.margins(.18)
            else:
                if kind=="category":
                    group.sort(key=lambda p:labels.index(p["x"]))
                else:
                    group.sort(key=lambda p:p["x"])
                convex = series=="hybrid-convex"
                ax.plot([p["x"] for p in group],[p["y"] for p in group],label=series,
                        marker=("x" if convex else "o") if kind!="cdf" else None,
                        linestyle="--" if convex else "-",linewidth=1 if convex else 2,
                        color=color,drawstyle="steps-post" if kind=="cdf" else "default")
        if kind=="category":
            ax.tick_params(axis="x",rotation=55,labelsize=8)
        if xlabel=="Tolerance (%)" and kind!="stack":
            ax.set_xscale("log")
            ax.set_xticks(sorted(set(labels)),[str(x) for x in sorted(set(labels))])
        if name[:2] in ("02","03","10"):
            ax.axhline(10,ls=":",color=".45")
        handles = ax.get_legend_handles_labels()[0]
        if kind=="scatter":
            handles = [Line2D([],[],color=h.get_facecolor()[0],label=h.get_label()) for h in handles]
            handles.extend(Line2D([],[],color=".25",linestyle="",marker=v,
                                  label=f"{100*float(Fraction(k)):g}%") for k,v in markers.items())
        ax.legend(handles=handles,fontsize=8,frameon=False,loc="upper center",
                  bbox_to_anchor=(.5,-(.52 if kind=="category" else .18)),ncol=3)
    canvas.suptitle(title,fontweight="bold")
    for ext in ("png","svg"):
        canvas.savefig(fig/(name+"."+ext),dpi=175)
    svg = fig/(name+".svg")
    lines = svg.read_text(encoding="utf-8").splitlines()
    svg.write_text("\n".join(line.rstrip() for line in lines)+"\n",encoding="utf-8")
    plt.close(canvas)


def main():
    fig.mkdir(exist_ok=True)
    decisions = []
    charts = defaultdict(list)
    dev = wrapped(read(Path("results/e2_1/summary.csv")))
    for corpus in corpora:
        folder = root/corpus
        files = wrapped(read(folder/"summary.csv")) if (folder/"summary.csv").exists() else {}
        decisions.extend(endpoints(corpus,files))
        if not files:
            continue
        solver_summary(folder,files)
        events = read(folder/"events.csv")
        pairs,modes = paired(events)
        csv_write(folder/"paired.csv",pairs)
        csv_write(folder/"modes.csv",modes)

        def point(num,series,x,y,tol):
            charts[num].append(dict(corpus=corpus,series=series,x=x,y=y,tolerance=tol))

        for (tol,method),r in sorted(files.items(),key=lambda item:float(item[1]["percent"])):
            if method not in methods:
                continue
            pct = float(r["percent"])
            point(1,method,pct,int(r["actual_bytes"]),tol)
            if method!="event-v2":
                point(2,method,pct,float(r["percent_saved_vs_e10a"]),tol)
                point(8,method,float(r["encode_particles_s"]),float(r["percent_saved_vs_e10a"]),tol)
            if method.startswith("hybrid"):
                point(3,method,pct,float(r["percent_saved_vs_scalar_hybrid"]),tol)
            if method=="hybrid":
                for key in ("tree","shared","widths","scales","escape","raw"):
                    point(9,key,pct,int(r[key]),tol)
                for sample,source in (("development",dev),(corpus,files)):
                    for control in methods[:2]:
                        a = int(source[tol,control]["actual_bytes"])
                        b = int(source[tol,"hybrid"]["actual_bytes"])
                        point(10,sample+" vs "+control,pct,100*(a-b)/a,tol)
        for (tol,method),group in grouped(events,"tolerance","method").items():
            if method not in methods:
                continue
            if method=="hybrid":
                pct = float(group[0]["percent"])
                for mode,count in Counter(r["mode"] for r in group).items():
                    point(6,mode,pct,count,tol)
                errors = sorted(float(Fraction(r["exact_error"])/Fraction(tol)) for r in group)
                for j,x in enumerate(errors,1):
                    point(7,str(pct)+"%",x,j/len(errors),tol)
            if tol=="1/100":
                for axis in ("n","category"):
                    for (v,),part in grouped(group,axis).items():
                        bpp = 8*sum(int(r["record_bytes"]) for r in part)/sum(int(r["n"]) for r in part)
                        point(4 if axis=="n" else 5,method,int(v) if axis=="n" else v,bpp,tol)
    csv_write(root/"endpoints.csv",decisions)
    t = "Tolerance (%)"
    specs = [
        ("01_bytes","Complete Zstandard streams",t,"Bytes"),
        ("02_control","Wrapped savings against event-v2",t,"Savings (%)"),
        ("03_scalar","Wrapped savings against scalar hybrid",t,"Savings (%)"),
        ("04_multiplicity","Bare records at 1%","Particles per event","Bits per particle"),
        ("05_category","Bare records at 1%","Category","Bits per particle","category"),
        ("06_selection","Compact hybrid selections",t,"Events","stack"),
        ("07_error","Compact hybrid event maxima","Maximum pair error / tolerance","Cumulative event fraction","cdf"),
        ("08_speed","Wrapped savings against event-v2 by benchmark throughput","Particles/s (allocated candidate time)","Savings (%)","scatter"),
        ("09_metadata","Compact hybrid metadata and lossless payloads",t,"Inner bytes","stack"),
        ("10_development","Compact hybrid wrapped savings by sample",t,"Savings (%)")]
    for i,spec in enumerate(specs,1):
        draw(*spec[:4],charts[i],*spec[4:])


if __name__=="__main__":
    main()
