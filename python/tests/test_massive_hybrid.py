import json
from fractions import Fraction as F
import sys

import pytest

from physcompress import codec_v4 as v4
from physcompress.massive import main
from physcompress.massive_hybrid import encode, candidates, choose, SCALAR, TREE
from physcompress.verify_massive import verify, Guarantees, subsets

NEAR = [(1+i, .75+i*1e-8, -.5-i*1e-8, 1e-18) for i in range(8)]
SHARED = [(1+i, 0., 0., float(i%3)) for i in range(8)]
EXTREME = [(5e-324,1e300,-1e300,5e-324),(sys.float_info.max,-1e300,1e300,1e308)]


@pytest.mark.parametrize("policy",(*SCALAR,*TREE,"scalar-hybrid","hybrid","hybrid-convex"))
def test_verified_modes(policy):
    events = [[],[(2,0,0,1)],SHARED,NEAR,EXTREME,[(1,0,0,0)]*2]
    blob,log = encode(events,policy=policy,steps=8,wrap=True)
    out,masks,rows,version = v4.decode(blob)
    assert version == 4 and len(log) == len(events)
    assert log[4]["mode"] == "raw" and log[4]["fallback"]
    assert verify(events,out,escapes=masks).accepted
    assert [[p[3] for p in e] for e in out] == [[p[3] for p in e] for e in events]
    assert all(subsets(a,b,F(1,100)) for a,b in zip(events,out))
    assert sum(v4.accounting(rows).values()) == len(v4.unwrap(blob))
    if policy in SCALAR or policy == "scalar-hybrid":
        assert rows[2]["kind"] == 1
    if policy.startswith("hybrid"):
        from physcompress.massive_hybrid import methods
        pool,_ = candidates(SHARED,Guarantees(),methods(policy),8)
        assert len(choose(pool,policy).data) == sum(rows[2]["sections"].values())
    if policy in TREE:
        assert rows[2]["kind"] == rows[3]["kind"] == 2


def test_mixed_hybrid_and_tie_order():
    events = [NEAR,SHARED,EXTREME]
    data,log = encode(events)
    assert data == encode(events)[0]
    assert {r["kind"] for r in v4.decode(data)[2]} == {0,1,2}
    pool,_ = candidates(NEAR,Guarantees())
    assert choose(pool,"hybrid").data == min((pool[m].data for m in (*SCALAR,*TREE[:2],"raw")),key=len)
    assert all(v4.decode_frame(v.data)[4] == 3 for v in pool.values())
    assert "convex" not in str(log)


def test_no_cross_mass_merging_and_partial_escape():
    e = [(1e-80,1e80,-9.,1.),*SHARED]
    blob,_ = encode([e],policy="tree-uniform")
    out,masks,rows,_ = v4.decode(blob)
    assert rows[0]["sections"]["escape"] >= 16
    assert rows[0]["sections"]["mapping"] > 0
    assert out[0][0][:2] == e[0][:2]
    assert verify([e],out,escapes=masks).accepted
    assert len(set(p[0] for p in out[0][1:])) == len(SHARED)


def test_branch_reset_and_signed_coordinate_zero():
    from physcompress.codec_e2 import record, ESC
    from physcompress.geometry import angular_residuals
    event = [(1.,0.,0.),(1.,-0.,0.),(1.,.5,0.)]
    vertices = [(x,y) for _,x,y in event]
    parents = (-1,0,1)
    geom = record(event,vertices,range(3),parents,angular_residuals(vertices,parents),
                  [(-128,)*3,(0,)*3,(0,)*3],[(ESC,)*3,(0,ESC,2),(ESC,)*3],True)
    out,_,mask,_,_ = v4.decode_frame(v4.frame(geom.data,[1.,2.,3.]))
    assert out[1][1].hex() == (-0.).hex()
    assert out[2][1] == .75 and (1,1) in mask


def test_fixed_radii_and_tolerance():
    g = Guarantees(F(0),F(1),F(0),F(0))
    data,_ = encode([NEAR],g,"hybrid-convex")
    assert v4.decode_file(data) == (tuple(NEAR),)


def test_cli(tmp_path,capsys):
    source,blob,target = [str(tmp_path/name) for name in ("a.json","a.pc","b.json")]
    from pathlib import Path
    Path(source).write_text(json.dumps({"unit":"GeV","events":[NEAR,SHARED]}))
    assert main(["compress",source,blob,"--zstd","--steps","4"]) == 0
    assert json.loads(capsys.readouterr().out)["accepted"]
    assert main(["decompress",blob,target]) == 0
    assert json.loads(Path(target).read_text())["unit"] == "GeV"
    for cmd in ("inspect","account"):
        assert main([cmd,blob]) == 0
        data = json.loads(capsys.readouterr().out)
        assert sum(data["sections"].values()) == data["inner_bytes"]
    assert main(["verify",source,blob]) == 0
    assert json.loads(capsys.readouterr().out)["all_subsets_certified"]
    assert main(["smoke",source,"--policy","scalar-hybrid"]) == 0
    capsys.readouterr()
    Path(source).write_text(json.dumps({"unit":"GeV","events":[SHARED,SHARED]}))
    assert main(["verify",source,blob]) == 1
    assert not json.loads(capsys.readouterr().out)["accepted"]
    Path(source).write_text('{"unit":"MeV","events":[]}')
    assert main(["compress",source,blob]) == 2


def test_float32_range_fallback_and_ordinal_retention():
    from pathlib import Path
    import importlib.util
    path = Path(__file__).resolve().parents[2]/"benchmarks/massive/controls.py"
    spec = importlib.util.spec_from_file_location("controls",path)
    controls = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(controls)
    source = [[EXTREME[0]],[EXTREME[1]],SHARED]
    blob, reasons = controls.encode(source,Guarantees(),True)
    assert reasons[:2] == ["float32 range"]*2
    assert verify(source,controls.decode(blob)[0]).accepted


def test_tiny_positive_and_coincident():
    from physcompress.verify_massive import cross
    event = [(1,0.,0.,0.),(1,5e-324,0.,0.),(1,0.,0.,1.)]
    assert cross(event[0],event[1]) > 0
    assert cross(event[0],event[2]) == 1
    blob,_ = encode([event],policy="hybrid-convex")
    assert verify([event],v4.decode_file(blob)).accepted


@pytest.mark.parametrize("budget",[0,-1,4097])
def test_bad_solver_budget(budget):
    with pytest.raises(ValueError):
        encode([],steps=budget)
