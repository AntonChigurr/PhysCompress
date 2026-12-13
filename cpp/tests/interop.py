"""Run under the same host runtime as the native binary."""
from pathlib import Path
import subprocess,tempfile,json,struct,hashlib,sys,random,time,os
from fractions import Fraction
from physcompress import experimental as px,massive_hybrid as old
from physcompress.verify_massive import verify,Guarantees

def words(e):
    return b''.join(struct.pack('<4d',*p) for p in e).hex()

def call(exe,cmd,a,b,opt=None,code=0):
    p=subprocess.run([str(exe),cmd,str(a),str(b),json.dumps(opt or {})],capture_output=True,text=True,timeout=180)
    if p.returncode!=code:
        raise ValueError((cmd,p.returncode,p.stdout,p.stderr))
    return json.loads(p.stdout)

def same(exe,blob,events,tmp):
    src=tmp/'wire'
    src.write_bytes(blob)
    target=tmp/'decoded'
    target.unlink(missing_ok=True)
    info=call(exe,'decompress',src,target)
    raw=json.loads(target.read_bytes())
    decoded,masks,records,_=px.decode(blob)
    assert raw['words']==list(map(words,decoded)), 'decoded-word mismatch'
    assert raw['masks']==[list(range(3*len(e))) if m is None else [3*i+j for i,j in m] for e,m in zip(decoded,masks)]
    assert sum(info['sections'].values())==len(blob) and info['bare']==len(px.v4.unwrap(blob))
    verdict=verify(events,decoded,Guarantees(),masks)
    assert verdict.accepted
    return verdict

def run(exe,tmp):
    rand=random.Random(31001)
    e=[[],[(1.,-0.,0.,0.)],[(2.,1e12,0.,1.)],[(2.,.1,.2,0.)]*3]
    for _ in range(128):
        e.append([(2**rand.uniform(-6,9),rand.uniform(-1,1),rand.uniform(-1,1),rand.choice([.25,0.,.001])) for i in range(8)])
    path=tmp/'events.json'
    path.write_text(json.dumps(dict(unit='GeV',events=e)))
    for m in ['fast','scalar']:
        target=tmp/m
        r=call(exe,'compress',path,target,dict(style=m))
        verdict=same(exe,target.read_bytes(),e,tmp)
        for k,v in r['exact'].items():
            assert Fraction(v)==getattr(verdict,k),k
        blob=px.encode(e,style=m,strategy='discrete',layout=2)[0]
        same(exe,blob,e,tmp)
        print(m,len(blob),r['bytes'],target.read_bytes()==blob)
        assert target.read_bytes()==blob
        assert call(exe,'verify',path,tmp/'wire')['verified']
    same(exe,old.encode(e[:4],Guarantees(),'hybrid',True,32)[0],e[:4],tmp)
    bad=tmp/'bad.json'
    bad.write_text(json.dumps(dict(unit='GeV',events=[[]])))
    call(exe,'verify',bad,target,code=4)
    sentinel=tmp/'stop'
    path.write_text(json.dumps(dict(unit='GeV',events=e*20)))
    cmd=[str(exe),'compress',str(path),str(tmp/'cancelled'),json.dumps(dict(progress=True,cancel=str(sentinel)))]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as p:
        assert json.loads(p.stderr.readline())['total']==0
        assert json.loads(p.stderr.readline())['total']>0
        sentinel.touch()
        stdout,_=p.communicate(timeout=60)
        assert p.returncode==6 and not (tmp/'cancelled').exists(),stdout
    print('cancellation passed')
    from physcompress.atlas import container as at
    from physcompress.atlas.ingest import Event,WIDTH
    import numpy as np
    rows=[]
    for i in range(5):
        groups=tuple(np.arange(i*w,dtype='<u4').view('<f4').reshape(i,w) for w in WIDTH)
        rows.append(Event(i,1,2,2**51+i,groups,b'auxiliary'))
    token='ef'*32
    path.write_text(json.dumps(dict(protocol=1,source=token,rows=[dict(entry=a.entry,run=a.run,lumi=a.lumi,
        event=a.number,counts=a.counts,native=a.native.hex(),aux=a.auxiliary.hex()) for a in rows])))
    for method in ('native','columns','shuffle'):
        dest=tmp/method
        info=call(exe,'compress',path,dest,dict(style=method))
        blob=dest.read_bytes()
        assert info['lossless'] and at.encode(rows,[None]*5,method,Guarantees(),token)[0]==blob
        assert [a.native for a,*_ in at.decode(blob)[2]]==[a.native for a in rows]
    print('AT1 lossless rows, columns and shuffle matched')
    for key in ('px5','portfolio'):
        file=Path('results/e3_0/demo')/(key+'.pcs')
        dest=tmp/(key+'.json')
        call(exe,'decompress',file,dest)
        data=json.loads(dest.read_bytes())
        assert len(data['identities'])==64 if key=='px5' else len(data['identities'])==12
        if key=='px5':
            selected=json.loads((file.parent/'selected.json').read_bytes())['records']
            for row,identity,p in zip(selected,data['identities'],data['words'],strict=True):
                assert row['counts']==identity['counts'] and row['event']==identity['event']
                assert row['met_hex']==identity['aux'] and (row['native_hex'] or '')==identity['native']
                assert words(row['canonical'] or ())==p
    print('PCS1 demonstration identity, auxiliary and canonical comparisons passed')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]).resolve(),Path(tmp))
