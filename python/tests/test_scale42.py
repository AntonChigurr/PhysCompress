import sqlite3,time
from types import SimpleNamespace
import pytest
from flint import ctx,arb
from physcompress.atlas.windows42 import *
from physcompress.atlas.search import Reference,endpoint
from benchmarks.scale import design,runner,stress

def test_registry():
    rows=runner.load(runner.HERE/'policies.json')
    policies=registry(rows,runner.APPROVED)
    plan=runner.load(runner.HERE/'fixtures.json')
    assert len(policies)==3 and runner.run(plan,None,[])['events']==1000
    assert select(dict(plan[0],record=80000),policies) is None
    assert select(dict(plan[0],sha='other'),policies) is None
    with pytest.raises(ValueError):
        registry(rows+rows,runner.APPROVED)
    rows[0]['policy']['muon']='wrong'
    with pytest.raises(ValueError):
        registry(rows,runner.APPROVED)

def test_overlap_and_identity():
    plan=runner.load(runner.HERE/'split.json')
    validate(plan)
    with pytest.raises(ValueError):
        validate([plan[0],dict(plan[1],start=511)])
    db=sqlite3.connect(':memory:')
    db.execute('create table seen(r,l,e,primary key(r,l,e))')
    e=SimpleNamespace(run=1,lumi=2,number=2**64-1)
    unique(db,[e])
    with pytest.raises(sqlite3.IntegrityError):
        unique(db,[e])
    db.close()

def test_boundaries(tmp_path):
    p=tmp_path/'file'
    data=frame({},b'x')
    assert len(data)==12+2+1+32
    for damaged in [data[:8],data[:-1],data+b'!',data[:-2]+b'00',HEAD.pack(b'MW42',1,LIMIT+1)]:
        p.write_bytes(damaged)
        with pytest.raises(ValueError):
            read(p,{})
    p.write_bytes(data)
    assert read(p,{})==b'x'
    with pytest.raises(ValueError):
        read(p,dict(start=1))

def test_resume(tmp_path):
    p=tmp_path/'record'
    tick=lambda:None
    runner.commit(p,b'ab',tick)
    runner.commit(p,b'ab',tick)
    with pytest.raises(ValueError):
        runner.commit(p,b'bc',tick)
    with pytest.raises(FileExistsError):
        publish(p,b'bc')
    assert p.read_bytes()==b'ab'

def test_cancel(tmp_path):
    with pytest.raises(ValueError,match='Deadline'):
        runner.guard(tmp_path,0)
    (tmp_path/'cancel').touch()
    p=tmp_path/'final'
    with pytest.raises(ValueError,match='Cancel'):
        publish(p,b'abc',lambda:runner.guard(tmp_path,time.time()+10))
    assert not p.exists()
    with pytest.raises(ValueError,match='budget'):
        runner.run([],None,{},jobs=2,threads=8)

def test_signed():
    s=stress.exercise()
    assert (s['events'],s['reserve'],s['negative'],s['accepted'])==(98,7,7,70)
    with ctx.workprec(300):
        for x in [arb(1)/3,-arb(1)/3]:
            lo,hi=[int.from_bytes(endpoint(x,up),'little',signed=True) for up in (False,True)]
            assert lo<x*2**128<hi

def test_cache(monkeypatch):
    from physcompress.atlas import search
    monkeypatch.setattr(search,'flat',lambda e:[(3,e)])
    row=(1000.,0.,0.,0.)
    ref=Reference(row,(None,[True]))
    with ctx.workprec(160):
        orig=ref.prepare(160)
        assert orig is ref.prepare(160)
    with ctx.workprec(320):
        assert orig is not ref.prepare(320)
    g=search.guarantees('1')
    from physcompress.atlas.conversion import convert
    from collections import Counter
    assert ref.inspect([0],[convert(row)],g,None,Counter())[0]=='pass'
    assert ref.inspect([0],[convert((2000.,0.,0.,0.))],g,None,Counter())[0]!='pass'

def test_schedule():
    files=[dict(sha=str(i),file=i,record=1,policy='x',status='approved',stratum=2016,
                cluster=i//2,entries=13000,stream='Main',runs=[i//2]) for i in range(6)]
    a=design.schedule(files,{2016:2})
    assert a==design.schedule(files[::-1],{2016:2}) and len(a)==50
    with pytest.raises(ValueError):
        design.schedule(files+[dict(files[0],cluster=9)],{2016:2})

def table():
    plan=[dict(sha=str(i),cluster=c,start=0,count=1000,stratum=c//2)
          for i,c in enumerate([0,0,1,2,3])]
    rows=[dict(window=w,sizes=dict.fromkeys(METHODS,100),old=10,new=1) for w in plan]
    return plan,rows

def test_confidence():
    plan,rows=table()
    for r in rows:
        r['sizes']['strict']=97
    x=design.analyse(rows,plan)
    assert x['passed'] and x['lower']==[.03,.9] and x['clusters']==4
    rows[0]['sizes']['native']=1
    rows[2]['sizes']['columns']=1
    rows[0]['sizes']['strict']=10**6
    y=design.analyse(rows,plan)
    assert y['lower'][0]<y['observed'][0]<0 and not y['passed']
    for r in rows:
        r['old']=0
    assert design.analyse(rows,plan)['lower'][1] is None

def test_missing():
    plan,rows=table()
    with pytest.raises(ValueError):
        design.analyse(rows[1:],plan)
    del rows[0]['sizes']['shuffle']
    with pytest.raises(ValueError):
        design.analyse(rows,plan)
