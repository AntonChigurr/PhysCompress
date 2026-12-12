import awkward as ak
import numpy as np
import pytest
import uproot
from physcompress.atlas.ingest import align,branches,Event,WIDTH
from physcompress.atlas.container import encode,decode,reconcile,batches,METHODS
from physcompress.atlas.conversion import project
from physcompress.verify_massive import Guarantees


def test_root(tmp_path):
    path=tmp_path/"fixture.root"
    with uproot.recreate(path) as f:
        t=f.mktree("CollectionTree",{"run":"uint32","pt":"var * float32"})
        t.extend({"run":np.array([1,2],dtype="u4"),"pt":ak.Array([[2.],[]])})
    with uproot.open(path) as f:
        tree=f["CollectionTree"]
        data=branches(tree,{"run":"uint32_t","pt":"float[]"},2)
        assert align([data["pt"]])==[1,0]
        with pytest.raises(ValueError):
            branches(tree,{"run":"int32_t"},1)


def test_misaligned():
    with pytest.raises(ValueError):
        align([ak.Array([[0],[]]),ak.Array([[],[0]])])


def event(i,n=1):
    groups=[np.zeros((0,w),dtype="<f4") for w in WIDTH]
    groups[0]=np.array([[12000.,.1,.3,.511]]*n,dtype="<f4").reshape(n,4)
    if i==1:
        groups[1]=np.array([[1.,.5,.1]],dtype="<f4")
    return Event(i,296939,8,2**40+i,tuple(groups),b"aux")


def test_boundaries():
    assert [len(range(65)[s]) for s in batches([event(i) for i in range(65)])]==[64,1]
    seq=[event(0,4097),event(2,0),event(3,23)]
    assert [len(seq[s]) for s in batches(seq)]==[1,2]
    assert project(seq[0])[0] is None


@pytest.mark.parametrize('method',METHODS)
def test_container(method):
    events=[event(0),event(1),event(2,0)]
    points=[project(e)[0] for e in events]
    g=Guarantees()
    token='ab'*32
    blob,costs,_=encode(events,points,method,g,token)
    out,stats=reconcile(blob,events,token,method,points,costs,g)
    assert stats["inner"]==sum(costs.values())
    assert events[0].groups[0].nbytes==16 and out[1][0].native==events[1].native
    assert out[2][0].counts==(0,0,0,0)
    assert out[0][0].number==2**40
    with pytest.raises(ValueError):
        decode(blob[:-1])
