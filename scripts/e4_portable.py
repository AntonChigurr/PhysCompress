"""Extract the packaged ZIP in a new location and audit a real strict window."""
from pathlib import Path
from dataclasses import asdict
import json,subprocess,tempfile,zipfile,time,os,hashlib
from studio.models import Scope

source=next(Path("tmp/e4").glob("*.root")).resolve()
with tempfile.TemporaryDirectory(dir=Path("tmp/e4").resolve()) as d:
    folder=Path(d)
    archive=next(Path("dist/release-rc1").glob("*.zip"))
    registry=json.loads(Path("results/e4/packaging/artifacts.json").read_bytes())
    with archive.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=registry[1]["sha256"]:
            raise ValueError("ZIP digest")
    with zipfile.ZipFile(archive) as z:
        z.extractall(folder)
    exe=folder/"PhysCompressStudio/PhysCompressStudio.exe"
    req=dict(scope=asdict(Scope(count=1000)),memory=1536,workers=1,threads=4,window=1000,
        source=str(source),artifact=str(folder/"sample.mw"),method="strict",reserve=12,temp=d)
    results=[]
    env=dict(os.environ,PYTHONPATH="",PATH=os.environ["SystemRoot"]+"\\System32")
    for mode in ("inspect","compress","decode","external"):
        (folder/"job").write_text(json.dumps(dict(req,mode=mode)))
        t=time.perf_counter()
        proc=subprocess.run([exe,"--worker",d],env=env,timeout=600,creationflags=subprocess.CREATE_NO_WINDOW)
        if proc.returncode:
            raise ValueError((folder/"error").read_text())
        v=json.loads((folder/"result").read_bytes())
        row={k:v[k] for k in ("sha256","entries","producer","policy","uuid","source_bytes","source_hash",
            "events","objects","pairs","physical","status","artifact_sha256","coverage","raw_bytes","native_bytes",
            "complete_bytes","elapsed_s","peak_MiB","encode_s","verify_s") if k in v}
        row.update(mode=mode,wall=time.perf_counter()-t)
        print(mode,v["status"],row.get("elapsed_s"),flush=True)
        results.append(row)
    Path("results/e4/verification/portable.json").write_text(json.dumps(results,indent=2))
