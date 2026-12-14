"""Verify locally downloaded E5 artifacts against the hosted acceptance record."""
import hashlib
import json
import re
import zipfile
from pathlib import Path, PurePosixPath

dist = Path("dist/v1")
evidence = json.loads(Path("results/e5/acceptance.json").read_bytes())
exe, portable, installer = evidence["artifacts"]


def check(ok, item):
    if not ok:
        raise ValueError(item)


def digest(data):
    return hashlib.sha256(data).hexdigest()


check(json.loads((dist/"artifacts.json").read_bytes()) == evidence["artifacts"], "manifest")
check((dist/"SHA256SUMS.txt").read_text().splitlines() ==
      [x["sha256"]+"  "+x["name"] for x in evidence["artifacts"]], "checksums")
for item in portable, installer:
    p = dist/item["name"]
    with p.open("rb") as f:
        check(p.stat().st_size == item["bytes"] and
              hashlib.file_digest(f, "sha256").hexdigest() == item["sha256"], p)
with zipfile.ZipFile(dist/portable["name"]) as z:
    names = z.namelist()
    check(len(set(n.casefold() for n in names)) == len(names) == evidence["files"], "file count")
    root = "PhysCompressStudio/"
    for n in names:
        p = PurePosixPath(n)
        check(n.startswith(root) and not set(p.parts) & {"..",".git",".aws",".ssh",".venv"}
              and not any(c in n for c in ":\\") and not p.name.startswith(".env")
              and p.suffix.lower() not in {".root",".mw",".key",".pfx",".kdbx",".pem"}, n)
        data = z.read(n)
        check(not re.search(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----\s+[a-zA-Z0-9+/]{32}|(?<![a-zA-Z0-9])gh[pousr]_[A-Za-z0-9]{36}|AKIA[A-Z0-9]{16}", data), n)
    check(digest(z.read(root+exe["name"])) == exe["sha256"], "launcher")
    check(z.read(root+"licenses/inventory.txt") == (dist/"inventory.txt").read_bytes(), "inventory")
    for path in ["licenses/native/", "licenses/Qt/", "licenses/Python.txt", "licenses/Zstandard.txt",
                 "_internal/physcompress.exe", "_internal/studio/resources/"]:
        check(any(n.startswith(root+path) for n in names), path)
    print("Verified", len(names), "entries including", sum(n.startswith(root+"licenses/") for n in names), "notice files")
    print(sorted({n.split("/")[2] for n in names if n.startswith(root+"_internal/") and n.count("/")>2}))
