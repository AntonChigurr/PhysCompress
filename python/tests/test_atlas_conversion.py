import math
import pytest
from physcompress.atlas.conversion import cart,source,convert,export


def test_pseudorapidity_and_units():
    row=(3000.,1.,.25,4000.)
    e,x,y,z=map(float,cart(source(row)))
    assert math.hypot(x,y)==pytest.approx(3)
    assert z==pytest.approx(3*math.sinh(1))
    assert e==pytest.approx(math.hypot(3*math.cosh(1),4))
    assert math.atanh(z/e)!=pytest.approx(1)
    assert convert(row)[3]==16
    assert export(convert(row))==pytest.approx(row)


def test_backward_photon():
    q=convert((1000.,-50.,0.,0.))[0]
    assert math.isclose(q,math.exp(-50),rel_tol=1e-14)


@pytest.mark.parametrize('row',[(0.,0.,0.,1.),(1.,0.,0.,-.1),(1.,float('inf'),0.,1.),
                                (1.,0.,float('nan'),1.),(1.,0.,0.),(1.,-700.,0.,0.)])
def test_reject(row):
    with pytest.raises(ValueError):
        convert(row)
