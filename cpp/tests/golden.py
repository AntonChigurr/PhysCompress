"""Regenerate on the accepted Windows reference. Paths relative to repository root."""
import json,hashlib,struct
from pathlib import Path
import numpy as np
from physcompress import experimental as px,massive_hybrid as old,codec_v4 as v4
from physcompress.verify_massive import cross,verify,Guarantees
from physcompress.atlas import container as at
from physcompress.atlas.ingest import Event,WIDTH
from physcompress.atlas.conversion import project
from physcompress.codec import seal
from fractions import Fraction as F

out=Path('results/e3_1/golden')
sha=lambda b:hashlib.sha256(b).hexdigest()
def save(p,d):
    p.write_bytes((json.dumps(d,sort_keys=True,indent=1,default=str)+'\n').encode())
manifest=out.parent/'manifests/reference.json'
for path,value in json.loads(manifest.read_bytes()).items():
    if sha(Path(path).read_bytes().replace(b'\r\n',b'\n'))!=value:
        raise RuntimeError('Regenerate from the accepted release checkout: '+path)
g=Guarantees()
cases={}
def add(key,blob,src):
    events,masks,records,_=px.decode(blob)
    cases[key]=dict(blob=blob.hex(),sha256=sha(blob),original=src,decoded=events,masks=masks,records=records,
        bytes=len(blob),bare=len(v4.unwrap(blob)),verdict=verify(src,events,g,masks).report(g),
        first_cross=[cross(tuple(map(F,e[0])),tuple(map(F,e[1]))) if len(e)>1 else None for e in src])

e=[(2.**(i/3),.125*(i%3),-.0625*(i%3),float(i%2)) for i in range(9)]
events=[[],[(1.,-0.,0.,1.)],e,[(1.,1e28,-.125,0.)],[(2.,.5,.125,.25)]*4]
for layout in range(6):
    src=events*4
    records=[px.raw(a) if not a else px.record(a,(12,16,16),i%10,i%5,i%2) for i,a in enumerate(src)]
    add('layout'+str(layout),px.assemble(records,layout,16),src)
for mode in range(10):
    add('mode'+str(mode),px.assemble([px.record(e,(16,24,24),mode,mode%5,True)]),[e])
add('compact',px.encode(events,g,'fast','discrete',layout=2)[0],events)
src=[[],[(2.,0.,0.,1.)],[(2.,0.,0.,1.)]*3,[(2.,0.,0.,float(i==0)) for i in range(10)],e]
for policy in (*old.SCALAR,*old.TREE):
    add(policy,old.encode(src,g,policy,False,32)[0],src)
add('raw4',v4.assemble([v4.frame(old.raw_record([r[:3] for r in a]).data,[r[3] for r in a]) for a in src],sum(map(len,src))),src)
ev=[]
for i in range(4):
    groups=[np.empty((0,w),'<f4') for w in WIDTH]
    if i:
        groups[2]=np.array([[12000.,.25,.5,0.]]*i,'<f4')
    if i==3:
        groups[1]=np.array([[300.,0.,0.]],'<f4')
    ev.append(Event(i,1,2,100+i,tuple(groups),b'aux'))
for method in at.METHODS:
    b,_,_=at.encode(ev,[project(a)[0] for a in ev],method,g,'ab'*32)
    cases['at_'+method]=dict(blob=b.hex(),sha256=sha(b),bytes=len(b),bare=len(v4.unwrap(b)),
      original=[dict(native=x.native.hex(),counts=x.counts,entry=x.entry,event=x.number,aux=x.auxiliary.hex(),points=project(x)[0]) for x in ev],
      decoded=[q for _,q,_,_ in at.decode(b)[2]],lossless=[x.native.hex() if q is None else None for x,q,_,_ in at.decode(b)[2]])
for name in ('px5','portfolio'):
    p=Path('results/e3_0/demo/'+name+'.pcs')
    cases['pcs_'+name]=dict(path=str(p.as_posix()),sha256=sha(p.read_bytes()),bytes=p.stat().st_size)
save(out/'vectors.json',cases)
bad={}
def corrupt(key,blob,offset,value):
    b=bytearray(blob[:-4])
    b[offset]=value
    b=seal(b)
    try: px.decode(b)
    except Exception: bad[key]=b.hex()
    else: raise RuntimeError(key)
b=bytes.fromhex(cases['raw4']['blob'])
for name,i in [('identifier',0),('events',6),('length',73),('dictionary',-1)]:
    corrupt(name,b,i,255)
b=px.assemble([px.record([(1.,1e20,0.,0.)],(8,10,10))],0)
corrupt('width',b,12,99)
corrupt('escape',b,16,5)
corrupt('oversized',b,6,255)
bad.update(checksum=(b[:-1]+bytes([b[-1]^1])).hex(),truncated=b[:-3].hex())
tree=v4.assemble([v4.frame(struct.pack('<BIBB',2,3,0,0)+bytes(3),[0.]*3)],3)
corrupt('topology',tree,89,0x60)
save(out/'invalid.json',bad)
print(list(cases))
