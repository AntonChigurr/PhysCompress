"""Package an existing PyInstaller onedir tree via a local Inno Setup compiler."""
from pathlib import Path
import subprocess,hashlib,json,sys,zipfile,shutil

dist=Path("dist/release-rc1")
name="PhysCompressStudio-1.0.0-rc.1-x64"
root=dist/"PhysCompressStudio"
archive=dist/(name+".zip")
installer=dist/(name+"-Setup.exe")
if archive.exists() or installer.exists():
    raise FileExistsError("Move old release artifacts first")
subprocess.run([sys.argv[1],"/Q","scripts/e4.iss"],check=True)
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=2) as z:
    for p in sorted(root.rglob("*")):
        if p.is_file():
            z.write(p,p.relative_to(dist))
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:
        raise ValueError("ZIP integrity")
out=Path("results/e4/packaging")
records=[]
for p in [root/"PhysCompressStudio.exe",archive,installer]:
    with p.open("rb") as f:
        records.append(dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.file_digest(f,"sha256").hexdigest()))
(out/"artifacts.json").write_text(json.dumps(records,indent=2))
(dist/"SHA256SUMS.txt").write_text("".join(x["sha256"]+"  "+x["name"]+"\n" for x in records))
shutil.copyfile(root/"licenses/inventory.txt",out/"inventory.txt")
print(records)
