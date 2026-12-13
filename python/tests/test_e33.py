"""Core-safe storage protocol tests. External libraries remain optional."""
import json
from pathlib import Path
import numpy as np
import pytest
from benchmarks.e33 import codec
from benchmarks.e33.audit import audit, aligned

ROOT=Path("results/e3_3")
CONFIG="f72d431c9229f6b51c8d2f000357b4aa0ff9309f93c37d8f72782f042821ae00"


def sample():
    for i in range(2):
        arrays=[np.array([[24000+i,.25,.5,-0.]],"<f4"),
                np.array([[14000+i,.4,.6]],"<f4"),np.empty((0,4),"<f4"),
                np.array([[20000.,.1,.25,-20.]],"<f4")]
        yield codec.Event(i,10,2,11+i,tuple(arrays),bytes(4))


@pytest.mark.parametrize("style",["row","col","shuffle"])
@pytest.mark.parametrize("comp",["z1","z19","zlib","lzma"])
def test_lossless(style,comp):
    es=list(sample())
    meta=dict(codec="raw",layout=style,zip=comp)
    b,parts=codec.encode(codec.fields(es),meta)
    assert len(b)==sum(parts.values())+codec.HEAD.size+32+len(codec.canonical(meta))
    assert b==codec.encode(codec.fields(es),meta)[0]
    out,_=codec.decode(b)
    for a,x in zip(es,out,strict=True):
        aligned(a,x,True)
    with pytest.raises(ValueError):
        codec.decode(b[:-1]+bytes([b[-1]^1]))


def test_repair(monkeypatch):
    # Replace only the precision reducer to exercise framing without Athena.
    class Fake:
        def ath(self,ptr,n,p):
            import ctypes
            ctypes.cast(ptr,ctypes.POINTER(ctypes.c_float))[0]=1
    monkeypatch.setattr(codec,"bridge",lambda:Fake())
    events=list(sample())
    data=codec.fields(events)
    meta=dict(codec="athena",param=[8],strict=False)
    candidate,_=codec.encode(data,meta)
    d,m=codec.decode(candidate)
    report,mask=audit(events,d,m,"1",False)
    assert report["stats"]["violations"]==1 and mask[0]
    monkeypatch.setattr(Fake,"ath",lambda *a:None)
    fixed,_=codec.encode(data,dict(meta,strict=True),mask)
    d,m=codec.decode(fixed)
    assert np.array_equal(m,mask)
    report,_=audit(events,d,m,"1",False)
    assert report["stats"]["passed"]==2


def test_manifest():
    b=(ROOT/"manifests/config.json").read_bytes()
    assert codec.sha(b)==CONFIG
    config=json.loads(b)
    rows=(ROOT/"manifests/input.json").read_bytes()
    assert codec.sha(rows)==config["input"] and len(json.loads(rows))==21
    for name,ix in config["index"].items():
        trials=json.loads((ROOT/"benchmarks"/("dev-"+name+".json")).read_bytes())
        assert len(trials)==len(config["grid"][name])
        assert ix==min(range(len(trials)),key=lambda j:trials[j]["size"])


def test_bounds_and_dtypes():
    data=list(sample())
    data[0].groups=(data[0].groups[0].view(np.int32), *data[0].groups[1:])
    with pytest.raises(ValueError):
        codec.fields(data)
    with pytest.raises(ValueError):
        codec.encode_field(np.ones(16),"unavailable",[1],0)


def test_optional(monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules,"zfpy",None)
    with pytest.raises(ImportError):
        codec.encode_field(np.ones(16),"zfp",[.1],0)


def test_mass():
    a,b=next(sample()),next(sample())
    b.groups[0][0,3]=0.
    with pytest.raises(ValueError):
        aligned(a,b)
