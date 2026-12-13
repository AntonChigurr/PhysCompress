"""Real CLI, worker and source parity checks. No network access."""
import sys,os,struct,tempfile,json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from studio import stream,services
from studio.models import Scope
from physcompress.verify_massive import Guarantees
from physcompress.atlas.ingest import research
from contextlib import closing

def fails(fn,types=(ValueError,)):
    try:
        fn()
    except types:
        return
    raise AssertionError('unexpected success')

def frame(h,body=b''):
    b=json.dumps(h).encode()
    return struct.pack('<I',len(b))+b+body

def main(exe,d):
    os.environ['PHYSCOMPRESS_NATIVE']=str(exe)
    def open_worker(threads=1,tick=lambda *_:None):
        return closing(stream.Persistent(dict(temp=d,memory=512,threads=threads),tick))
    g=Guarantees()
    points=[[(1.,-0.,.25,0.),(2.,1.,0.,.125)]]*65
    payload=dict(unit='GeV',events=points)
    def run(threads):
        with open_worker(threads) as w:
            first=w.encode(points,g,'px_fast')
            fails(lambda:w.invoke('decompress',b'bad'))
            assert first==w.encode(points,g,'px_fast')
            w.invoke('verify',payload,g,comparison=first)
            assert w.results[-1]['exact']['pairs']==65
            return first
    with ThreadPoolExecutor(2) as pool:
        assert len(set(pool.map(run,[1,2,4,8])))==1
    print('isolation, concurrency, order, recovery and thread parity passed')
    with open_worker() as w:
        w.proc.kill()
        w.proc.wait()
        fails(lambda:w.invoke('compress',payload,g),(OSError,ValueError,struct.error))
    run(1)
    from benchmarks.scale.stress import exercise
    with open_worker() as w:
        fails(lambda:w.invoke('signed',b'bad',g))
        assert exercise(w)['events']==98
    h=dict(id=1,protocol=2,length=4,comparison=0,command='compress',schema='f64le',config={})
    for msg in (b'\x01',struct.pack('<I',65537),frame(h,b'xxx'),frame(dict(h,id=0)),
                frame(dict(h,length=stream.LIMIT+1)),frame(h,b'\0'*4)*2):
        r=subprocess.run([str(exe),'serve'],input=msg,capture_output=True,timeout=10)
        assert r.returncode==2
    with open_worker() as w:
        fails(lambda:w.invoke('compress',dict(events=[[(1.,1.,1.,-0.)]]),g))
        w.req['memory']=0
        fails(lambda:w.invoke('compress',payload,g))
    print('crash/restart, framing, negative mass zero and limits passed')
    large=dict(events=[points[0]*64]*128)
    with open_worker() as w:
        blob=w.invoke('compress',large,g)
    def stop(*args):
        raise InterruptedError()
    for cmd in ['verify','compress']:
        with open_worker(tick=stop) as w:
            fails(lambda:w.invoke(cmd,large,g,comparison=blob if cmd=='verify' else None),(InterruptedError,))
    with open_worker() as w:
        w.timeout=.001
        fails(lambda:w.invoke('compress',large,g),(TimeoutError,))
    assert not list(d.iterdir())
    a,b=d/'in',d/'out'
    a.write_bytes(b'original')
    fails(lambda:services.publish(a,b,stop),(InterruptedError,))
    assert list(d.iterdir())==[a]
    services.publish(a,b,lambda *_:None)
    fails(lambda:services.publish(a,b,lambda *_:None))
    assert b.read_bytes()==a.read_bytes()
    print('cancellation, timeout, cleanup and atomic publication passed')
    if len(sys.argv)>2:
        path=Path(sys.argv[2])
        def batches(scope):
            return stream.windows(path,scope,lambda *_:None)
        ref=research(path)
        output=[e for batch,_ in batches(Scope(count=1000)) for e in batch]
        assert len(output)==len(ref)==1000
        for x,y in zip(output,ref):
            assert (x.entry,x.run,x.lumi,x.number,x.counts,x.native,x.auxiliary)==(
                y.entry,y.run,y.lumi,y.number,y.counts,y.native,y.auxiliary)
        assert next(batches(Scope(start=11,count=2,groups='0001')))[0][0].native==ref[11].groups[3].tobytes()
        from unittest.mock import patch
        from types import SimpleNamespace
        gen=batches(Scope(count=128))
        next(gen)
        with patch.object(Path,'stat',return_value=SimpleNamespace(st_ino=0,st_size=0,st_mtime_ns=0)):
            fails(lambda:next(gen))
        print('1000 exact records, range, collection and source invalidation passed')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        main(Path(sys.argv[1]).resolve(),Path(d))
