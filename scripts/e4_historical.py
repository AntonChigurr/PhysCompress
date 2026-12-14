"""Read local historical fixtures with the packaged Windows worker."""
from pathlib import Path
import tempfile,json,subprocess,time,hashlib,os
from dataclasses import asdict
from studio.models import Scope

exe=Path("dist/release-rc1/PhysCompressStudio/PhysCompressStudio.exe").resolve()
samples=[Path("tmp/b/combined-1-strict.mxb")]
folder=next(Path("tmp/b42/outputs").glob("*/strict.mw")).parent
samples.extend(folder/(k+".mw") for k in ("strict","lossless","native","columns","shuffle","px_fast"))
samples.extend(p for p in Path("tmp").rglob("*.pcs") if "e4" not in p.parts)
evidence=[]
for path in samples:
    with tempfile.TemporaryDirectory() as tmp:
        base=Path(tmp)
        req=dict(mode="decode",scope=asdict(Scope()),memory=1536,threads=1,workers=1,
                 source="",artifact=str(path.resolve()),temp=tmp,window=1000)
        (base/"job").write_text(json.dumps(req))
        t=time.perf_counter()
        p=subprocess.run([exe,"--worker",tmp],timeout=120,creationflags=subprocess.CREATE_NO_WINDOW)
        row=dict(name=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                 seconds=time.perf_counter()-t,code=p.returncode)
        if p.returncode:
            row["error"]=(base/"error").read_text().splitlines()[-1]
        else:
            r=json.loads((base/"result").read_bytes())
            row.update(events=r["events"],objects=r["objects"],format=r["format"])
        evidence.append(row)
        print(row["name"],row.get("error","pass"),flush=True)
Path("results/e4/verification/historical.json").write_text(json.dumps(evidence,indent=2))
