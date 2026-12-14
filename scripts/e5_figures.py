"""Generate camera-ready plots from archived data. No simulated data points."""
from pathlib import Path
import json,csv,os
os.environ["SOURCE_DATE_EPOCH"]="1797206400"
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.ticker import MaxNLocator

F=Path("paper/figures")
B=Path("results/e2_4_2_b")
E=Path("results/e3_3")
teal,navy,orange,plum="#007465","#173455","#b3431d","#774e91"
colors=[teal,orange,navy,plum,"#526e28"]
names=dict(strict="MXB1",mx="MXB1",px_fast="PX5",native="Rows",columns="Columns",shuffle="Shuffle",
           lossless="Matched",z19="Shuffle 19",athena="Athena",szRel="SZ3 rel.",zfp="ZFP",qpet="QPET",sz="SZ3 abs.")
plt.rcParams.update({"font.size":9,"axes.labelcolor":navy,"text.color":navy,"axes.spines.top":False,
    "axes.spines.right":False,"pdf.fonttype":42,"svg.hashsalt":"PhysCompress-1","axes.edgecolor":"#8496a2",
    "axes.axisbelow":True,"grid.alpha":.19,"axes.grid":True,"grid.color":navy,"axes.grid.axis":"y",
    "legend.frameon":False,"legend.fontsize":8,"font.family":"DejaVu Sans"})


def rows(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def plot(h=2.6):
    return plt.subplots(figsize=(6.3,h),layout="constrained")


def save(name,data):
    with (F/(name+".csv")).open("w",newline="") as f:
        w=csv.DictWriter(f,list(data[0]))
        w.writeheader()
        w.writerows(data)
    for ext in ("pdf","png","svg"):
        p=F/(name+"."+ext)
        plt.savefig(p,dpi=450,bbox_inches="tight",pad_inches=.04)
        if ext=="svg":
            p.write_text("".join(x.rstrip()+"\n" for x in p.read_text().splitlines()))
    plt.close()


def diagram(name,steps):
    fig,ax=plot(1.68)
    ax.set(xlim=(0,6),ylim=(0,2))
    ax.axis("off")
    for j,(head,text) in enumerate(steps):
        x,y=((j if j<3 else 5-j)*2+.95,1.54 if j<3 else .46)
        c=teal if j in (0,5) else navy
        ax.add_patch(FancyBboxPatch((x-.88,y-.37),1.76,.74,boxstyle="round,pad=0.022,rounding_size=0.07",
                    facecolor="#f2f7f8",edgecolor=c,lw=.9))
        ax.text(x,y+.17,head,ha="center",va="center",weight="bold",color=c,fontsize=8.7)
        ax.text(x,y-.105,text,ha="center",va="center",fontsize=8)
        if j!=5:
            dx,dy=(0,-.39) if j==2 else ((.89,0) if j<3 else (-.89,0))
            ax.annotate("",xy=(x+dx*1.25,y+dy*1.78),xytext=(x+dx,y+dy),
                arrowprops=dict(arrowstyle="-|>",color=teal,shrinkA=0,shrinkB=0))
    save(name,[dict(step=i+1,title=t,detail=x) for i,(t,x) in enumerate(steps)])


def main():
    F.mkdir(exist_ok=True)
    diagram("architecture",[("1   Select","IDs, groups, MET\nFloat32 source words"),("2   Map","Positive light cone\nSigned words bypass"),
        ("3   Encode","PX5 candidates\nExact escape stream"),("4   Frame","MI42 within MW42\nPolicy and checksum"),
        ("5   Decode","Read actual bytes\nRestore ordinal order"),("6   Audit","Compare to source\nPublish only on pass")])
    diagram("certificate",[("1   Align","Identity, mass words\nBound source policy"),("2   Canonical","Exact rational checks\nCoordinate caps"),
        ("3   Export","Interval arithmetic\nOriginal versus decoded"),("4   Pair checks","Active, mixed and\nexact endpoints"),
        ("5   All subsets","Causal sum or signed\nproof by case"),("6   Decide","Accept or retry with\nmore exact information")])
    numbers=json.loads(Path("paper/supplementary/audit.json").read_bytes())["measurements"]
    for name,keys in [("complete",sorted([k for k in names if k in numbers],key=numbers.get,reverse=True)),
                      ("raw",["strict","raw_bytes"])]:
        fig,ax=plot(3.1 if name=="complete" else 1.35)
        data=[dict(method=names.get(k,"Raw selection"),bytes=numbers[k]) for k in keys]
        bars=ax.barh([x["method"] for x in data],[x["bytes"]/1e6 for x in data],
            color=[teal if k=="strict" else orange if k=="athena" else navy for k in keys],height=.67)
        ax.bar_label(bars,fmt="%.3f",padding=3,fontsize=8)
        ax.set(xlabel="Complete size (decimal MB)",xlim=(0,1.17*max(numbers[k] for k in keys)/1e6))
        ax.grid(False)
        save(name,data)
    rate=rows(E/"figures/05-tolerance.csv")
    fig,ax=plot()
    series={}
    for j,k in enumerate(["mx","athena","sz","zfp","qpet"]):
        r=sorted([x for x in rate if x["method"]==k],key=lambda x:float(x["tolerance"]))
        series[k]=np.array([int(x["bytes"]) for x in r])
        ax.plot([float(x["max_pair_pct"]) for x in r],series[k]/1e6,marker="os^Dv"[j],label=names[k],color=colors[j],lw=1.3,ms=4)
    ax.set(xscale="log",xlabel="Observed maximum relative pair error (%)",ylabel="Complete size (MB)")
    ax.legend(ncols=3)
    save("rate",rate)
    fig,ax=plot(1.9)
    ys=100*(1-series["mx"]/series["athena"])
    labels=["0.01","0.1","0.5","1","5"]
    bars=ax.bar(labels,ys,color=[teal if y>=0 else orange for y in ys],width=.58)
    ax.axhline(0,color=navy,lw=.8)
    ax.bar_label(bars,fmt="%+.2f",padding=2,fontsize=8)
    ax.margins(y=.22)
    ax.set(xlabel="Requested tolerance (%)",ylabel="Saving vs Athena (%)")
    save("athena",[dict(request=t,saving=y) for t,y in zip(labels,ys)])
    blocks=rows(B/"statistics/cluster.csv")
    for k,name in [("saving","blocks"),("reduction","fallback")]:
        fig,ax=plot(2.1)
        for j,yr in enumerate(("2015","2016")):
            x=np.arange(20)+20*j
            ax.scatter(x+1,[100*float(blocks[i][k]) for i in x],s=22,c=colors[j],marker="os"[j],label=yr)
        ax.set(xlabel="Chronological block rank within the pooled sample",ylabel="Saving (%)" if k=="saving" else "Reduction (%)")
        ax.legend(ncols=2,loc="lower left" if k=="reduction" else "upper left")
        ax.set_xticks([1,5,10,15,20,25,30,35,40])
        save(name,blocks)
    draws=rows(B/"figures/05_bootstrap.csv")
    fig,axes=plt.subplots(1,2,figsize=(6.3,2.15),layout="constrained")
    for ax,k,title in zip(axes,("saving","reduction"),("Storage saving (%)","Fallback reduction (%)")):
        x=np.array([float(r[k])*100 for r in draws])
        ax.hist(x,bins=38,color=navy)
        q=sorted(x)[249]
        ax.axvline(q,color=orange,lw=1.7)
        ax.set(xlabel=title,ylabel="Draws")
        ax.text(.98,.95,f"Lower {q:.3f}%",ha="right",va="top",transform=ax.transAxes,color=orange,backgroundcolor="white")
        ax.xaxis.set_major_locator(MaxNLocator(5))
    save("bootstrap",draws)
    data=[x for x in rows(B/"verification/observables.csv") if x["observable"]=="pair" and x["quantity"]=="absolute" and x["method"] in ("strict","athena","zfp","szRel")]
    fig,ax=plot(2.35)
    for j,r in enumerate(data):
        x=np.arange(-16,3)
        counts=np.array([int(r["le1e"+str(i)]) for i in x])
        ax.plot(x,np.where(counts>0,counts,np.nan),marker="os^D"[j],ms=4,lw=1.2,label=names[r["method"]],color=colors[j])
    ax.set(yscale="log",xlabel="Upper bin edge for nonzero absolute pair-mass error (log10 GeV)",ylabel="Pairs")
    ax.legend(ncols=2,loc="upper left")
    save("errors",data)
    data=[x for x in rows(B/"verification/selection.csv") if x["method"] in ("strict","athena","zfp","szRel")]
    fig,ax=plot(2.2)
    for j,k in enumerate(("strict","athena","szRel","zfp")):
        ys=[int(r["entered"])+int(r["left"]) for r in data if r["method"]==k]
        bars=ax.bar(np.arange(4)+(j-1.5)*.19,ys,.18,color=colors[j],label=names[k])
        ax.bar_label(bars,fontsize=7)
    ax.set_xticks(np.arange(4),["pT","|eta|","Delta R","Pair mass"])
    ax.set(ylabel="Changed decisions",ylim=(0,205))
    ax.legend(ncols=2)
    save("selection",data)
    perf=rows(B/"statistics/performance.csv")
    data=[r for r in perf if r["method"] in ("strict","athena","szRel","zfp")]
    fig,ax=plot(2.25)
    left=np.zeros(4)
    for j,k in enumerate(("candidate_encode","screening","repair","decode","final_audit")):
        vals=np.array([float(r[k]) for r in data])
        ax.barh([names[r["method"]] for r in data],vals,left=left,label=k.replace("_"," "),color=colors[j])
        left+=vals
    ax.set_xlabel("Accumulated stage time (worker s)")
    ax.legend(loc="lower center",bbox_to_anchor=(.5,1),ncols=5,columnspacing=.8)
    save("runtime",data)
    data=rows(B/"figures/16_pareto.csv")
    fig,ax=plot(2.65)
    for j,keys in enumerate((("strict","athena","zfp","szRel"),("z19","native","columns","shuffle","lossless"),("px_fast",))):
        for i,k in enumerate(keys):
            r=next(x for x in data if x["method"]==k)
            x,y=float(r["seconds"]),float(r["MB"])
            ax.scatter(x,y,marker="os^"[j],color=colors[j],s=46 if r["frontier"]=="True" else 19,label=["Strict","Exact","Legacy"][j] if i==0 else None)
            offsets={"strict":(-39,0),"athena":(6,-10),"zfp":(-27,-2),"szRel":(5,6),"shuffle":(4,-8),"lossless":(-44,-2),"native":(-10,6)}
            ax.annotate(names[k],(x,y),xytext=offsets.get(k,(5,1)),textcoords="offset points",fontsize=8)
    ax.set(xscale="log",xlabel="Verified method time (worker s, log scale)",ylabel="Complete size (MB)",xlim=(14,5700),ylim=(23,36))
    ax.legend(loc="lower left",ncols=2)
    save("pareto",data)


if __name__=="__main__":
    main()
