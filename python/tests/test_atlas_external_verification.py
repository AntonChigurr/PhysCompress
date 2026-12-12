from flint import arb
from physcompress.atlas.conversion import convert,decide,external,export
from physcompress.verify_massive import Guarantees


def test_indeterminate():
    assert decide(arb(1,.01),arb(1))=="unresolved"
    assert decide(arb(2),arb(1))=="fail"


def test_export_check():
    rows=[(3000.,.5,.1,500.),(1000.,.2,.5,0.)]
    points=list(map(convert,rows))
    out=list(map(export,points))
    assert external(rows,points,points,out,Guarantees())[0]=="pass"
    out[0]=(3000.,.5,.1,501.)
    assert external(rows,points,points,out,Guarantees())[0]=="fail"
