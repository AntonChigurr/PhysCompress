"""Correlated and scalar ablations with shared verification and escapes."""
from dataclasses import asdict
from fractions import Fraction
import argparse
import json
import math
from pathlib import Path
import time

import numpy as np

from .__main__ import options, guarantee_from_args, read_events
from .codec import MAX_BITS, zstd_wrap
from .codec_e2 import DEFAULT, ESC, GLOBAL, RAW, decode_file, decode_record, encode_file, raw_record, record, scale
from .geometry import TreeProblem, angular_residuals, directions, mst, pow2_scale
from .verify import pair_mass, verify_event, verify_dataset

METHODS=("scalar-noescape","scalar-global","scalar-local","scalar-shared","tree-uniform","tree-greedy","tree-convex")


def _offenders(event, restored, g):
    """Choose escapes using exact pair errors. Acceptance still uses verify_event."""
    p,q = ([tuple(map(Fraction,row)) for row in data] for data in (event,restored))
    bad=set()
    for i,(a,b) in enumerate(zip(p,q,strict=True)):
        if not a[0] <= b[0]*g.energy_factor or not b[0] <= a[0]*g.energy_factor:
            bad.add((0,i))
        for axis,cap in ((1,g.x_cap),(2,g.y_cap)):
            if abs(a[axis]-b[axis]) > cap:
                bad.add((axis,i))
        for j in range(i):
            d=pair_mass(a,p[j])
            if abs(pair_mass(b,q[j])-d)>g.epsilon*d:
                bad.update((axis,k) for k in (i,j) for axis in (0,1,2))
    return bad


class Context:
    def __init__(self,event,guarantee,local,shared,tree,compact=False):
        self.event,self.g,self.local=event,guarantee,local
        self.compact=compact
        self.vertices,self.groups=directions(event,shared)
        self.parents=mst(self.vertices) if tree else None
        self.residuals=angular_residuals(self.vertices,self.parents)
        self.n,self.m=len(event),len(self.vertices)
        self.exponents=[(GLOBAL,)*self.n]
        self.forced=[tuple(abs(math.log(q)) > DEFAULT.scales[0] for q,_,_ in event)]
        for axis in (1,2):
            data=[v[axis-1] for v in self.residuals]
            exps=[pow2_scale(v) if local else GLOBAL for v in data]
            self.forced.append(tuple(e is None or abs(v) > scale(axis, e)
                                     for e,v in zip(exps,data,strict=True)))
            self.exponents.append(tuple(GLOBAL if e is None else e for e in exps))

    def fields(self,z):
        return tuple(tuple(ESC if force else int(w) for w,force in zip(v,f,strict=True))
                     for v,f in zip(z,self.forced,strict=True))

    def encode(self,widths):
        return record(self.event,self.vertices,self.groups,self.parents,self.residuals,
                      self.exponents,widths,self.local,compact=self.compact)

    def uniform_plans(self):
        energy=min(MAX_BITS,max(0,math.ceil(math.log2(24/min(
            max(1e-13,math.log1p(float(self.g.energy_factor-1))),
            max(1e-13,math.log1p(float(self.g.epsilon))/3))))))
        for a in (10,13,16,20,25,32):
            yield self.fields(((energy,)*self.n,(a,)*self.m,(a,)*self.m))

    def select(self,method):
        best=raw_record(self.event)
        if not self.event:
            return best,{"status":"empty","optimizer_s":0.}
        if method=="scalar-noescape" and any(map(any,self.forced)):
            return best,{"status":"out of domain without escape","optimizer_s":0.,"fallback":True}
        info={"status":"uniform candidates","optimizer_s":0.}
        plans=list(self.uniform_plans())
        if method in ("tree-greedy","tree-convex") and not any(map(any,self.forced)):
            try:
                prob=TreeProblem(self.event,self.vertices,self.groups,self.parents,
                    [float(scale(axis,e)) for axis,ee in enumerate(self.exponents) for e in ee],self.g)
                sol=prob.solve(method.rsplit("-",1)[-1])
                info.update(asdict(sol))
                info["optimizer_s"]=sol.cpu_seconds
                if sol.widths is not None:
                    info["integer_bits"]=sum(sol.widths)
                    for inc in (0,1):
                        widths=np.minimum(np.array(sol.widths)+inc,MAX_BITS)
                        plans.append(self.fields(np.split(widths,[self.n,self.n+self.m])))
            except (ValueError,OverflowError) as exc:
                info["status"]=str(exc)
        valid=0
        # A fixed medium profile is also tried with explicit local escapes.
        adaptive=list(plans[1])
        mid=self.encode(adaptive)
        restored=decode_record(mid.data)
        for _ in range(0 if method=="scalar-noescape" else 3):
            verdict=verify_event(self.event,restored,self.g)
            if verdict.accepted:
                if mid.size.total < best.size.total:
                    best=mid
                valid+=1
                break
            old=adaptive
            adaptive=[list(w) for w in adaptive]
            for axis,i in _offenders(self.event,restored,self.g):
                adaptive[axis][i if axis==0 else self.groups[i]]=ESC
            adaptive=list(map(tuple,adaptive))
            if adaptive==old:
                break
            mid=self.encode(adaptive)
            if mid.size.total >= best.size.total:
                break
            restored=decode_record(mid.data)
        for widths in dict.fromkeys(plans):
            row=self.encode(widths)
            if row.size.total < best.size.total and verify_event(
                    self.event,decode_record(row.data),self.g).accepted:
                valid+=1
                best=row
        if not verify_event(self.event,decode_record(best.data),self.g).accepted:
            raise RuntimeError("selected event failed exact verification")
        info.update(accepted_improvements=valid,fallback=best.kind==RAW)
        return best,info


def encode(events,guarantee,method):
    if method not in METHODS:
        raise ValueError("unknown method")
    tree=method.startswith("tree")
    rows,diagnostics=[],[]
    for event in events:
        start=time.perf_counter()
        ctx=Context(event,guarantee,method not in ("scalar-global","scalar-noescape"),tree or method=="scalar-shared",tree)
        row,info=ctx.select(method)
        info["event_encode_s"]=time.perf_counter()-start
        rows.append(row)
        diagnostics.append(info)
    blob,size=encode_file(rows)
    return blob,size,rows,diagnostics


def main():
    parser=argparse.ArgumentParser()
    subs=parser.add_subparsers(dest="command",required=True)
    enc=subs.add_parser("compress")
    enc.add_argument("original",type=Path)
    enc.add_argument("output",type=Path)
    enc.add_argument("--method",choices=METHODS,default="tree-convex")
    enc.add_argument("--zstd",action="store_true")
    options(enc)
    dec=subs.add_parser("decompress")
    dec.add_argument("input",type=Path)
    dec.add_argument("output",type=Path)
    ver=subs.add_parser("verify")
    ver.add_argument("original",type=Path)
    ver.add_argument("input",type=Path)
    options(ver)
    args=parser.parse_args()
    try:
        if args.command=="decompress":
            args.output.write_text(json.dumps(decode_file(args.input.read_bytes()))+"\n",encoding="utf-8")
        else:
            events=read_events(args.original)
            g=guarantee_from_args(args)
            if args.command=="compress":
                blob,_,_,_=encode(events,g,args.method)
                if args.zstd:
                    blob=zstd_wrap(blob)
            else:
                blob=args.input.read_bytes()
            tests=verify_dataset(events,decode_file(blob),g)
            if not all(row.accepted for row in tests):
                return 1
            if args.command=="compress":
                args.output.write_bytes(blob)
    except (ValueError,OSError,RuntimeError,OverflowError) as exc:
        parser.exit(2,f"physcompress-e2: {exc}\n")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
