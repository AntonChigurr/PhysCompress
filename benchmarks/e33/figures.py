"""Plots and per-panel source tables. No modelled competitor points."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from .report import *

F=OUT/"figures"
C=dict(A="#216351",B="#244d82",C="#a45226",D="#6a4983")
LABEL=dict(mx="MXB1",athena="Athena",sz="SZ3 ABS",szRel="SZ3 REL",qpet="QPET",zfp="ZFP accuracy",
           zfpRate="ZFP rate",zfpPrecision="ZFP precision",boa="BOA",zfpExact="ZFP reversible")
plt.rcParams.update({"svg.hashsalt":"e33","svg.fonttype":"none","font.size":10,
                     "axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False})


def export(fig,name,title,rows,subtitle):
    fig.suptitle(title,weight="bold",fontsize=15)
    fig.supxlabel(subtitle,fontsize=9,color="#445362")
    write(F/(name+".csv"),rows)
    fig.savefig(F/(name+".png"),dpi=165)
    fig.savefig(F/(name+".svg"),metadata={"Date":None})
    svg=F/(name+".svg")
    svg.write_bytes(b"\n".join(x.rstrip() for x in svg.read_bytes().splitlines())+b"\n")
    plt.close(fig)


def label(r):
    k=r["method"]
    return LABEL.get(k,k.replace("-"," / "))


def bars(name,title,rows,key,axis,subtitle,log=False):
    rows=sorted(rows,key=lambda r:r[key])
    fig,ax=plt.subplots(figsize=(9,2.4+.33*len(rows)),layout="constrained")
    data=[r[key] for r in rows]
    ax.barh(range(len(data)),data,color=[C[r["category"]] for r in rows],height=.64)
    ax.set_yticks(range(len(rows)),[label(r) for r in rows])
    ax.invert_yaxis()
    ax.set_xlabel(axis)
    if log:
        ax.set_xscale("log")
        ax.set_xlim(min(data)*.6,max(data)*4)
    else:
        ax.set_xlim(0,max(data)*1.23)
    for i,x in enumerate(data):
        ax.annotate(f"{x:,.0f}" if x>=100 else f"{x:.3g}",(x,i),xytext=(6,0),textcoords="offset points",va="center",fontsize=9)
    export(fig,name,title,rows,subtitle)


def main():
    records,extra=run()
    pooled=[r for r in records if r["run"]=="total"]
    losses=[r for r in pooled if r["category"]=="A"]
    strict=[r for r in pooled if r["category"]=="B" and r["tolerance"]=="1"]
    basic=[r for r in strict if r["method"] in MAIN]
    chosen=[min(losses,key=lambda x:x["bytes"])]+basic
    native=[r for r in pooled if r["category"]=="C" and r["tolerance"]=="1"]
    fmt=[r for r in pooled if r["category"]=="D"]
    desc="20 windows across two runs   /   1% physical contract   /   exact storage in green"
    bars("01-storage","Selected-record storage",chosen+fmt,"bytes","Bytes including headers",
         "Purple uses two ROOT files. Green and blue use twenty MW42 files.")
    bars("02-lossless","Lossless selected records",losses,"bytes","Complete bytes, logarithmic scale",
         "Every source word checked. Each BOA file includes the archived checkpoint.",True)
    bars("03-strict","Verified physical compression",strict,"bytes","Complete bytes",
         "Repaired candidates at 1% with exact masses and MET. Secondary ZFP and SZ modes have one pass.")
    bars("04-native","Before physical repair",native,"violations","Events failing the common contract",
         "These failures concern the 1% physical contract. Native numerical guarantees differ.")
    curves=[r for r in pooled if r["category"]=="B" and r["method"] in MAIN]
    for name,key,title,xl in [("05-tolerance","tolerance","Storage across registered tolerance settings","Requested physical tolerance (%)"),
                               ("06-distortion","max_pair_pct","Storage and realized distortion","Maximum observed relative pair cross-term error (%)")]:
        fig,ax=plt.subplots(figsize=(9,5),layout="constrained")
        for k in MAIN:
            rr=sorted([r for r in curves if r["method"]==k],key=lambda x:float(x[key]))
            ax.plot([float(x[key]) for x in rr],[x["bytes"]/1e6 for x in rr],marker="o",
                    ls="-" if key=="tolerance" else "none",label=LABEL[k])
        ax.set_xscale("log")
        ax.set_xlabel(xl)
        ax.set_ylabel("Complete MB")
        ax.legend(frameon=False,ncol=3)
        ax.grid(alpha=.2)
        export(fig,name,title,curves,"Exact escapes included. Points represent distinct settings, without population inference.")
    for k in ("enc","dec"):
        for r in chosen:
            r[k+"_rate"]=20000/r[k]
    bars("07-encoding","Candidate encoding throughput",chosen,"enc_rate","Events/s, logarithmic scale",
         "MXB1 includes internal checks. Competitor screens and repairs are timed separately.",True)
    bars("08-decoding","Complete decoding throughput",chosen,"dec_rate","Events/s, logarithmic scale",
         "Standalone decode including unpacking. Final audit is separate.",True)
    bars("09-audit","Independent verification",basic,"audit","Seconds for 20,000 events",
         "Includes observable diagnostics. MXB1 also redecodes and runs a native comparison.")
    bars("10-wall","Complete verified runtime",chosen,"wall","Median seconds, logarithmic scale",desc,True)
    bars("11-peak","Process memory high-water marks",chosen,"peak_MiB","Peak MiB",
         "Per process including warm-up. Excludes the persistent MXB1 child.")
    for r in basic:
        r["exact_pct"]=100*r["exact_objects"]/135611
        r["whole_pct"]=100*r["whole"]/19116
    def paired(name,title,rows,keys,names,xlabel,subtitle):
        fig,ax=plt.subplots(figsize=(9,5),layout="constrained")
        for j,k in enumerate(keys):
            ax.barh([i+(j-.5)*.33 for i in range(len(rows))],[r[k] for r in rows],height=.31,
                    label=names[j],color=["#24577b","#c67930"][j])
        ax.set_yticks(range(len(rows)),list(map(label,rows)))
        ax.set_xlabel(xlabel)
        ax.legend(frameon=False,loc="upper center",bbox_to_anchor=(.5,1.12),ncol=2)
        export(fig,name,title,rows,subtitle)
    paired("12-repair","Exact preservation and fallback",basic,["exact_pct","whole_pct"],
           ["Objects stored exactly","Nonempty whole events"],"Percent","Includes required exact signed jets.")
    for r in chosen:
        for g in GROUPS[:2]:
            r[g]=next(x["bytes"] for x in records if x["run"]==g and x["job"]==r["job"] and x["category"]==r["category"])
    paired("13-source","Storage by source run",chosen,GROUPS[:2],["2015 / 283608","2016 / 300487"],"Bytes","10,000 events per run.")
    pool=losses+basic
    fig,ax=plt.subplots(figsize=(9,5),layout="constrained")
    for cat,txt in [("A","Lossless"),("B","Verified at 1%")]:
        rr=[r for r in pool if r["category"]==cat]
        ax.scatter([r["wall"] for r in rr],[r["bytes"]/1e6 for r in rr],color=C[cat],label=txt)
    front=sorted(nondominated(pool,"wall"),key=lambda x:x["wall"])
    ax.step([x["wall"] for x in front],[x["bytes"]/1e6 for x in front],where="post",color="#c67930",label="Observed frontier")
    ax.set(xscale="log",yscale="log",xlabel="Verified seconds (log)",ylabel="Complete MB (log)")
    ax.legend(frameon=False)
    for r in pool:
        r["frontier"]=r in front
    export(fig,"14-pareto","Storage and verified time",pool,"Three-pass configurations only. Equal size and time do not imply equal fidelity.")
    bars("15-observables","Observed selection changes",basic,"migrations","Cut decisions moving in or out",
         "Sum across four registered selections. A single event may contribute more than once.")
    fig,ax=plt.subplots(figsize=(9,5),layout="constrained")
    left=[0]*len(chosen)
    for k,c in zip(["combined","numeric","side_mass_fixed","patch","lengths","frame"],
                   ["#216351","#244d82","#61a89c","#c67930","#ac8270","#432741"]):
        values=[]
        for r in chosen:
            r[k]=extra["total/"+r["category"]+"/"+r["job"]]["parts"].get(k,0)
            values.append(r[k])
        ax.barh(range(len(chosen)),values,left=left,label=k,color=c)
        left=[x+y for x,y in zip(left,values)]
    ax.set_yticks(range(len(chosen)),list(map(label,chosen)))
    ax.set_xlabel("Bytes")
    ax.legend(ncol=3,frameon=False,loc="upper center",bbox_to_anchor=(.5,1.2))
    export(fig,"16-accounting","Complete file composition",chosen,
           "MXB1 numeric segment includes all internally compressed side information.")


if __name__=="__main__":
    main()
