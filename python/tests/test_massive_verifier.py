from fractions import Fraction as F
from itertools import combinations
import math

import pytest

from physcompress.verify import Guarantees, verify_event
from physcompress.verify_massive import canonical, cross, direct, expansion, subsets, verify
from physcompress.massive_geometry import extrema, in_box, energy


@pytest.mark.parametrize("p", [(1,0,0,0),(2,-.25,.75,8),(5e-324,1e300,-1e300,1e308)])
def test_cartesian_shell(p):
    assert direct([p]) == F(p[3])


@pytest.mark.parametrize("bad", [(0,0,0,0),(-1,0,0,0),(1,0,0,-1),(1,0,0,-0.0),
                                  (math.nan,0,0,0),(1,math.inf,0,0),(1,0,0,math.inf),
                                  (True,0,0,0),(1,0,0), (1,0,0,0,1),(10**500,0,0,1)])
def test_invalid(bad):
    with pytest.raises(ValueError):
        canonical([bad])


def test_cartesian_all_subsets():
    event = canonical([(1,1,0,0),(1,.75,0,3),(.25,.75,0,.125),(1,.75,2,0)])
    for k in range(5):
        for sub in combinations(event,k):
            assert direct(sub) == expansion(sub)
    assert subsets(event,event,F(0))
    assert cross(event[1],event[2]) == F(5,4)


def test_triangle_from_lean():
    a = [(1,0,0,1)]*3
    b = [(1,0,0,1),(1,F(1,5),0,1),(1,F(1,10),F(17,100),1)]
    for pair in combinations(b,2):
        assert abs(direct(pair)-4) <= F(4,100)
    assert direct(b)-direct(a) == F(1178,10000)
    assert not subsets(a,b,F(1,100))
    # Binary64 variant also violates the cross certificate.
    assert not verify([a],[[tuple(map(float,p)) for p in b]]).accepted


def test_massless_agreement_and_zero():
    a = ((1.,.5,.5),(2.,.5,.5),(1.,0.,.5))
    b = ((1.,.5,.5),(2.,.50000001,.5),(1.,0.,.5))
    old = verify_event(a,b,Guarantees())
    add = lambda e: [[(*p,0.) for p in e]]
    new = verify(add(a),add(b))
    assert new.zero_violations == old.zero_pair_violations == 1
    assert new.max_relative == old.maximum_relative_error
    assert new.pair_violations == old.pair_violations
    assert new.coordinate_violations == 0 and not new.accepted


def test_extrema_both_sides():
    r,s = math.log(2),math.log(4)
    lower, corners = extrema(1,1,1,0,0,0,0,r,s)
    assert lower == pytest.approx(2)
    assert corners.min() > lower
    assert corners.max() == pytest.approx(65/8)
    assert in_box(100,99,101,.01)
    assert not in_box(100,98,101,.01)
    assert not in_box(100,99,102,.01)
    lo,hi = extrema(3,4,0,1,2,.01,.02,.05,.04)
    for u in (-.05,0,.05):
        for v in (-.04,0,.04):
            value = energy(3,4,0,5,u,v)
            assert lo <= value <= hi.max()


def test_exact_tight_caps_and_order():
    a = [(100,0,0,0),(1,1,0,1)]
    assert verify([a],[[(101,0,0,0),a[1]]],Guarantees(F(1,2))).accepted
    assert not verify([a],[a[::-1]]).accepted
    # Binary64 .001 is slightly above the rational 1/1000.
    v = verify([[a[0]]],[[(100,.001,0,0)]])
    assert v.coordinate_violations == 1
    with pytest.raises(ValueError):
        verify([a,[]],[[a[0]],[a[1]]])
    with pytest.raises(ValueError):
        verify([a],[])
