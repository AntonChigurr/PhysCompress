from pathlib import Path
import json,gzip,hashlib
from physcompress.atlas.windows42 import canonical,sha

out=Path("studio/resources")
registry={}
for path in ["e2_4_2_b","e2_4_2_bounded","e2_4_2_a"]:
    src=Path("results")/path/"manifests"
    policies=json.loads((src/("policies.json" if path=="e2_4_2_a" else "plan.json")).read_bytes())
    for p in policies if isinstance(policies,list) else policies["policies"]:
        x=p["policy"]
        if path=="e2_4_2_a" and not x["id"].startswith("d661"):
            continue
        assert p["digest"]==sha(canonical(x))
        registry[x["source"]]=p
(out/"policies.json").write_bytes(canonical(registry))
index={}
for rec,path in [(80000,"tmp/scale/80000.json"),(80001,"tmp/b/record.json")]:
    data=json.loads(Path(path).read_bytes())
    for g in data["metadata"]["_file_indices"]:
        for r in g["files"]:
            index[r["file_id"]]=[rec,r["key"],r["size"],r["checksum"],r["uri"]]
(out/"catalog.gz").write_bytes(gzip.compress(canonical(index),mtime=0))
print(len(index),len(registry))
