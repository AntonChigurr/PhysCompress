"""Repeated independent standalone calls after screening."""
from dev234 import *
from physcompress import experimental as x
from functools import partial


def selected(events,g,style='fast',strategy='bounded'):
    return x.encode(events,g,style=style,strategy=strategy,layout=2,size=64)


if __name__=='__main__':
    log=[]
    for name in ('ordinary','stress','excluded','factorial'):
        for tol in TOLS if name=='ordinary' else TOLS[:1]:
            if name=='excluded':
                for m in ('scalar-hybrid','hybrid'):
                    log.extend(measure(name,tol,m,baseline(m),1))
            for method,fn in [('matched',partial(selected,style='scalar')),('combined',selected),
                              ('refined',partial(selected,strategy='discrete'))]:
                log.extend(measure(name,tol,method,fn,4 if name=='ordinary' else 1))
                save(OUT/'final.csv',log)
