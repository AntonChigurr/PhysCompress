"""Generate readable tables in addition to machine-readable benchmark files."""
from .report import *
from .figures import label

def pct(n,d):
    return f"{100*(1-n/d):.2f}%"


def main():
    rows,details=run()
    pooled=[r for r in rows if r["run"]=="total"]
    def get(cat,key,g="total"):
        return next(x for x in rows if (x["run"],x["category"],x["job"])==(g,cat,key))
    best=min((r for r in pooled if r["category"]=="A"),key=lambda r:r["bytes"])
    mx=get("B","mx-1")
    lines=["# E3.3 measured tables","",
           "All totals use the registered 20,000 events. Positive savings mean the row uses fewer bytes than the reference. Best A is the smallest complete pooled lossless MW42 comparator. The two native ROOT units have a different granularity. Each BOA unit carries the checkpoint. PX5 and historical controls remain in the linked A3 tables.",""]
    for cat,title in zip("ABCD",["Lossless MW42","Strict at 1%","Before repair at 1%","Selected ROOT (two files)"]):
        lines.extend(["## "+title,"","Method | 283608 | 300487 | Pooled | Saving vs MXB1 | vs best A | Violating events",
                      "---|---:|---:|---:|---:|---:|---:"])
        rr=sorted([r for r in pooled if r["category"]==cat and r["tolerance"] in ("0","1")],key=lambda r:r["bytes"])
        for r in rr:
            sizes=[get(cat,r["job"],g)["bytes"] for g in GROUPS]
            lines.append(" | ".join([label(r)]+[f"{v:,}" for v in sizes]+[pct(r["bytes"],mx["bytes"]),pct(r["bytes"],best["bytes"]),str(r["violations"])]))
        lines.append("")
    lines.extend(["## Verified rate sweep","","Requested | Athena | SZ3 ABS | ZFP accuracy | QPET | MXB1","---|---:|---:|---:|---:|---:"])
    for tol in ("0.01","0.1","0.5","1","5"):
        rr=[get("B",k+"-"+tol) for k in MAIN]
        lines.append(tol+"% | "+" | ".join(f"{r['bytes']:,} ({r['max_pair_pct']:.7g}%)" for r in rr))
    lines.extend(["","Cells give complete bytes and observed maximum relative cross error. The frozen grid changes numerical settings as well as the certificate threshold. Points can be nonmonotone.",
                 "","## Timing and peak memory","","Timing columns are seconds. Native wall is the sum of measured preparation, candidate encode/decode and screen including local repair planning. Native memory is the enclosing paired process peak. Strict encode is the initial encoding stage. Repair is the separate final serialization, including any repeated numerical coding. Screening includes candidate decode, checks and local restoration. MXB1 internally verifies during encoding and independently redecodes during audit. RSS is the Linux process high water including warm-up, excluding child processes.","",
                  "Class | Method | Passes | Prep | Encode | Screen | Repair | Decode | Audit | Wall | MiB | events/s | objects/s",
                  "---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:"])
    for r in sorted(pooled,key=lambda r:(r["category"],r["bytes"])):
        if r["tolerance"] in ("1","0"):
            lines.append(" | ".join([r["category"],label(r),str(r["reps"])]+[f"{r[k]:.3f}" for k in ("prep","enc","screening","repair","dec","audit","wall","peak_MiB","events_s","objects_s")]))
    lines.extend(["","## Physical coverage and repair","","The exact column counts policy-fixed and restored objects or MXB1 escapes. Whole counts nonempty all-exact events. Pair maxima exclude unknown domains and references not resolved away from zero. Signed counts refer to passed certificates. Native rows include only successfully checked subsets in the certificate counts.","",
                  "Class | Method | Max pair % | Exact | Additional repairs | Whole | Signed | Masks | Domain failures | Unresolved | Cut changes",
                  "---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:"])
    for r in pooled:
        if r["tolerance"]=="1":
            lines.append(" | ".join([r["category"],label(r),f"{r['max_pair_pct']:.8g}"]+[str(r[k]) for k in ("exact_objects","repaired","whole","signed","masks","invalid_domain","unresolved","migrations")]))
    lines+=["","## Observed frontiers",""]
    for c in "ABCD":
        rr=[r for r in pooled if r["category"]==c and r["tolerance"] in ("1","0")]
        for k in ("wall","max_pair_pct"):
            lines.append("* "+c+" by bytes and "+k+" uses "+", ".join(label(r) for r in nondominated(rr,k))+".")
    lines+=["","The native frontier includes noncompliant results. Lossless byte-versus-error frontiers reduce to minimum size. Use the measured repetition counts before interpreting small time differences.",
            "","[Full precision per-run results](../results/e3_3/verification/measurements.csv) and [diagnostics](../results/e3_3/verification/diagnostics.json)."]
    Path("docs/E3_3_TABLES.md").write_text("\n".join(lines)+"\n")


if __name__=="__main__":
    main()
