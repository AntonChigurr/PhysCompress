"""Offline development driver. Only explicitly reviewed prefixes can be opened."""
import argparse,sqlite3,shutil,time,uuid
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from physcompress.atlas.windows42 import *
from physcompress.atlas import mixed_encode,mixed_audit,search,mxb
from physcompress.atlas.mixed_obs import Diagnostics
from studio import services as svc,stream
from studio.models import Scope

HERE=Path('results/e2_4_2_a/manifests')
APPROVED={'f60e537e495363cd7db29663c9c521f6159313939ab2e2364f65cfe25b3d7994',
          '3c7a7e26a418ec7c3244d1a6890647596ddb9b792f1347bd7d095db56b919240',
          '8988280820035834abb64f53819f6d0f00d5d7da35fc82fdf2222e707aea8631'}
def load(path):
    return json.loads(path.read_bytes())

def guard(folder,end):
    check(not (folder/'cancel').exists(),'Cancelled')
    check(time.time()<end,'Deadline')
    check(shutil.disk_usage(folder).free>=12<<30,'Disk reserve')
    import psutil
    proc=psutil.Process()
    rss=sum(p.memory_info().rss for p in [proc,*proc.children()])
    check(rss<2<<30,'Sampled worker memory')
    return rss

def window(args):
    w,path,folder,threads,end=args
    peak=0
    def tick(*_):
        nonlocal peak
        if not _ or time.monotonic()-tick.last>.25:
            peak=max(peak,guard(folder,end))
            tick.last=time.monotonic()
    tick.last=0
    tick()
    check(path.stat().st_size<=4<<30,'Source size limit')
    check(svc.digest(path)==w['sha'],'Provenance conflict')
    scope=Scope(start=w['start'],count=w['count'])
    def batches():
        return (ev for ev,_ in stream.windows(path,scope,tick))
    ids=[[e.entry,e.run,e.lumi,e.number,list(e.counts)] for batch in batches() for e in batch]
    binding=b'MI42',w['sha'],bytes.fromhex(w['policy']),w['start']
    dest=folder/sha(canonical(w))
    dest.mkdir(exist_ok=True)
    completed=(dest/'record.json').exists()
    if completed:
        previous=load(dest/'record.json')
        for method in METHODS:
            check(svc.digest(dest/(method+'.mw'))==previous['methods'][method]['sha'],'Damaged completion')
    rec=dict(window=w,methods={},events=ids)
    times={}
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        native=stream.Persistent(dict(temp=temp,threads=threads,memory=1024),tick)
        try:
            for method in METHODS:
                tick()
                start=time.perf_counter()
                meta=dict(w,method=method)
                target=dest/(method+'.mw')
                if not completed:
                    if method in ('strict','lossless'):
                        func=search.fast_encode if method=='strict' else mixed_encode.encode
                        opts={} if method=='strict' else dict(variant='lossless')
                        payload=func(batches(),scope.count,'1',tick,native,binding=binding,**opts)[0]
                    else:
                        header=dict(source=w['sha'],method=method,scope=asdict(scope),version=svc.VERSION)
                        buf=bytearray(svc.MAGIC+json.dumps(header,separators=(',',':')).encode()+b'\n')
                        for ev,p in stream.windows(path,scope,tick):
                            part=svc.encode_block(ev,p,method,scope.guarantees(),w['sha'],native)
                            buf.extend(svc.U.pack(len(part))+part)
                            check(len(buf)<=LIMIT,'Payload limit')
                        payload=bytes(buf)
                    commit(target,frame(meta,payload),tick)
                before=time.perf_counter()
                payload=read(target,meta)
                row=dict(bytes=target.stat().st_size,inner=len(payload),sha=svc.digest(target))
                if method in ('strict','lossless'):
                    diag=Diagnostics()
                    h=hashlib.sha256()
                    def visit(e,f,kind):
                        h.update(canonical([e.entry,f.codes.hex(),f.points,kind]))
                        diag.visit(e,f,kind)
                    count,tol,contract,_=mxb._decode(payload,binding)
                    check((count,tol,contract)==(scope.count,'1','strict'),'Scope')
                    stats=mixed_audit.audit(payload,batches(),tick,native,visit,binding=binding)
                    if method=='lossless':
                        check(stats['canonical']==0,'Lossless control')
                    row.update(stats={k:v for k,v in stats.items() if not k.endswith('_s')},
                        decoded=h.hexdigest(),fallback=stats['whole'],migration=diag.migration,
                        undefined=diag.undefined,max_errors={k:max(v) for k,v in diag.errors.items() if v})
                else:
                    tmp=Path(temp)/'audit'
                    tmp.write_bytes(payload)
                    result=svc.readback(tmp,path,scope,'external',tick,True,native)
                    check(result['method']==method and result['scope']==asdict(scope),'Method alignment')
                    row.update(fallback=sum(bool(sum(x['counts'])) and x['native_hex'] is not None
                                            for x in result['records']))
                check(read(target,meta)==payload,'Record changed')
                rec['methods'][method]=row
                now=time.perf_counter()
                times[method]=[now-start,now-before]
        finally:
            native.close()
    check(svc.digest(path)==w['sha'],'Source changed')
    commit(dest/'record.json',canonical(rec),tick)
    return rec,dict(times=times,peak=peak)

def commit(path,data,tick):
    if path.exists():
        check(path.read_bytes()==data,'Conflicting completion')
    else:
        publish(path,data,tick)

def run(plan,folder,paths,dry=True,jobs=1,threads=2):
    check(1<=jobs<=2 and 1<=threads and jobs*threads<=8,'Worker budget')
    validate(plan)
    index=registry(load(HERE/'policies.json'),APPROVED)
    for w in plan:
        check(select(w,index) and w['start']+w['count']<=1000,
              'Quarantined, preserve original without interpretation')
    if dry:
        return dict(windows=len(plan),events=sum(x['count'] for x in plan))
    start=time.time()
    end=start+86400
    check(sum(paths[k].stat().st_size for k in {w['sha'] for w in plan})<=12<<30,'Local cache budget')
    commit(folder/'plan.json',canonical(plan),lambda:guard(folder,end))
    with tempfile.TemporaryDirectory(dir=folder) as stage:
        db=sqlite3.connect(Path(stage)/'ids')
        try:
            db.execute('create table seen(run,lumi,event,primary key(run,lumi,event))')
            for w in plan:
                src=paths[w['sha']]
                check(src.stat().st_size<=4<<30,'Source size limit')
                check(svc.digest(src)==w['sha'],'Wrong source')
                for ev,_ in stream.windows(src,Scope(start=w['start'],count=w['count']),lambda *_:guard(folder,end)):
                    for e in ev:
                        try:
                            unique(db,[e])
                        except sqlite3.IntegrityError as exc:
                            raise ValueError(('Duplicate',w,e.entry,e.run,e.lumi,e.number)) from exc
        finally:
            db.close()
    totals=[]
    logs=[]
    hashes=[]
    with ProcessPoolExecutor(jobs) as pool:
        for i in range(0,len(plan),jobs):
            for r,log in pool.map(window,[(w,paths[w['sha']],folder,threads,end) for w in plan[i:i+jobs]]):
                hashes.append(sha(canonical(r)))
                logs.append(log)
                totals.append(summary(r))
    from benchmarks.scale.design import analyse
    for w,expected in zip(plan,hashes,strict=True):
        d=folder/sha(canonical(w))
        check(svc.digest(d/'record.json')==expected,'Changed record')
        for name,row in load(d/'record.json')['methods'].items():
            check(svc.digest(d/(name+'.mw'))==row['sha'],'Changed window')
    result=dict(records=hashes,analysis=analyse(totals,plan))
    commit(folder/'complete.json',canonical(result),lambda:guard(folder,end))
    publish(folder/(uuid.uuid4().hex+'.log'),canonical(dict(jobs=jobs,threads=threads,logs=logs,wall=time.time()-start)))
    return result

def summary(rec):
    m=rec['methods']
    return dict(window=rec['window'],sizes={k:v['bytes'] for k,v in m.items()},
                old=m['px_fast']['fallback'],new=m['strict']['fallback'])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('plan',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--source',action='append',default=[])
    parser.add_argument('--jobs',type=int,default=1)
    a=parser.parse_args()
    plan=[]
    try:
        plan=load(a.plan)
        if a.out:
            a.out.mkdir(parents=True,exist_ok=True)
        print(run(plan,a.out,{k:Path(v) for k,v in (s.split('=',1) for s in a.source)},
                  not a.out,a.jobs))
    except Exception as exc:
        if a.out:
            pending=[w for w in plan if not (a.out/sha(canonical(w))/'record.json').exists()]
            publish(a.out/(uuid.uuid4().hex+'.failure'),canonical(dict(plan=str(a.plan),pending=pending,error=repr(exc))))
        raise
