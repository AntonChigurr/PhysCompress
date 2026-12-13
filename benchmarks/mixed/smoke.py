from pathlib import Path
from physcompress.atlas.mixed_encode import encode
from physcompress.atlas.mixed_audit import audit
from studio.stream import windows,Persistent
from studio.models import Scope
from contextlib import closing
def tick(*a):pass
path=next(Path('tmp/e241').glob('800*.root'))
def source():
    return (e for e,_ in windows(path,Scope(count=64),tick))
blob,*_=encode(source(),64,'1',tick)
print(len(blob),audit(blob,source(),tick))
with closing(Persistent(dict(memory=1024,temp='tmp',threads=4),tick)) as w:
    b,*_=encode(source(),64,'1',tick,w)
    assert b==blob
    print(audit(b,source(),tick,w))
