from .common import *
from .audit import pairs
from .codec import unframe
from physcompress.atlas import mxb,mixed_audit,search
from physcompress.atlas.mixed_obs import Diagnostics
from physcompress.atlas.container import batches
from physcompress.atlas.windows42 import frame
from studio.stream import Persistent
import tempfile
from collections import Counter


def run(events,w,tol):
    binding=b"MI42",w["sha"],bytes.fromhex(w["policy"]),w["start"]
    def groups():
        for i in range(0,len(events),64):
            seq=events[i:i+64]
            for sl in batches(seq):
                yield seq[sl]
    noop=lambda *_:None
    with tempfile.TemporaryDirectory() as tmp:
        worker=Persistent(dict(temp=tmp,threads=1,memory=1024),noop)
        try:
            t=now()
            payload,_,timing,_=search.fast_encode(groups(),len(events),tol,noop,worker,binding=binding)
            blob=frame(dict(w,method="strict"),payload)
            enc=now()-t
            t=now()
            meta,restored=unframe(blob)
            n,level,scope,blocks=mxb._decode(restored,binding)
            check(n==len(events) and level==tol and scope=="strict","scope")
            for frames,_ in blocks:
                pass
            dec=now()-t
            t=now()
            diag=Diagnostics()
            mx=Counter()
            def visit(e,f,kind):
                diag.visit(e,f,kind)
                if kind!="undefined":
                    pairs([mixed_audit.original(k,v) for k,v in mxb.flat(e)],
                          [(*v,mxb.MU) if len(v)==3 else v for v in f.rows],mx)
            s=mixed_audit.audit(restored,groups(),noop,worker,visit,binding=binding)
            seconds=now()-t
            s.update(mx)
            st={k:v for k,v in s.items() if not k.endswith("_s")}
            if tol=="1" and w["stratum"]!="development":
                original=json.loads((A3/"verification"/(sha(canonical(w))+".json")).read_bytes())
                check(original["methods"]["strict"]["sha"]==sha(blob),"MXB drift")
            return dict(size=len(blob),enc=enc,dec=dec,audit=seconds,stats=st,parts=dict(numeric=len(payload)),
                        max_errors={k:max(v,default=0) for k,v in diag.errors.items()},
                        migration=diag.migration,undefined=diag.undefined,digest=sha(blob),
                        internal=dict(timing))
        finally:
            worker.close()
