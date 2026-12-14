"""Windows acceptance supplement for legacy bare containers."""
from studio.services import frames,PythonBackend,Scope
from pathlib import Path
import tempfile,subprocess,json
from dataclasses import asdict

exe=Path("dist/release-rc1/PhysCompressStudio/PhysCompressStudio.exe").resolve()
results=[]
with tempfile.TemporaryDirectory() as temp:
    base=Path(temp)
    source=base/"canonical.json"
    source.write_text('{"unit":"GeV","events":[[],[[1,0,0,0],[2,0,1,0]]]}')
    for name in ("v4_scalar","px_fast","at1"):
        p=base/name
        req=dict(scope=asdict(Scope(count=2)),memory=1536,threads=1,workers=1,temp=temp,window=1000,
                 source=str(source),backend=0,mode="compress",artifact=str(p),method=name)
        if name=="at1":
            p=Path("tmp/portfolio.pcs")
        else:
            PythonBackend().run(req,lambda *args:None)
        frame=next(frames(p))[1]
        bare=base/(name+".bin")
        bare.write_bytes(frame)
        (base/"job").write_text(json.dumps(dict(req,source="",mode="decode",artifact=str(bare))))
        proc=subprocess.run([exe,"--worker",temp],timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
        if proc.returncode:
            raise ValueError((base/"error").read_text())
        v=json.loads((base/"result").read_bytes())
        results.append(dict(method=name,format=v["format"],events=v["events"],objects=v["objects"]))
print(results)
Path("results/e4/verification/legacy.json").write_text(json.dumps(results,indent=2))
