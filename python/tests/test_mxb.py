import struct,math
from collections import Counter
from fractions import Fraction
import pytest
import numpy as np
from flint import arb
from physcompress.atlas import mxb as m
from physcompress.atlas.mixed_encode import encode,classify
from physcompress.atlas.mixed_audit import audit,vector,cross,decide,certificate
from physcompress.atlas.ingest import Event,WIDTH
from physcompress.codec import seal,zstd_wrap

def event(jets=(),muons=(),entry=0):
    groups=tuple(np.array(a,'<f4').reshape(-1,w) for a,w in zip([(),muons,(),jets],WIDTH))
    return Event(entry,12,13,14,groups,bytes(4))

def pack(e,variant='combined',scope='strict'):
    return encode([[e]],1,'1',lambda *_:None,variant=variant,scope=scope)[0]

def check(e,b):
    return audit(b,iter([[e]]),lambda *_:None)

def decoded(b):
    return list(m.decode(b)[3])[0][0][0]

def test_producer():
    assert struct.pack('>d',m.MU).hex()=='405a6a22c2374795'
    e=event(muons=[(12500,1,.8)])
    f=decoded(pack(e))
    assert f.event.counts==(0,1,0,0) and f.points[0][3]==m.massword(m.MU)
    assert check(e,pack(e))['derived']==1
    assert decoded(pack(e,'escape')).event.native==e.native

def test_negative_and_guard():
    p=vector((1000,0,0,-500))
    assert p[0]>0 and p[4]<0 and cross(p,p)<0 and cross(p,vector((1000,0,2,-500)))>0
    with pytest.raises(ValueError):
        vector((100,0,0,-200))
    for m0 in (-200.,float('inf'),float('nan')):
        e=event([(100,0,0,m0),(200,1,0,1)])
        assert 6 in classify(e,'combined')[0]
        assert check(e,pack(e))['undefined']==1

def test_signed_zero():
    e=event([(500,0.,-0.,-0.)])
    for v in ('combined','lossless'):
        b=pack(e,v)
        assert decoded(b).event.groups[3][0,3:].tobytes()==bytes.fromhex('00000080')
        assert check(e,b)['objects']==1

def test_classes_and_order():
    e=event([(5000,0,0,20),(2500,0,2,-.1),(1200,1,-1,-.5),(1000,1,1,2)])
    b=pack(e)
    s=check(e,b)
    assert s['SS']==s['EE']==1 and s['SE']==4 and s['signed_enum']==1
    assert decoded(b).codes==bytes([0,1,1,0])
    for scope in ('absolute','selected'):
        data=pack(e,scope=scope)
        assert m.decode(data)[2]==scope and check(e,data)['events']==1
    e.groups[3][1,0]+=1
    with pytest.raises(ValueError):
        check(e,b)

def test_large_and_empty():
    e=event([(10000,i*.1,i*.2,10) for i in range(12)]+[(2000,.5,-1,-1)])
    assert check(e,pack(e))['signed_reserve']==1
    assert check(event(),pack(event()))['objects']==0

def test_cancellation():
    F=Fraction
    x,y=F(1000001,999999),F(2000,999999)
    assert x*x-y*y==1 and 1-3+2==0
    assert 0<abs(2*(x-2*y)-2)<F(2,100)
    assert decide(arb(0),arb(0))=='pass'
    assert decide(arb('1e-100'),arb(0))=='fail'
    assert decide(arb('1 +/- 0.1'),arb(1))=='unresolved'
    for q in (0,-1):
        with pytest.raises(ValueError):
            m.px.canonical([(q,0,0,0)])

def test_promote(monkeypatch):
    from physcompress.atlas import mixed_encode as enc
    original=enc.inspect_event
    def reject(*a):
        return ('fail','pair') if not any(a[1]) else original(*a)
    monkeypatch.setattr(enc,'inspect_event',reject)
    e=event([(500,0,0,1),(2000,.4,.4,3)])
    b=pack(e)
    assert decoded(b).codes[0]==4 and check(e,b)['mixed']==1

@pytest.mark.parametrize('field',['policy','count','entry','oversize','trailing','short','checksum','padding','reason','duplicate'])
def test_malformed(field):
    e=event([(500,0,0,-1)])
    b=encode([[e,event(entry=1)]],2,'1',lambda *_:None)[0]
    data=bytearray(m.zstd.ZstdDecompressor().decompress(b[4:])[:-4])
    h=m.HEAD.size
    i=h+m.BLOCK.size
    if field=='policy':data[40]^=1
    if field=='entry':data[i]=1
    if field=='duplicate':data[i+m.ITEM.size]=0
    if field=='count':data[i+26]=2
    if field=='oversize':data[h+1:h+5]=b'\xff'*4
    if field=='padding':data[i+2*m.ITEM.size+8]|=1
    if field=='reason':data[i+2*m.ITEM.size+9]=255
    if field=='trailing':data.append(0)
    if field not in ('trailing','checksum'):
        data[h:]=seal(bytes(data[h:-4]))
    else:
        data[-1]^=1
    bad=m.MAGIC+zstd_wrap(seal(bytes(data)))
    if field=='short':bad=bad[:-1]
    with pytest.raises((ValueError,struct.error,m.zstd.ZstdError)):
        decoded(bad)

def test_cancel_and_unsupported_source(tmp_path):
    def cancel(*a): raise InterruptedError
    with pytest.raises(InterruptedError):
        encode([[event()]],1,'1',cancel)
    from studio.services import PythonBackend
    from dataclasses import asdict
    from studio.models import Scope
    p=tmp_path/'unknown'
    p.write_bytes(b'root')
    dest=tmp_path/'out'
    with pytest.raises(ValueError):
        PythonBackend().run(dict(mode='compress',method='mxb1',memory=512,workers=1,
            source=str(p),artifact=str(dest),scope=asdict(Scope()),temp=str(tmp_path)),lambda *_:None)
    assert not dest.exists()
