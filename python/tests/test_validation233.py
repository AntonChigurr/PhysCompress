"""Checks for the independent benchmark. Production code stays frozen."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/"benchmarks/massive"))
from shared import labels, stream, Guarantees, candidates, choose
from validation_report import paired, endpoint
from independent import corpus


@pytest.mark.parametrize("name,count,particles,pairs", [
    ("stress",112,4064,172720), ("generalization",72,540,2790)])
def test_plan(name,count,particles,pairs):
    rows = list(corpus(name))
    assert len(rows)==count
    assert sum(len(e) for _,_,e in rows)==particles
    assert sum(len(e)*(len(e)-1)//2 for _,_,e in rows)==pairs
    for _,composition,e in rows:
        assert sum(p[3]==0 for p in e)=={"massless":len(e),"mixed":len(e)//2,"massive":0}[composition]


def test_boundary_and_signs():
    assert endpoint(100,90)=="PASS"
    assert endpoint(100,91)=="FAIL"
    p = paired([dict(scalar=20,delta=d) for d in (-1,0,4)])
    assert (p["wins"],p["ties"],p["losses"],p["median"],p["saving"])==(1,1,1,0,5)


def test_strata():
    row = labels(0,("test","massive",((1.,0.,0.,1.),(2.,1e-5,0.,1000.))))
    assert row["mass_range"]=="<=1000" and row["separation"]=="close"


def test_readback(tmp_path):
    e = ((2.,0.,0.,1.),(3.,0.,0.,0.))
    g = Guarantees()
    pool,_ = candidates(e,g,steps=32)
    result = [stream((tmp_path/"test.bin",(e,),g,"hybrid",[choose(pool,"hybrid")],w))[0]
              for w in (False,True)]
    a,b = result
    assert a["sha256"]==b["inner_hash"]
    assert a["pairs"]==b["pairs"]==1
    assert b["size"]==(tmp_path/"test.bin").stat().st_size
