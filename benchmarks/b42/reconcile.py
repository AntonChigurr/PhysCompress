"""Post-run reconciliation. Pass --local to rehash all locally retained output streams."""
from .report import *
import sys


def reconcile(local=False):
    if local:
        from .execute import verify,ART
        check(digest((M/"plan.json").read_bytes())=="e33ea0b3b3f83ff20ae46ea3dbfc805d7477766937ec6077ac2d0babb98988d4","plan")
    ledger={}
    for i in range(200):
        rec=record(i)
        for suffix in [""]+(["-t"+str(n) for n in range(4)] if i in PLAN["timing"] else []):
            r=record(i,suffix)
            if local:
                verify(r,PLAN["windows"][i],ART/suffix)
            check(r["input"]==rec["input"],"changed source")
            for k,v in r["methods"].items():
                check(v["sha"]==rec["methods"][k]["sha"] and v["bytes"]>0,"repeat")
            p=B/(str(i).zfill(3)+suffix+".json.gz")
            ledger[p.name]=digest(p.read_bytes())
        m=rec["methods"]
        s=m["strict"]["stats"]
        check(s["canonical"]+s["escaped"]==s["objects"]==rec["objects"],"object accounting")
        for k in C:
            v=m[k]["stats"]
            check(v["events"]==1000 and v["objects"]==s["objects"] and
                sum(v.get(j,0) for j in ("SS","SE","EE"))==s["pairs"] and
                sum(v.get(j,0) for j in ("causal","signed_enum","signed_reserve","signed_exact"))==1000 and
                not v.get("violations") and not v.get("zero_violations"),"coverage")
        for k in D:
            check(m[k]["max_errors"]["mass"]==0,"mass")
            check(all(sum(d.values())==1000 for d in m[k]["transitions"].values()),"decisions")
    target=V/"ledger.json"
    if local:
        atomic(target,ledger)
    check(load(target)==ledger,"completion hashes")
    print(len(ledger),"verified completion records")


if __name__=="__main__":
    reconcile("--local" in sys.argv)
