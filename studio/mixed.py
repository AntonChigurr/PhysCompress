"""MXB1 worker dispatch. Verification requires the bound original file."""
from dataclasses import asdict
from collections import Counter
from pathlib import Path
import tempfile,time
from physcompress.atlas.mxb import TOKEN,MAGIC,LIMIT,decode,check
from physcompress.atlas.mixed_encode import encode
from physcompress.atlas.mixed_audit import audit
from physcompress.atlas.mixed_obs import Diagnostics
from .models import Scope
from .stream import windows

def is_mixed(path):
    with path.open('rb') as f:
        return f.read(4)==MAGIC

def process(req,tick,native):
    from .services import digest,publish,peak,provenance
    start=time.perf_counter()
    mode=req['mode']
    dest=Path(req['artifact'])
    path=Path(req['source'])
    scope=Scope(**req['scope'])
    writing=mode=='compress'
    info={} if mode=='decode' else provenance(path)
    check(not info or info['sha256']==TOKEN,'MXB1 requires the bound 80001 file')
    def source():
        return (events for events,_ in windows(path,scope,tick))
    costs={}
    timing={}
    promotions=[]
    records=[]
    diag=Diagnostics()
    def record(f):
        x=f.event
        records.append(dict(entry=x.entry,run=x.run,lumi=x.lumi,event=x.number,counts=x.counts,
            selected_MeV=f.rows,escape_codes=list(f.codes),met_hex=x.auxiliary.hex(),
            derived_muon_MeV=105.6583715,canonical=f.points))
    with tempfile.TemporaryDirectory(dir=req['temp']) as folder:
        tmp=Path(folder)/'candidate'
        if writing:
            check(scope==Scope(count=scope.count,tol=scope.tol),'MXB1 uses prefix, all groups, 64-event blocks and frozen caps')
            level=req.get('experiment','combined')
            if level=='accepted' or req.get('backend')!=3:
                blob,costs,timing,promotions=encode(source(),scope.count,scope.tol,tick,native)
            else:
                from physcompress.atlas.search import fast_encode
                blob,costs,timing,promotions=fast_encode(source(),scope.count,scope.tol,tick,native,level)
            tmp.write_bytes(blob)
            check(tmp.read_bytes()==blob,'Candidate file mismatch')
        else:
            check(dest.stat().st_size<=LIMIT+65536,'File limit')
            blob=dest.read_bytes()
        n,tol,contract,blocks=decode(blob)
        scope=Scope(count=n,tol=tol)
        def visit(e,f,kind):
            if mode=='analysis':
                diag.visit(e,f,kind)
            if not writing:
                record(f)
        t=time.perf_counter()
        if mode=='decode':
            stats=Counter()
            for batch,payload in blocks:
                tick(len(records),n,'Decoding MXB1')
                if native:
                    native.compare(payload,[(None,f.points,f.mask,{}) for f in batch])
                for f in batch:
                    record(f)
                    stats['objects']+=len(f.codes)
        else:
            stats=audit(blob,source(),tick,native,visit)
            check(digest(path)==TOKEN,'Source changed')
        elapsed=time.perf_counter()-t
        coverage={k:stats[k] for k in ('canonical','escaped','derived','signed_objects','whole','mixed','causal',
                                       'signed','absolute','selected','undefined','SS','SE','EE')}
        original=stats['objects']*16-4*(stats['derived'] if info else sum(x['counts'][1] for x in records))
        size=len(blob)
        row=dict(method='mxb1',events=n,objects=stats['objects'],bytes=size,original=original,
            ratio=original/size,physical=stats['causal']+stats['signed'],lossless=stats['whole'],
            pairs=stats['pairs'],bits_object=8*size/max(1,stats['objects']),saving_pct=0,
            encode_s=t-start,verify_s=elapsed,decode_s=stats['decode_s'],events_s=n/(time.perf_counter()-start),
            peak_MiB=peak()/2**20)
        result=dict(row,format='MXB1',table=[row],representation='Native escapes + bounded PX5',scope=asdict(scope),
            artifact=str(dest),artifact_sha256=digest(tmp if writing else dest),provenance=info,source_hash=TOKEN,
            status='Decoded only' if not info else 'MXB1 audited • '+contract,
            records=records,accounting=costs or {'complete':size},unsupported=coverage,coverage=coverage,
            errors={k:v for k,v in stats.items() if k.startswith('max_')},series=dict(diag.series),
            migration=dict(diag.migration),contract=contract,timing=timing,promotions=promotions,measurements=dict(stats))
        if not writing:
            check(dest.read_bytes()==blob,'Artifact changed during readback')
        if writing:
            publish(tmp,dest,tick)
        return result
