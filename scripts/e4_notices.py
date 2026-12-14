"""Copy license evidence for transitive as well as pinned Windows build dependencies."""
import importlib.metadata as md
from pathlib import Path
import shutil


def notices(out):
    for pkg in md.distributions():
        for f in pkg.files or []:
            if any(t in f.name.lower() for t in ("license","copying","notice")) and f.suffix not in (".py",".pyc"):
                src=Path(pkg.locate_file(f))
                if src.is_file():
                    dest=out/pkg.name/str(f).replace("..","_")
                    dest.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(src,dest)


if __name__=="__main__":
    notices(Path("dist/rc1/PhysCompressStudio/licenses"))
