"""Reconcile all frozen B42 z19 source words against their original input hashes."""
from pathlib import Path
import json,hashlib,csv
from studio.accounting import serialize,accounting
from benchmarks.b42.report import record,PLAN,ALL
from benchmarks.e33.codec import decode,fields
from physcompress.atlas.windows42 import canonical,sha,check


def recover(folder):
    out=Path("results/e4/accounting")
    records=[]
    for i,w in enumerate(PLAN["windows"]):
        row=record(i)
        blob=(folder/sha(canonical(w))/"z19.mw").read_bytes()
        check(sha(blob)==row["methods"]["z19"]["sha"],"z19 digest")
        events,_=decode(blob)
        side,groups=fields(events)
        check(sha(side+b"".join(g.tobytes() for g in groups))==row["input"],"input digest")
        native,raw=serialize(events,w)
        records.append(dict(index=i,native_bytes=native,raw_bytes=len(raw),raw_sha=sha(raw),
            met_bytes=sum(len(e.auxiliary) for e in events),**{k:row["methods"][k]["bytes"] for k in ALL}))
    with (out/"windows.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    sums={k:sum(x[k] for x in records) for k in records[0] if k not in ("raw_sha","index")}
    cost=json.loads(Path("results/e2_4_2_b/statistics/resources.json").read_bytes())
    report=dict(sums,**{"historical_transfer":sum(cost[k]["local"] for k in ("blind","execution"))})
    report.update(accounting(sum(x["size"] for x in PLAN["files"]),sums["native_bytes"],sums["raw_bytes"],sums["strict"]))
    (out/"summary.json").write_text(json.dumps(report,indent=2))
    print(report)


if __name__=="__main__":
    import sys
    recover(Path(sys.argv[1]))
