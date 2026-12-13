"""Auxiliary controls. Excluded from comparison totals."""
from benchmarks.e1.generate import generate
from .trial import *
from .campaign import settings
from .mx import run
from .codec import Event,WIDTH,bridge
import ctypes as ct
import math


def geometries():
    events=[]
    cases=[]
    for i,x in enumerate(generate(json.loads(Path("configs/e1.json").read_bytes()),"development")):
        groups=[[] for _ in WIDTH]
        for j,(q,a,b) in enumerate(x.event):
            r=math.hypot(a,b)
            groups[2].append((1000*q*r,-math.log(r),math.atan2(b,a),0))
        if x.category=="clustered":
            groups[3].append([12000.,0.5,1.,-125.])
            groups[0].append([25000.,0.1,-1.,0.511])
            groups[1].append([30000.,0.5,2.])
        gs=tuple(np.asarray(g,dtype="<f4").reshape(-1,d) for g,d in zip(groups,WIDTH))
        events.append(Event(i,1,1,i,gs,bytes(4)))
        cases.append([x.category,len(x.event)])
    return cases,events


def main():
    guard()
    cases,events=geometries()
    w=dict(file="E1-projection",stratum="development",start=0,count=len(events),
           sha=sha(b"".join(e.native for e in events)),policy="0"*64)
    data=fields(events)
    tests={}
    for name in ("athena","sz","zfp","qpet","mx"):
        p=settings()[name+"-1"][2]
        try:
            tests[name]=run(events,w,"1") if name=="mx" else trial(events,data,w,name,p,"1")
        except Exception as exc:
            tests[name]=dict(error=repr(exc))
    values=np.array([0,0x80000000,1,0x007fffff,0x00800000,0x3fffffff,0x7f7fffff,
                     0xff7fffff,0x7f800000,0x7fc00001],dtype="<u4")
    edge={}
    for bits in (3,5,8,10,12,14,16,23,25):
        buf=values.copy()
        bridge().ath(ct.c_void_p(buf.ctypes.data),len(buf),bits)
        edge[bits]=[hex(int(x)) for x in buf]
    save(OUT/"verification/stress.json",dict(cases=cases,results=tests,edge=edge))


if __name__=="__main__":
    main()
