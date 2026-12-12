from fractions import Fraction as F

import pytest
from physcompress import experimental as x
from physcompress.verify_massive import verify
from physcompress.massive_hybrid import encode

E=tuple((1.+i,.125*(i%3),-.25*(i%2),.019 if i%2 else 0.) for i in range(8))
G=x.Guarantees()


@pytest.mark.parametrize("mode",range(10))
def test_affine_and_clusters(mode):
    rec=x.record(E,(14,14,14),mode)
    result=x.trial(rec)
    assert result==x.decode(x.assemble([rec]))[0][0]
    assert verify([E],[result]).accepted
    assert [p[3] for p in result]==[p[3] for p in E]


def test_center_errors():
    a,b,c,d=map(F,(".25",".125",".75","-.125"))
    assert (a+c)-(b+c)==a-b
    assert (a+c)-(b+d)-(a-b)==c-d
    assert x.groups([(0.,0.),(.01,0.),(1.,1.)],6)==[0,0,1]


@pytest.mark.parametrize("pred",range(5))
def test_prediction(pred):
    r=x.record(E,(20,20,20),6,pred)
    result=x.trial(r)
    assert verify([E],[result]).accepted
    assert [round(p[0]) for p in result]==list(range(1,9))


@pytest.mark.parametrize("layout",range(6))
def test_block(layout):
    records=[x.record(E,(9,10,10)),x.raw(()),x.raw(E)]*7
    b=x.assemble(records,layout,16)
    out,masks,rows,v=x.decode(b)
    assert v==5 and len(out)==21 and out[1::3]==((),)*7
    assert 10+sum(sum(r['sections'].values()) for r in rows)==len(b)
    assert verify([E,(),E]*7,out,G,masks).accepted
    with pytest.raises(ValueError):
        x.decode(b[:-1])
    with pytest.raises(ValueError):
        x.decode(x.seal(b[:-4]+b'x'))


@pytest.mark.parametrize("q",[5e-324,1e308])
def test_extreme(q):
    e=((q,1e70,1.,0.),)
    record=x.record(e,(9,10,10))
    out,masks,_,_=x.decode(x.assemble([record]))
    assert (0,1) in masks[0]
    assert out[0][0][1]==1e70
    blob,_=x.encode([e])
    assert verify([e],x.decode(blob)[0]).accepted


def test_fallback():
    e=((1e308,1e308,0.,1.),)
    assert x.generate(e,G)==x.raw(e)
    assert x.decode(x.assemble([x.raw(e)]))[0]==(e,)


def test_bad_record():
    for b in (b'\x04\xff',b'\x80'*4,b'\x04\x80'+bytes([1,255,0,0,1,1,1])):
        with pytest.raises(ValueError):
            x.decode(x.seal(x.HEAD.pack(b'PX5',0,1)+b))


def test_cache():
    checker=x.Cache(E,G)
    for q in [1.,1.001,1.000001,1.5,.5,1.,1.002]:
        e=((q,*E[0][1:]),*E[1:])
        assert checker.accept(e)==verify([E],[e]).accepted
    invalid=((1.,0.,0.,3.),*E[1:])
    assert not checker.accept(invalid)
    with pytest.raises(ArithmeticError):
        x.checked(x.assemble([x.raw(invalid)]),[E],G)


def test_zero():
    e=((1.,0.,0.,0.),(2.,0.,0.,0.))
    assert not x.Cache(e,G).accept((e[0],(2.,1e-15,0.,0.)))


def test_portfolio_and_compatibility():
    old,_=encode([E],G,'scalar-hybrid',True,32)
    assert x.decode(old)==x.v4.decode(old)
    result,_=x.encode([E],portfolio=True)
    assert len(result)<=len(old)
    assert x.encode([E])[0]==x.encode([E])[0]
    assert x.features(E)==x.features(E)


def test_existing_guard():
    old,_=encode([E],G,'scalar-hybrid',True,32)
    raw=x.assemble([x.raw(E)])
    assert x.guarded([E],G,old,raw)==min(old,raw,key=len)
    with pytest.raises(ValueError):
        x.guarded([E],G,old,raw[:-1])


def test_refined_mixed_repeated_blocks():
    events=[E,tuple(reversed(E)),((1.,0.,0.,0.),)]*23
    b,info=x.encode(events,G,'fast','discrete',layout=2,size=64)
    out,masks,rows,_=x.decode(b)
    assert verify(events,out,G,masks).accepted
    assert sum(r['sections']['block_header']>0 for r in rows)==2


def test_compact_boundaries():
    for q in (.5,128.):
        e=((q,-1.,1.,.019),)
        assert x.trial(x.record(e,(6,9,9)))==e


def test_differential_edits():
    import random
    rng=random.Random(78237)
    cache=x.Cache(E,G)
    for _ in range(100):
        e=list(E)
        i=rng.randrange(len(e))
        p=list(e[i])
        p[rng.randrange(3)]+=rng.uniform(-1,1)*10**rng.randint(-7,-1)
        e[i]=tuple(p)
        assert cache.accept(e)==verify([E],[e],G).accepted
