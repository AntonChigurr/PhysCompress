"""Provision pinned Zstandard amalgamation and header-only JSON under build/."""
import hashlib,tarfile,urllib.request
from pathlib import Path
d=Path('build/deps')
d.mkdir(exist_ok=True,parents=True)
for file,url,sha in [
 ('json.hpp','https://raw.githubusercontent.com/nlohmann/json/v3.11.3/single_include/nlohmann/json.hpp','9bea4c8066ef4a1c206b2be5a36302f8926f7fdc6087af5d20b417d0cf103ea6'),
 ('z.tar.gz','https://files.pythonhosted.org/packages/source/z/zstandard/zstandard-0.26.0.tar.gz','f8512a3ab00919f3a0352a02478b342bf33f6e71909a07e68a30a87b16c96471')]:
    p=d/file
    if not p.exists():
        p.write_bytes(urllib.request.urlopen(url,timeout=90).read())
    if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
        raise ValueError(file)
with tarfile.open(d/'z.tar.gz') as f:
    for name in ['zstd_errors.h','zstd.h','zstd.c','LICENSE']:
        (d/name).write_bytes(f.extractfile('zstandard-0.26.0/zstd/'+name).read())
