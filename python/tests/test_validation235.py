"""Frozen validation infrastructure with analytic and constructed fixtures."""
import sys
from pathlib import Path
from fractions import Fraction as F

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"benchmarks/massive"))
from run235 import describe,inspect,subset_check,subsets,Guarantees,encode,v4
from report235 import decisions,gain,sign
from physcompress.verify_massive import direct

E=((1.,.25,.25,0.),(2.,.5,.75,.019),(4.,0.,0.,1.))


def test_endpoint_boundaries():
    methods=dict(v4_scalar=dict(size=100),px5_fast=dict(size=90,encode_s=1),
                 v4_geometric=dict(encode_s=2))
    assert [r['status'] for r in decisions("ordinary",100,methods)]==["PASS","PASS"]
    methods["px5_fast"]["size"]=100
    assert decisions("mixed",100,methods)[0]['status']=="FAIL"
    assert decisions("ordinary",1000,methods)[0]['status']=="PASS"
    assert decisions("high_multiplicity",100,{})[1]['status']=="INCOMPLETE"
    assert not decisions("near_sensitivity",100,methods)
    assert not decisions("ordinary",200,methods)


def test_independent_cartesian_sums():
    rows=subsets(E)
    assert len(rows)==8
    for mask,(mass,_) in enumerate(rows):
        assert direct(tuple(p for i,p in enumerate(E) if mask & (1<<i)))==mass
    assert subset_check(rows,E,F(1,100))==8
    with pytest.raises(ArithmeticError):
        subset_check(rows,((.1,.25,.25,0.),*E[1:]),F(1,100))


def test_angular_fractions():
    assert describe(((1.,0.,0.,0.),)*2)['zero_pairs']==1
    assert describe(((1.,0.,0.,0.),(1.,1.,0.,0.)))['alpha']==1
    assert describe(((1.,0.,0.,1.),(1.,1.,0.,2.)))['alpha']==.25


def test_paired_signs():
    assert gain(100,101)==-1
    assert sign([dict(d=d) for d in (0,0,-2,1)],'d')==dict(wins=1,losses=1,ties=2,median=0)


@pytest.mark.parametrize("method",["v4_scalar","v4_geometric","px5_scalar","px5_fast"])
def test_complete_readback(method):
    g=Guarantees()
    blob,_=encode(method,(E,),g)
    inner=v4.unwrap(blob)
    for data in (inner,blob):
        row,details,out=inspect(data,method,(E,),g,inner)
        assert row['pairs']==3 and row['particles']==3 and len(details)==len(out)==1
    with pytest.raises(ArithmeticError):
        inspect(blob,method,(E,),g,inner+b'x')
