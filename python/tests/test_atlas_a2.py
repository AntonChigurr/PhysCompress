import json
from types import SimpleNamespace

import pytest

from scripts import atlas_a2 as a


@pytest.mark.parametrize("name", ["AnalysisJetsAuxDyn.pt", "EventInfoAuxDyn.energy",
                                  "runNumber", "EventInfoAuxDyn.runNumber/pt", "*"])
def test_forbidden(name):
    with pytest.raises(PermissionError):
        a.read_identity(None, name, pytest.fail)


def test_type_and_log():
    class Tree(dict):
        name = "CollectionTree"
    log = []
    for key, dtype in a.IDENTITY.items():
        branch = SimpleNamespace(name=key, typename="float", count_branch=None,
                                 branches=[], array=lambda library: [42])
        tree = Tree({key: branch})
        with pytest.raises(PermissionError):
            a.read_identity(tree, key, log.append)
        branch.typename = dtype
        assert a.read_identity(tree, key, log.append) == [42]
    assert log == ["CollectionTree/"+k for k in a.IDENTITY]


def test_manifest():
    rows = a.plan()
    assert rows == json.loads((a.OUT/"manifests/screen.json").read_bytes())
    assert len(rows) == 48 and rows == list(a.screen(reversed(rows)))
    assert not any(r["run"] == "296939" for r in rows)


def test_ledger():
    rows = a.plan()[:2]
    rows.append(dict(rows[0], file="other"))
    log = a.ledger(rows, {rows[0]["file"]: "inaccessible", rows[1]["file"]: "integrity"})
    assert [r["status"] for r in log] == ["inaccessible", "integrity", "pending"]
    assert log[0]["cluster"] == log[2]["cluster"] != log[1]["cluster"]
    assert a.classification("x", {"x"}, set()) == "A"
    assert a.classification("x", set(), {"x"}) == "B"
    assert all(r["policy"] == "C" for r in log)


def test_identity():
    seen, blocks = set(), set()
    d = a.check_ids(3, [(3,1,1),(3,1,2)], seen, blocks)
    assert d["within"] == 1
    d = a.check_ids(3, [(3,1,3),(3,2,1),(296939,1,1)], seen, blocks)
    assert d["shared_blocks"] == d["across"] == d["wrong_run"] == d["development_run"] == 1
    assert a.overlap([("a",1,4),("a",0,2)])
    assert not a.overlap([("a",2,4),("a",0,2),("b",0,2)])


def test_limits():
    limits = [4*a.G,14399,12*a.G,12*a.G]
    a.guard(*limits)
    for i, delta in enumerate([1,1,-1,1]):
        bad = limits.copy()
        bad[i] += delta
        with pytest.raises(RuntimeError):
            a.guard(*bad)


def test_rejection_priority():
    d = dict(within=0, across=0, wrong_run=0, development_run=0,
             window_overlap=False, block_agreement=True, schema_mismatch=[])
    assert a.decision(d) == "policy unresolved"
    assert a.decision(dict(d, schema_mismatch=["missing"])) == "rejected schema"
    assert a.decision(dict(d, across=1)) == "identity"


def test_short_stage(monkeypatch, tmp_path):
    response = a.io.BytesIO(b"abc")
    response.status = 200
    response.headers = {}
    budget = dict(bytes=0, start=a.time.monotonic(), cache=0)
    reader = a.Remote(dict(size=4), dict(url="dummy",payload=0), budget)
    monkeypatch.setattr(reader, "open_url", lambda *args: response)
    monkeypatch.setattr(a.shutil, "disk_usage", lambda _: SimpleNamespace(free=20*a.G))
    with pytest.raises(EOFError):
        reader.stage(tmp_path/"short")
    assert budget["cache"] == budget["bytes"] == 3
