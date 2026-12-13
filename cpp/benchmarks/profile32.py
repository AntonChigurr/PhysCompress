"""Instrument the real Studio worker in a fresh interpreter."""
import time
start=time.perf_counter()
import sys,json,os
from pathlib import Path
from collections import Counter
from contextlib import contextmanager
for var in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):
    os.environ[var]='1'
from studio.workers import worker
from studio import services as s,native as a
from physcompress.atlas import ingest
import uproot,subprocess
base=Path(sys.argv[1])
totals=Counter(imports=time.perf_counter()-start)
import threading
stack=[]
@contextmanager
def span(name):
    t=time.perf_counter()
    stack.append(0.)
    try:
        yield
    finally:
        d=time.perf_counter()-t
        totals[name]+=d-stack.pop()
        if stack:
            stack[-1]+=d

def instrument(obj,k,name):
    fn=getattr(obj,k)
    def call(*args,**kw):
        if threading.current_thread()!=threading.main_thread():
            return fn(*args,**kw)
        with span(name):
            return fn(*args,**kw)
    setattr(obj,k,call)

for obj,names in [(s,'research:records project:conversion external:Arb verify:Fraction publish:publish digest:hash encode_block:policy unpack:decode candidate:PCS1 readback:readback'),
                  (s.at,'encode:AT1 decode:AT1_read'),(a,'verify:Fraction'),(ingest,'branches:schema align:schema'),
                  (uproot,'open:ROOT_open'),(uproot.behaviors.TBranch.HasBranches,'arrays:branches'),
                  (subprocess.Popen,'__init__:launch'),(a.Native,'invoke:CLI'),
                  (json,'dumps:JSON_write loads:JSON_read'),(Path,'write_bytes:temp_write read_bytes:temp_read'),
                  (s.tempfile,'mkdtemp:temp_create')]:
    for pair in names.split():
        instrument(obj,*pair.split(':'))
if hasattr(s,'stream'):
    for k in ('records','branches','project'):
        instrument(s.stream,k,dict(records='records',branches='branches',project='conversion')[k])
    instrument(s.stream.Persistent,'invoke','pipe')
with span('worker'):
    code=worker(base)
(base/'profile').write_text(json.dumps(dict(start=start,cpu=time.process_time(),**totals)))
sys.exit(code)
