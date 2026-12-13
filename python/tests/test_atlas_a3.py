from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import a3_run as run
from scripts.atlas_a2 import read_identity


def plan():
    return run.load(run.MAN/"plan.json")


def test_frozen():
    m=run.admission((run.MAN/"plan.json").read_bytes())
    assert {w["cluster"] for w in m["windows"]}=={"283608","300487"}
    assert sum(w["count"] for w in m["windows"])==20000


@pytest.mark.parametrize("key",["review","metadata","schema","sources","guards","muon","signed","units"])
def test_evidence(key):
    m=plan()
    p=m["policies"][0]
    p["policy"][key]=None
    p["digest"]=run.sha(run.canonical(p["policy"]))
    for w in m["windows"][:10]:
        w["policy"]=p["digest"]
    data=run.canonical(m)
    with pytest.raises(ValueError):
        run.admission(data,run.sha(data))


@pytest.mark.parametrize("case",["A","development","overlap","missing","tamper"])
def test_gate(case):
    m=plan()
    ws=m["windows"]
    if case=="A":
        m["track"]="A"
    elif case=="development":
        for w in ws[:10]:
            w["cluster"]="296939"
    elif case=="overlap":
        ws[0]["start"]=ws[1]["start"]
    elif case=="missing":
        ws.pop()
    data=run.canonical(m)
    if case=="tamper":
        data+=b" "
    with pytest.raises(ValueError):
        run.admission(data,run.PIN if case=="tamper" else run.sha(data))


def test_no_early_read(monkeypatch):
    def stop():
        raise ValueError("unpublished")
    monkeypatch.setattr(run,"gate",stop)
    monkeypatch.setattr(run,"stage",lambda *args:pytest.fail("early acquisition"))
    monkeypatch.setattr(run.runner,"window",lambda *args:pytest.fail("early physics"))
    with pytest.raises(ValueError,match="unpublished"):
        run.main()
    with pytest.raises(PermissionError):
        read_identity(None,"AnalysisJetsAuxDyn.m",pytest.fail)


def test_owned_only(tmp_path,monkeypatch):
    monkeypatch.setattr(run.shutil,"disk_usage",lambda _:SimpleNamespace(free=16<<30))
    src=tmp_path/"history.root"
    src.write_bytes(b"abc")
    for _ in range(2):
        with run.stage(src,run.sha(b"abc"),tmp_path) as p:
            assert p!=src and p.read_bytes()==src.read_bytes()
        assert not p.exists()
    with pytest.raises(ValueError):
        with run.stage(src,"wrong",tmp_path):
            pytest.fail()
    assert list(tmp_path.iterdir())==[src]
    with run.stage(src,run.sha(b"abc"),tmp_path) as p:
        p.rename(tmp_path/"old")
        p.write_bytes(b"user")
    assert p.read_bytes()==b"user"


def test_resume(tmp_path,monkeypatch):
    w=plan()["windows"][0]
    calls=[]
    def window(args):
        calls.append(1)
        d=tmp_path/run.sha(run.canonical(w))
        d.mkdir()
        methods={}
        for k in run.METHODS:
            (d/(k+".mw")).write_bytes(b"abc")
            methods[k]=dict(sha=run.sha(b"abc"))
        r=dict(window=w,methods=methods)
        (d/"record.json").write_bytes(run.canonical(r))
        return r,{}
    monkeypatch.setattr(run.runner,"window",window)
    for _ in range(2):
        run.process(None,[w],tmp_path,0)
    assert calls==[1]
    next(tmp_path.rglob("strict.mw")).write_bytes(b"bad")
    with pytest.raises(ValueError):
        run.process(None,[w],tmp_path,0)


def test_transport_evidence():
    remote=run.load(run.LOG/"remote.json")
    staged=run.load(run.LOG/"transport.json")
    assert remote["uri"]==staged["uri"] and remote["uri"].startswith("root://")
    assert remote["remote"]["guid"]==staged["xrdcp"]["guid"]==staged["https"]["guid"]
    assert remote["remote"]["logical_total"]==staged["https"]["logical_total"]
    assert staged["range"]["status"]==200 and "error" in staged["range"]
