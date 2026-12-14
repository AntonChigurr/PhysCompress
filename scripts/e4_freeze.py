"""Verify release inputs and persist a reproducible source fingerprint."""
import hashlib,json,subprocess
from pathlib import Path
BASE="f01f9952c26296eb11180f586200648c28acd386"
paths=["python/physcompress","cpp","benchmarks/scale","benchmarks/e33","benchmarks/b42",
       "studio/services.py","studio/stream.py","studio/mixed.py","studio/native.py","studio/models.py"]
git=["git","-c","safe.directory=C:/Research/PhysCompress"]
subprocess.run(git+["diff","--exit-code",BASE,"--",*paths],check=True)
entries=subprocess.check_output(git+["ls-tree","-r",BASE,"--",*paths]).decode().splitlines()
hashes={}
for item in entries:
    meta,name=item.split("\t")
    if name.endswith((".cpp",".hpp",".h",".inc",".py",".json",".cmake")):
        data=Path(name).read_bytes().replace(b"\r\n",b"\n")
        hashes[name]=hashlib.sha256(data).hexdigest()
native=Path("build/windows-release/physcompress.exe")
hashes[str(native.as_posix())]=hashlib.sha256(native.read_bytes()).hexdigest()
assert hashes[str(native.as_posix())]=="99c5469e2ad1ab39189ce710f834558900ebde7f769f7723f3f00ca83f625d0f"
Path("results/e4/verification/frozen.json").write_text(json.dumps(hashes,sort_keys=True,indent=2))
print(len(hashes),"source and binary fingerprints")
