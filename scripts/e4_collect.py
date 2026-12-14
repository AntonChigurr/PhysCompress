"""Publish measured summaries without retaining personal paths or source contents."""
import sys,json,shutil,hashlib
from pathlib import Path

profile=Path(sys.argv[1])
out=Path("results/e4")
p=profile/"acceptance"
records=json.loads((p/"results.json").read_bytes())
assert int((p/"passed").read_text())==len(records)==33
screens=list((p/"screens").glob("*.png"))
assert len(screens)==10
for f in screens:
    shutil.copy(f,out/"screenshots"/f.name)
rows=[]
batch=[]
for j in records:
    r=j["req"]
    row=dict(operation=r["mode"],state=j["state"],source=Path(r["source"]).name,
             method=r["method"],seconds=j.get("elapsed"),status=j.get("status"))
    if j.get("error"):
        row["error"]=j["error"].splitlines()[-1]
    if "measurement" in j:
        v=j["measurement"]
        for k in ("source_bytes","raw_bytes","native_bytes","complete_bytes","events","objects","pairs","physical",
                  "peak_MiB","elapsed_s","verify_s","encode_s","reduction_pct","resumed","source_hash","artifact_sha256"):
            row[k]=v.get(k)
        if r["all"] and Path(r["artifact"]).parent.name=="output":
            batch.append(row)
    if j.get("readback"):
        row.update(j["readback"])
    if "benchmark" in j:
        (out/"benchmarks/demo.json").write_text(json.dumps(j["benchmark"],indent=2))
    rows.append(row)
assert len(batch)==4 and len({x["source_hash"] for x in batch})==4
for x in batch:
    decode,verify=[r for r in rows if r.get("artifact_sha256")==x["artifact_sha256"] and r["operation"] in ("decode","external")][-2:]
    assert decode["events"]==verify["events"]==x["events"]
    x.update(decode_s=decode["elapsed_s"],audit_s=verify["elapsed_s"])
(out/"logs/packaged.json").write_text(json.dumps(rows,indent=2))
(out/"benchmarks/batch.json").write_text(json.dumps(batch,indent=2))
for x in batch:
    print(x["source"],x["events"],x["source_bytes"],x["complete_bytes"],round(x["elapsed_s"],2),round(x["decode_s"],2),round(x["peak_MiB"],2))
print({k:sum(x[k] for x in batch) for k in ("source_bytes","native_bytes","raw_bytes","complete_bytes","events","objects","elapsed_s","decode_s","audit_s")})
print("peak",max(x.get("peak_MiB") or 0 for x in rows))
