"""Bounded benchmark records. No network or ROOT access here."""
from pathlib import Path
import hashlib,json,struct,os,tempfile
from .ingest import check

METHODS=('px_fast','strict','native','columns','shuffle','lossless')
HEAD=struct.Struct('<4sII')
LIMIT=32<<20
def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

def sha(data):
    return hashlib.sha256(data).hexdigest()

def registry(entries,approved):
    index={}
    for row in entries:
        policy=row['policy']
        key=sha(canonical(policy))
        check(key==row['digest'] and key in approved and policy['review'] and
              all(policy.get(k) for k in ('record','dataset','doi','release','schema','sources','units',
                  'writer','tree','guards','coordinates','muon','signed','id','source')),'Unreviewed policy')
        check(policy['source'] not in index,'Ambiguous source')
        index[policy['source']]=row
    return index

def select(w,index):
    row=index.get(w['sha'])
    if row and w['policy']==row['digest'] and (w['record'],w['file'])==(row['policy']['record'],row['policy']['id']):
        return row['policy']
    return None  # retain the entire opaque source, never convert

def validate(plan):
    spans={}
    for w in plan:
        a,n=w['start'],w['count']
        check(type(a)==type(n)==int and 0<=a<a+n<=2**32 and n<=1000,'Entry bounds')
        seen=spans.setdefault(w['sha'],[])
        check(all(b<=a or a+n<=l for l,b in seen),'Overlapping windows')
        seen.append((a,a+n))
    check(0<len(plan)<=1000,'Plan length')

def frame(meta,data):
    head=canonical(meta)
    check(len(head)<=65536 and 0<len(data)<=LIMIT,'Size')
    buf=HEAD.pack(b'MW42',len(head),len(data))+head+data
    return buf+hashlib.sha256(buf).digest()

def read(path,meta):
    with path.open('rb') as f:
        prefix=f.read(HEAD.size)
        check(len(prefix)==HEAD.size,'Short header')
        magic,h,n=HEAD.unpack(prefix)
        check(magic==b'MW42' and h<=65536 and 0<n<=LIMIT,'Extent')
        buf=f.read(h+n)
        check(len(buf)==h+n and buf[:h]==canonical(meta),'Window identity')
        check(f.read(33)==hashlib.sha256(prefix+buf).digest(),'Checksum or trailer')
        return buf[h:]

def publish(path,data,guard=lambda:None):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        guard()
        os.link(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)

def unique(db,events):
    db.executemany('insert into seen values (?,?,?)',((e.run,e.lumi,str(e.number)) for e in events))
