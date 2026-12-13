"""Freeze paired inference, coarsening and stronger-control comparisons."""
from benchmarks.scale.design import METHODS,rank,analyse
from collections import defaultdict
from fractions import Fraction
from random import Random

SECOND=("z19","athena","szRel","zfp")
ALL=METHODS+SECOND
LABELS=("saving","reduction",*SECOND,"external")


def vector(r):
    m=r["methods"]
    return [*(m[k]["bytes"] for k in ALL),m["px_fast"]["fallback"],m["strict"]["fallback"]]


def metrics(t):
    def saving(x):
        return 1-Fraction(t[1],x)
    return [saving(min(t[2:6])),1-Fraction(t[-1],t[-2]) if t[-2] else None,
            *map(saving,t[6:10]),saving(min(t[7:10]))]


def total(rows):
    return list(map(sum,zip(*rows,strict=True)))


def paired(records,width=1):
    strata=defaultdict(lambda:defaultdict(list))
    for r in records:
        w=r["window"]
        strata[w["stratum"]][w["cluster"]].append(vector(r))
    groups=[]
    for y,d in sorted(strata.items()):
        cluster=[total(d[k]) for k in sorted(d)]
        groups.append([total(cluster[i:i+width]) for i in range(0,len(d),width)])
    rng=Random(rank("bootstrap"))
    sims=[metrics(total([rng.choice(g) for g in groups for _ in g])) for _ in range(10000)]
    lo=[None if None in col else sorted(col)[249] for col in zip(*sims)]
    def cast(row):
        return [None if v is None else float(v) for v in row]
    result=dict(lower=cast(lo),estimate=cast(metrics(total(sum(groups,[])))),labels=LABELS)
    if width==1:
        ref=analyse([dict(window=r["window"],sizes={k:r["methods"][k]["bytes"] for k in METHODS},
                          old=vector(r)[-2],new=vector(r)[-1]) for r in records],[r["window"] for r in records])
        if ref["lower"]!=result["lower"][:2] or ref["observed"]!=result["estimate"][:2]:
            raise ValueError("historical analysis mismatch")
        result["primary"]=ref
    return result,[cast(row) for row in sims]

