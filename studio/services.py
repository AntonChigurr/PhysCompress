"""Block adapter. Workers alone import numerical dependencies."""
from collections import Counter,defaultdict
from dataclasses import asdict,replace
import hashlib,json,math,os,struct,time,tempfile,statistics
from pathlib import Path
import uproot
from physcompress.atlas import container as at
from physcompress.atlas.ingest import check,research
from physcompress.atlas.conversion import project,export,external
from physcompress.atlas.observables import observables
from physcompress import massive,experimental as px
from physcompress.verify_massive import verify
from .models import Scope,RES,METHODS,GROUPS
from . import VERSION,stream

clock=time.perf_counter
CERN=json.loads((RES/'80001.json').read_bytes())
LOSS=('native','shuffle','columns')
PACK=('px_fast','px_scalar','v4_scalar','v4_geo')
MAGIC=b'PCS1'
U=struct.Struct('<I')

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def peak():
    if os.name=='nt':
        import ctypes as c
        data=(c.c_size_t*12)()
        c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1),c.byref(data),c.sizeof(data))
        return data[1]
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024

def root(path):
    with path.open('rb') as f:
        return f.read(4)==b'root'

def provenance(path):
    token=digest(path)
    info=dict(source=str(path),source_bytes=path.stat().st_size,sha256=token)
    if token==CERN['sha256']:
        info.update(doi=CERN['doi'],url=CERN['url'])
    return info

def windows(path,scope,tick):
    atlas=root(path)
    data=None if atlas else massive.read(path)
    if data is not None:
        check(len(data)>=scope.start+scope.count,'Short canonical dataset')
    for i in range(0,scope.count,scope.block):
        tick(i,scope.count,'Reading selected events')
        n=min(scope.block,scope.count-i)
        a=scope.start+i
        if atlas:
            events=research(path,n,a)
            events=[replace(e,groups=tuple(g if flag=='1' else g[:0] for flag,g in zip(scope.groups,e.groups))) for e in events]
            for sl in at.batches(events):
                batch=events[sl]
                yield batch,[project(e)[0] for e in batch]
        else:
            batch=[]
            for e in data[a:a+n]:
                check(len(e)<=256,'Canonical event exceeds Alpha limit')
                if batch and sum(map(len,batch))+len(e)>4096:
                    yield None,batch
                    batch=[]
                batch.append(e)
            yield None,batch

def encode_block(events,p,method,g,token,native=None):
    if native:
        check(method not in ('v4_scalar','v4_geo'),'v4 encoding requires Python reference')
        if events is None:
            return native.encode(p,g,method)
        if method in LOSS:
            return native.lossless(events,method,token)
    if events is None:
        check(method in PACK,'Native controls require PHYSLITE')
        if method.startswith('px'):
            blob=px.encode(p,g,style=method[3:],strategy='discrete',layout=2,size=64,portfolio=False)[0]
        else:
            blob=at.old.encode(p,g,'hybrid' if method=='v4_geo' else 'scalar-hybrid',True,32)[0]
        return blob
    active=list(p)
    while True:
        blob=at.encode(events,active,method,g,token,native.encode if native else None)[0]
        if method in LOSS:
            return blob
        changed=False
        for i,(_,q,_,_) in enumerate(at.decode(blob)[2]):
            if q is None:
                continue
            try:
                ok=external(rows(events[i]),p[i],q,[export(x) for x in q],g)[0]=='pass'
            except (ArithmeticError,ValueError):
                ok=False
            if not ok:
                active[i]=None
                changed=True
        if not changed:
            return blob

def rows(e):
    return [tuple(map(float,r)) for group in e.groups for r in group]

def unpack(blob):
    bare=at.v4.unwrap(blob)
    if bare.startswith(b'AT1'):
        method,token,items,_=at.decode(blob)
        return method,token,items,bare
    points,masks,records,version=px.decode(blob)
    check(version in (4,5),'Expected PHYC v4 or PX5')
    return ('PX5' if version==5 else 'PHYC v4'),None,list(zip([None]*len(points),points,masks,records,strict=True)),bare

def frames(path):
    with path.open('rb') as f:
        if f.read(4)!=MAGIC:
            check(path.stat().st_size<=128*1024**2,'Large legacy file')
            yield {},path.read_bytes(),0
            return
        line=f.readline(4096)
        check(line.endswith(b'\n'),'Header length')
        meta=json.loads(line)
        extra=4+len(line)
        while size:=f.read(4):
            n=U.unpack(size)[0]
            check(0<n<=128*1024**2,'Block length')
            blob=f.read(n)
            check(len(blob)==n,'Truncated block')
            yield meta,blob,extra+4
            extra=0

def inspect(path):
    info=provenance(path)
    if root(path):
        with uproot.open(path) as f:
            trees={k:dict(entries=f[k].num_entries,types=f[k].typenames())
                   for k,c in f.classnames(cycle=False).items() if c=='TTree'}
            t=trees.get('CollectionTree',{})
            info.update(format='ROOT '+f.file.root_version,trees=trees,entries=t.get('entries',0),
                        units='Selected PHYSLITE only • MeV / radians • pseudorapidity',
                        missing=[g+'.'+v for g in GROUPS for v in ('pt','eta','phi','m','e')
                                 if 'Analysis'+g+'AuxDyn.'+v not in t.get('types',{})])
            return info
    if path.suffix.lower()=='.json':
        raw=json.loads(path.read_bytes())
        if raw.get('sha256')==CERN['sha256'] and raw.get('url')==CERN['url']:
            return dict(info,format='CERN manifest • 80001',download=CERN['source']['size'])
        data=massive.read(path)
        return dict(info,format='Canonical GeV • q x y μ',entries=len(data),objects=sum(map(len,data)))
    from .mixed import is_mixed,decode,LIMIT
    if is_mixed(path):
        check(path.stat().st_size<=LIMIT+65536,'MXB1 size')
        n,tol,contract,blocks=decode(path.read_bytes())
        return dict(info,format='MXB1',entries=n,objects=sum(len(f.codes) for block,_ in blocks for f in block),
                    status='Decoded only',contract=contract,tol=tol)
    return dict(info,**readback(path,None,None,'decode',lambda *a:None))

def measure(series,changes,e,before,after):
    a,first=observables(before,e.counts)
    b,last=observables(after,e.counts)
    for k in a:
        check(len(a[k])==len(b[k]),'Undefined observable changed')
        series[k].extend(zip(a[k],b[k]))
    for key,x in first.items():
        y=last[key]
        changes[key]['undefined' if None in (x,y) else 'both' if x and y else 'neither' if not x and not y else 'into' if y else 'out']+=1

def readback(path,source,scope,mode,tick,detail=True,native=None,pipeline=None):
    physical=loss=objects=n=pairs=original=0
    cost=Counter()
    metrics=Counter()
    reasons=Counter()
    records=[]
    series=defaultdict(list)
    changes=defaultdict(Counter)
    decode_s=verify_s=0
    token=digest(source) if source else None
    iterator=None
    full=mode in ('external','compress','benchmark','analysis')
    for index,(meta,blob,extra) in enumerate(pipeline if pipeline is not None else frames(path)):
        if index==0:
            if meta:
                check(meta['method'] in LOSS+PACK,'Unsupported method')
                scope=Scope(**meta['scope'])
                if source:
                    check(meta['source']==token,'Original file hash mismatch')
            if source:
                check(scope is not None,'Supply original scope')
                iterator=windows(source,scope,tick) if pipeline is None else None
                g=scope.guarantees()
        tick(n,scope.count if scope else 0,'Decoding and checking blocks')
        t=clock()
        kind,stored,items,bare=unpack(blob)
        decode_s+=clock()-t
        if meta:
            check((stored is not None and kind==meta['method'] and stored==meta['source']) or
                  (stored is None and kind==('PX5' if meta['method'].startswith('px') else 'PHYC v4')),'Header mismatch')
        if source:
            check((stored is not None)==root(source),'Original type mismatch')
            check(stored in (None,token),'AT1 source mismatch')
            if meta:
                ev,p=pipeline.current if pipeline is not None else next(iterator)
            elif index==0:
                all_windows=list(iterator)
                ev=[e for block,_ in all_windows for e in block] if stored else None
                p=[q for _,block in all_windows for q in block]
            check(len(p)==len(items) and (ev is None)==(stored is None),'Event alignment')
        if native:
            native.compare(blob,items,p if source else None,g if source else None)
        cost['envelope']+=extra
        cost['inner']+=len(bare)
        cost['wrapped']+=len(blob)+extra
        for j,(e,q,mask,rec) in enumerate(items):
            t=clock()
            if e is not None:
                cost.update(identity=20,collections=16,auxiliary=len(e.auxiliary))
                if q is None:
                    cost['native' if kind in LOSS else 'fallback']+=len(e.native)
            for k,v in rec['sections'].items():
                cost['mass' if k=='mass_payload' else 'codec_metadata' if k in ('metadata','rle_delta') else
                     'block_headers' if k=='block_header' else 'coordinates' if k in
                     ('raw_coordinates','float32','angles','energy','escape','fallback','esc_bytes','xbytes','ybytes') else 'codec_metadata']+=v
            objects+=len(q) if q is not None else sum(e.counts)
            if source:
                if ev is not None:
                    a=ev[j]
                    check((a.entry,a.run,a.lumi,a.number,a.counts,a.auxiliary)==
                          (e.entry,e.run,e.lumi,e.number,e.counts,e.auxiliary),'Identity or side stream mismatch')
                    original+=len(a.native)
                else:
                    original+=32*len(p[j])
                if q is None:
                    check(a.native==e.native,'Lossless mismatch')
                    loss+=1
                    if kind not in LOSS:
                        why=project(a)[1]
                        reasons.update([r[2] for r in why] or ['external fallback'])
                else:
                    check(p[j] is not None,'Unsupported source encoded')
                    verdict=verify([p[j]],[q],g,[mask])
                    check(verdict.accepted and all(struct.pack('<d',u[3])==struct.pack('<d',v[3])
                          for u,v in zip(p[j],q,strict=True)),'Exact verification failed')
                    pairs+=verdict.pairs
                    if e and full:
                        status,errors=external(rows(a),p[j],q,[export(r) for r in q],g)
                        check(status=='pass','External verification '+status)
                        metrics.update({k:max(v-metrics[k],0.) for k,v in errors.items()})
                        for key in errors:
                            metrics.setdefault(key,0.)
                    physical+=1
            verify_s+=clock()-t
            if detail:
                data=dict(entry=n,canonical=q)
                if e:
                    restored=rows(e) if q is None else [export(r) for r in q]
                    data.update(entry=e.entry,run=e.run,lumi=e.lumi,event=e.number,counts=e.counts,
                                selected_MeV=restored,met_hex=e.auxiliary.hex(),
                                native_hex=e.native.hex() if q is None else None)
                    if source and mode=='analysis':
                        measure(series,changes,e,rows(a),restored)
                records.append(data)
            n+=1
            check(n<=100000,'Event limit')
    check(n and (not meta or n==scope.count) and (not source or n==scope.count),'Incomplete selection')
    check(cost['wrapped']==path.stat().st_size,'Size mismatch')
    cost['headers_crc']=cost['inner']-sum(v for k,v in cost.items() if k not in ('wrapped','inner','envelope'))
    check(cost['headers_crc']>=0,'Accounting error')
    method=meta.get('method',kind)
    counts=[sum(row['counts'][i] for row in records) for i in range(4)] if stored and detail else None
    result=dict(collection_counts=counts,format='PCS1 / '+kind if meta else kind,method=method,events=n,objects=objects,
                scope=meta.get('scope',asdict(scope) if scope else 'Not stored • supply verification bounds'),
                representation='Lossless' if method in LOSS or method=='canonical' else 'Bounded lossy',
                status='Not performed' if not source else 'Losslessly preserved' if not physical else
                       'External + canonical verified' if full and stored else 'Canonical verified',
                physical=physical,lossless=loss,unsupported=dict(reasons),pairs=pairs,errors=dict(metrics),
                original=original,bytes=cost['wrapped'],accounting=dict(cost),decode_s=decode_s,verify_s=verify_s,
                records=records,series=dict(series),migration=dict(changes),source_hash=stored or meta.get('source'))
    return result

class Pipeline:
    """Capacity one. Verify the bytes read from disk before advancing the producer."""
    def __init__(self,path,target,scope,method,header,tick,native):
        self.args=path,target,scope,method,header,tick,native
        self.audit_seconds=0.

    def __iter__(self):
        path,target,scope,method,header,tick,native=self.args
        prefix=MAGIC+json.dumps(header,separators=(',',':')).encode()+b'\n'
        expected=hashlib.sha256(prefix)
        with target.open('w+b') as f:
            f.write(prefix)
            f.seek(0)
            check(f.read(len(prefix))==prefix,'Header mismatch')
            extra=len(prefix)
            for events,p in stream.windows(path,scope,tick,native.variant=="overlap"):
                self.current=events,p
                blob=encode_block(events,p,method,scope.guarantees(),header['source'],native)
                frame=U.pack(len(blob))+blob
                expected.update(frame)
                pos=f.tell()
                f.write(frame)
                f.seek(pos)
                buf=f.read(len(frame))
                check(buf==frame,'Frame mismatch')
                audit_start=clock()
                yield header,buf[4:],extra+4
                self.audit_seconds+=clock()-audit_start
                extra=0
        self.current=None
        check(digest(target)==expected.hexdigest(),'Container changed')
        check(digest(path)==header['source'],'Source changed')

def candidate(path,target,scope,method,info,tick,detail,native=None):
    start=clock()
    header=dict(source=info['sha256'],method=method,scope=asdict(scope),version=VERSION)
    if isinstance(native,stream.Persistent) and native.variant not in ('persistent','binary'):
        pipeline=Pipeline(path,target,scope,method,header,tick,native)
        r=readback(target,path,scope,'compress',tick,detail,native,pipeline)
        seconds=clock()-start-pipeline.audit_seconds
        r.update(encode_s=seconds,events_s=r['events']/seconds,peak_MiB=peak()/2**20,
                 ratio=r['original']/r['bytes'],bits_object=8*r['bytes']/r['objects'] if r['objects'] else None)
        return r
    with target.open('wb') as f:
        f.write(MAGIC+json.dumps(header,separators=(',',':')).encode()+b'\n')
        done=0
        for events,p in windows(path,scope,tick):
            tick(done,scope.count,'Encoding '+method)
            blob=encode_block(events,p,method,scope.guarantees(),info['sha256'],native)
            f.write(U.pack(len(blob))+blob)
            done+=len(p)
    seconds=clock()-start
    r=readback(target,path,scope,'compress',tick,detail,native)
    r.update(encode_s=seconds,events_s=r['events']/seconds,peak_MiB=peak()/2**20,
             ratio=r['original']/r['bytes'],bits_object=8*r['bytes']/r['objects'] if r['objects'] else None)
    return r

def publish(src,dest,tick):
    import shutil
    check(not dest.exists(),'Output exists. Choose a new path.')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
        temp=Path(f.name)
    try:
        shutil.copyfile(src,temp)
        tick(1,1,'Publishing verified output')
        os.link(temp,dest)
    finally:
        temp.unlink(missing_ok=True)

class PythonBackend:
    def run(self,req,progress):
        from contextlib import ExitStack
        with ExitStack() as stack:
            return self._run(req,progress,stack)

    def _run(self,req,progress,stack):
        job_start=clock()
        mode=req['mode']
        scope=Scope(**req['scope'])
        budget=req['memory']
        check(256<=budget<=4096 and 1<=req['workers']<=4,'Resource target')
        def tick(i,n,msg):
            progress(i,n,msg)
            check(peak()<=budget*2**20,'Peak memory target exceeded')
        tick(0,0,'Opening')
        path=Path(req['source'])
        blob=Path(req['artifact'])
        backend=req.get('backend',0)
        check(backend in (0,1,2,3),'Backend')
        native=None
        if backend and mode not in ('inspect','download'):
            from .native import Native
            if mode!='decode':
                check(root(path)==(backend>=2),'Choose Native for canonical JSON or Hybrid for ROOT')
            if backend==3:
                check(1<=req.get('threads',1)<=8 and req.get('threads',1)*req['workers']<=8,'Thread budget')
                native=stream.Persistent(req,tick)
                stack.callback(native.close)
            else:
                native=Native(req,tick)
        def annotate(r):
            r['backend']=('Python reference' if not native else
                          'Optimized persistent hybrid' if backend==3 else
                          'Hybrid • C++20 + Python ATLAS' if backend==2 else 'C++20 + Python cross-check')
            if native:
                r['native_reports']=native.results
                if backend==3:
                    r['native_seconds']=sum(v['native_wall'] for v in native.results)
                    r['python_and_io_seconds']=clock()-job_start-r['native_seconds']
                    r['exchange_seconds']=sum(v['exchange_s']-v['native_wall'] for v in native.results)

            return r
        from . import mixed
        if ((mode=='compress' and req['method']=='mxb1') or
                (mode in ('decode','canonical','external','analysis') and mixed.is_mixed(blob))):
            return annotate(mixed.process(req,tick,native))
        if mode=='download':
            import urllib.request
            dest=Path(req['cache'])/CERN['local']
            with tempfile.TemporaryDirectory(dir=req['temp']) as folder:
                tmp=Path(folder)/'download'
                size=CERN['source']['size']
                with urllib.request.urlopen(CERN['url'],timeout=30) as response,tmp.open('wb') as f:
                    while data:=response.read(262144):
                        f.write(data)
                        check(f.tell()<=size,'Download too large')
                        tick(f.tell(),size,'Downloading CERN 80001')
                check(digest(tmp)==CERN['sha256'],'Digest mismatch')
                publish(tmp,dest,tick)
            path=dest
            mode='inspect'
        if mode=='inspect':
            info=inspect(path)
            if info.get('download'):
                local=Path(req['cache'])/CERN['local']
                if local.exists():
                    check(digest(local)==CERN['sha256'],'Cached file hash mismatch')
                    return annotate(inspect(local))
            return annotate(info)
        if mode in ('decode','canonical','external','analysis'):
            source=None if mode=='decode' else path
            if mode in ('external','analysis'):
                check(root(path),'Select an original PHYSLITE ROOT file')
            r=readback(blob,source,scope,mode,tick,native=native)
            if mode in ('external','analysis'):
                check(r['records'][0].get('counts') is not None,'ATLAS container required')
            r.update(artifact=str(blob),artifact_sha256=digest(blob),provenance=provenance(path) if source else {})
            return annotate(r)
        check(mode in ('compress','benchmark'),'Unknown job')
        info=provenance(path)
        atlas=root(path)
        bench=mode=='benchmark'
        auto=req['method']=='auto'
        methods=req['methods'] if bench else ['shuffle','px_scalar','px_fast'] if auto else [req['method']]
        check(methods and all(m in (LOSS+PACK if atlas else PACK) for m in methods),'Incompatible methods')
        reps=req['reps'] if bench else 1
        check(1<=reps<=10,'Repetitions')
        table=[]
        with tempfile.TemporaryDirectory(dir=req['temp']) as folder:
            for m in methods:
                target=Path(folder)/m
                trials=[]
                for rep in range(-int(bench),reps):
                    tick(0,scope.count,f'{m} • '+('warm-up' if rep<0 else f'run {rep+1}'))
                    r=candidate(path,target,scope,m,info,tick,False,native)
                    if rep>=0:
                        trials.append(r)
                for k in ('encode_s','decode_s','verify_s','events_s'):
                    r[k]=statistics.median(t[k] for t in trials)
                r['saving_pct']=100*(1-r['bytes']/(table[0]['bytes'] if table else r['bytes']))
                table.append(r)
            best=min(table,key=lambda x:x['bytes'])
            result=dict(best,table=table,provenance=info,requested=req['method'] if not bench else methods,repetitions=reps)
            if not bench:
                winner=Path(folder)/best['method']
                result.update(artifact=str(blob),artifact_sha256=digest(winner))
                publish(winner,blob,tick)
            return annotate(result)
