"""Single-owner worker and bounded, read-only source windows."""
import json,os,struct,subprocess,tempfile,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,TimeoutError as FutureTimeout
import numpy as np
import awkward as ak
import uproot
from physcompress.atlas.ingest import check,Event,INFO,MET,NAMES,FIELDS,WIDTH,align
from physcompress.atlas.conversion import project
from physcompress.atlas.container import batches
from .native import Native,rational

U=struct.Struct('<I')
P=struct.Struct('<4d')
LIMIT=128<<20

def pack(events):
    data=bytearray(U.pack(len(events)))
    for event in events:
        data.extend(U.pack(len(event)))
        for p in event:
            data.extend(P.pack(*p))
    return data

def receive(pipe,seq):
    size=U.unpack(pipe.read(4))[0]
    check(0<size<=65536,'Header limit')
    meta=json.loads(pipe.read(size))
    n=meta['length']
    check(meta['protocol']==2 and meta['id']==seq and type(n)==int and 0<=n<=LIMIT,'Frame mismatch')
    data=pipe.read(n)
    check(len(data)==n,'Short response')
    return meta,data

class Persistent(Native):
    timeout=180
    def __init__(self,req,tick):
        super().__init__(req,tick)
        self.variant=req.get('variant','combined')
        self.seq=0
        self.temp=tempfile.TemporaryDirectory(dir=req['temp'])
        self.cancel=Path(self.temp.name)/'cancel'
        self.io=ThreadPoolExecutor(1)
        start=time.perf_counter()
        try:
            self.proc=subprocess.Popen([str(self.exe),'serve'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            check(self.io.submit(receive,self.proc.stdout,0).result(10)[0]['ready'],'Worker unavailable')
            self.launch=time.perf_counter()-start
        except BaseException:
            self.close()
            raise

    def close(self):
        p=getattr(self,'proc',None)
        if p:
            if p.poll() is None:
                try:
                    if self.cancel.exists():
                        # Give the reader a chance to drain the cancellation response.
                        import concurrent.futures
                        if concurrent.futures.wait([self.io.submit(lambda:None)],timeout=1).not_done:
                            p.kill()
                    p.stdin.close()
                    p.wait(1)
                except (OSError,subprocess.TimeoutExpired):
                    p.kill()
                    p.wait()
            for pipe in (p.stdout,p.stdin):
                try:
                    pipe.close()
                except OSError:
                    pass
            self.proc=None
        self.io.shutdown()
        self.temp.cleanup()

    def exchange(self,header,data,other):
        pipe=self.proc.stdin
        pipe.write(U.pack(len(header)))
        pipe.write(header)
        pipe.write(data)
        pipe.write(other)
        pipe.flush()
        updates=[]
        while True:
            r,out=receive(self.proc.stdout,self.seq)
            if 'progress' not in r:
                r['progress']=updates
                return r,out
            updates.append([r['progress'],r['total']])

    def invoke(self,cmd,payload,g=None,style='fast',comparison=None):
        t=time.perf_counter()
        self.seq+=1
        if isinstance(payload,bytes):
            schema,data='blob',payload
        elif 'events' in payload and self.variant!='persistent':
            schema,data='f64le',pack(payload['events'])
        else:
            schema,data='json',json.dumps(payload,allow_nan=False).encode()
        other=comparison or b''
        check(len(data)+len(other)<=LIMIT,'Worker payload limit')
        cfg=dict(cancel=str(self.cancel),style=style,atlas_canonical=True,threads=self.req.get('threads',1),
                 compact=self.variant not in ('persistent','binary','source'))
        if g:
            cfg.update(epsilon=rational(g.epsilon),factor=rational(g.energy_factor),slope=rational(g.x_cap))
        header=json.dumps(dict(protocol=2,id=self.seq,command=cmd,schema=schema,config=cfg,
                               length=len(data),comparison=len(other))).encode()
        check(len(header)<=65536,'Request header')
        sent=time.perf_counter()
        job=self.io.submit(self.exchange,header,data,other)
        try:
            while not job.done():
                try:
                    job.result(.08)
                except FutureTimeout:
                    self.tick(0,0,'Persistent '+cmd)
                    if time.perf_counter()-sent>self.timeout:
                        raise TimeoutError('Native timeout')
            r,out=job.result()
        except BaseException:
            self.cancel.touch()
            self.close()
            raise
        check(r['code']==0,r.get('error','Native error'))
        check(r['peak']<=self.req['memory']*2**20,'Native working set exceeded')
        r.update(command=cmd,threads=cfg['threads'],schema=schema,pack_s=sent-t,
                 exchange_s=time.perf_counter()-sent,launch_s=self.launch if self.seq==1 else 0)
        self.results.append(r)
        self.tick(1,1,'Persistent '+cmd+' completed')
        return out

def branches(tree,spec,a,n):
    return tree.arrays(list(spec),entry_start=a,entry_stop=a+n,library='ak',how=dict)

def records(data,cols,met,a,n,flags):
    check(all(len(x)==n for x in data.values()),'Window length')
    def column(keys):
        arrays=[data[k] for k in keys]
        offsets=np.cumsum([0]+align(arrays))
        flat=np.column_stack([ak.to_numpy(ak.flatten(x)) for x in arrays]).astype('<f4',copy=False)
        flat.flags.writeable=False
        return [flat[i:j] for i,j in zip(offsets,offsets[1:])]
    groups=[column(keys) for keys in cols]
    align([data[k] for k in met])
    aux=[ak.to_list(data[k]) for k in met[-2:]]
    identity=[ak.to_numpy(data[INFO+k]) for k in ('runNumber','lumiBlock','eventNumber')]
    result=[]
    for i,soft in enumerate(column(met[:3])):
        side=bytearray(U.pack(len(soft)))
        for term,source,name in zip(soft,aux[0][i],aux[1][i],strict=True):
            key=name.encode()
            side.extend(term.tobytes()+struct.pack('<QH',source,len(key))+key)
        selected=tuple(g[i] if flag=='1' else g[i][:0] for flag,g in zip(flags,groups))
        result.append(Event(a+i,*(int(x[i]) for x in identity),selected,bytes(side)))
    return result

def windows(path,scope,tick,prefetch=False):
    stat=path.stat()
    with uproot.open(path,num_workers=1,array_cache=None) as f:
        tree=f['CollectionTree']
        check(tree.num_entries>=scope.start+scope.count,'Short file')
        cols=[[f"Analysis{name}AuxDyn.{key}" for key in FIELDS[:w]] for name,w in zip(NAMES,WIDTH)]
        met=[MET+k for k in ("mpx","mpy","sumet","source","name")]
        spec={k:"std::vector<float>" for k in sum(cols,[])+met[:3]}
        spec.update({met[3]:"std::vector<uint64_t>",met[4]:"std::vector<std::string>",
                     INFO+"runNumber":"uint32_t",INFO+"eventNumber":"uint64_t",INFO+"lumiBlock":"uint32_t"})
        for key,t in spec.items():
            check(tree[key].typename==t,'Schema '+key)
        with ThreadPoolExecutor(1) as pool:
            pending=None
            for i in range(0,scope.count,scope.block):
                tick(i,scope.count,'Reading source window')
                current=path.stat()
                check((current.st_ino,current.st_size,current.st_mtime_ns)==(stat.st_ino,stat.st_size,stat.st_mtime_ns),'Source changed')
                a=scope.start+i
                n=min(scope.block,scope.count-i)
                data=pending.result() if pending else branches(tree,spec,a,n)
                if prefetch and i+n<scope.count:
                    pending=pool.submit(branches,tree,spec,a+n,min(scope.block,scope.count-i-n))
                events=records(data,cols,met,a,n,scope.groups)
                for sl in batches(events):
                    batch=events[sl]
                    yield batch,[project(e)[0] for e in batch]
