"""Exclusive timers only in a dedicated measurement process."""
import json,tempfile,time,struct
from pathlib import Path
from collections import Counter
from studio import stream,native,mixed,services
from studio.models import Scope
from dataclasses import asdict
from physcompress.atlas import mixed_encode as enc,mixed_audit as aud,mxb
from flint import ctx
clock=time.perf_counter
stats=Counter()
calls=Counter()
stack=[]
seen=set()
def hook(mod,name,key):
    fn=getattr(mod,name)
    def wrapped(*a,**kw):
        label=key
        if name=='inspect_event':
            fp=a[0].entry,bytes(a[1]),tuple(struct.pack('<4d',*p) for p in a[2]),str(a[3])
            if fp in seen:
                label='repeat'
            seen.add(fp)
        if name=='convert' and a[0][-1]==mxb.MU:
            label='muon'
        if name=='external' and ctx.prec>160:
            label='refinement'
        calls[label]+=1
        stack.append(0.)
        t=clock()
        try:
            return fn(*a,**kw)
        finally:
            elapsed=clock()-t
            stats[label]+=elapsed-stack.pop()
            if label=='repeat':
                stats['nested_repeat']+=elapsed
            if stack:
                stack[-1]+=elapsed
    setattr(mod,name,wrapped)
for mod,spec in [(mixed,'process:report encode:candidate audit:final'),(services,'digest:policy publish:publish'),
    (stream,'branches:ROOT records:records project:projection'),(enc,'classify:classify convert:convert inspect_event:inspect encode_block:frame wrap:serialize'),
    (aud,'verify:Fraction external:Arb convert:convert certificate:signed'),(mxb,'massword:mass'),
    (native,'verify:writerFraction'),(stream.Persistent,'invoke:IPC')]:
    for item in spec.split():
        hook(mod,*item.split(':'))
with tempfile.TemporaryDirectory() as d:
    req=dict(source=str(next(Path('tmp/e241').glob('800*.root'))),mode='compress',method='mxb1',
        artifact=str(Path(d)/'out'),scope=asdict(Scope(count=1000)),temp=d,memory=1024,workers=1,threads=4,backend=3,experiment='accepted')
    result=services.PythonBackend().run(req,lambda *_:None)
    assert result['artifact_sha256']=='6ca0db9da105e5857330a143c9b4cd0137a3e96e2d91743098e0d7e04ea7d6b3'
    report=dict(exclusive=stats,calls=calls,native_nested=result['native_seconds'],final=result['measurements'],
                promotions=len(result['promotions']))
    print(stats,calls)
    Path('results/e2_4_2_a/profiling/original.json').write_text(json.dumps(report,indent=1)+'\n')
