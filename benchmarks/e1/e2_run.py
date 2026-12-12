"""Bounded E2 benchmark using the unchanged E1 synthetic generator."""
import argparse
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
import json
from pathlib import Path
import time

from audit_run import read_csv
from generate import generate
from run import csv_write, rss_peak
from physcompress.audit_a import EventTrial, serialize
from physcompress.codec import Domains, zstd_wrap
from physcompress.codec_e2 import RAW, decode_file
from physcompress.e2 import METHODS, encode
from physcompress.verify import Guarantees, verify_dataset

BASE=("greedy-v2","event-v2")
CPU_LIMIT=600


def baseline(events,g,profile,method):
    dom=Domains()
    records,info=zip(*(EventTrial(e,g,dom,profile).choose(method) for e in events),strict=True)
    data,size=serialize(method,records,dom,profile)
    return data,size,records,info


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--smoke",action="store_true")
    cli.add_argument("--control",action="store_true",help="run only the matched no-escape ablation")
    cli.add_argument("--out",type=Path,default=Path("results/e2"))
    args=cli.parse_args()
    config=json.loads(Path("configs/e1.json").read_text(encoding="utf-8"))
    if args.smoke:
        config.update(multiplicities=[2,4],tolerances=["1/100"])
    work=args.out/"work"
    work.mkdir(parents=True,exist_ok=True)
    examples=generate(config,"development")
    events=tuple(ex.event for ex in examples)
    profiles=json.loads(Path("results/e1/profiles.json").read_text(encoding="utf-8"))
    prior={(r["tolerance"],r["method"]):int(r["actual_bytes"]) for r in read_csv(Path("results/e1a/summary.csv"))}
    old={(r["tolerance"],int(r["event"])):r for r in read_csv(Path("results/e1a/events.csv")) if r["method"]=="phys"}
    full,rows=[],[]
    cpu=time.process_time()
    for tol in config["tolerances"]:
        tolerance_files = work / tol.replace("/", "_")
        tolerance_files.mkdir(exist_ok=True)
        g=Guarantees(Fraction(tol),**{k:Fraction(v) for k,v in config["guarantees"].items()})
        profile=tuple(profiles[tol]["axis+zstd"])
        for method in (("scalar-noescape",) if args.control else BASE+METHODS):
            if time.process_time()-cpu>CPU_LIMIT:
                raise RuntimeError("E2 corpus CPU budget exceeded")
            start=time.perf_counter()
            e2=method not in BASE
            inner,size,records,info=encode(events,g,method) if e2 else baseline(events,g,profile,method)
            enc=time.perf_counter()-start
            if size.total!=len(inner):
                raise RuntimeError("inner accounting")
            sections=asdict(size) if e2 else dict(header=size.header,events=size.event_metadata,
                tree=0,shared=0,scales=0,widths=size.bit_width_metadata,packed=size.payload,escape=0,raw=size.lossless_fallback)
            for suffix in ("","+zstd"):
                start=time.perf_counter()
                blob=zstd_wrap(inner) if suffix else inner
                target=tolerance_files/(method+suffix+".pc")
                target.write_bytes(blob)
                write=time.perf_counter()-start
                b=target.stat().st_size
                if not args.smoke and not e2 and prior[tol,method+suffix]!=b:
                    raise RuntimeError(f"E1-A baseline size changed: {tol} {method+suffix}")
                start=time.perf_counter()
                decoded=decode_file(target.read_bytes())
                dec=time.perf_counter()-start
                start=time.perf_counter()
                verified=verify_dataset(events,decoded,g)
                verify=time.perf_counter()-start
                if not all(v.accepted for v in verified) or sum(sections.values())+b-len(inner)!=b:
                    raise RuntimeError("E2 final verification failed")
                fallback=[row.kind==RAW if e2 else d["fallback"] for row,d in zip(records,info,strict=True)]
                recovery=[not args.smoke and not f and old[tol,i]["fallback"]=="True" for i,f in enumerate(fallback)]
                full.append(dict(tolerance=tol,percent=float(100*g.epsilon),method=method+suffix,
                    particles=sum(map(len,events)),events_count=len(events),actual_bytes=b,
                    inner_bytes=len(inner),zstd_delta=b-len(inner),bits_per_particle=8*b/sum(map(len,events)),
                    ratio=(25+sum(4+24*len(e) for e in events))/b,
                    max_error_exact=str(max(v.maximum_relative_error for v in verified)),
                    max_error=float(max(v.maximum_relative_error for v in verified)),
                    pair_violations=sum(v.pair_violations for v in verified),
                    coordinate_violations=sum(v.coordinate_violations for v in verified),
                    fallbacks=sum(fallback),recovered=sum(recovery),encode_s=enc+write,decode_s=dec,
                    verification_s=verify,optimizer_s=sum(x.get("optimizer_s",x.get("optimizer_seconds",0)) for x in info),
                    peak_rss_bytes=rss_peak(),**sections))
                if suffix:
                    continue
                for i,(example,r,detail,v,f,rec) in enumerate(zip(examples,records,info,verified,fallback,recovery,strict=True)):
                    meta=asdict(r.size) if e2 else dict(events=5,tree=0,shared=0,scales=0,widths=len(r.metadata),
                        packed=0 if f else len(r.payload),escape=0,raw=len(r.payload) if f else 0)
                    rows.append(dict(tolerance=tol,percent=float(100*g.epsilon),method=method,event=i,
                        kind=example.category,n=len(example.event),recovered=rec,fallback=f,
                        max_error=float(v.maximum_relative_error),exact_error=str(v.maximum_relative_error),
                        record_bytes=sum(meta.values()),status=detail.get("status"),
                        model_bits=detail.get("model_bits"),integer_bits=detail.get("integer_bits"),
                        residual=detail.get("residual"),solver_cpu_s=detail.get("optimizer_s",0),
                        event_encode_s=detail.get("event_encode_s"),**meta))
        csv_write(args.out/"summary.csv",full)
        csv_write(args.out/"events.csv",rows)
        print(tol, {r["method"]:r["actual_bytes"] for r in full if r["tolerance"]==tol and r["method"].endswith("+zstd")},flush=True)
    (args.out/"run.json").write_text(json.dumps(dict(seed=1701,events=len(events),
        particles=sum(map(len,events)),process_cpu_s=time.process_time()-cpu,cpu_limit_s=CPU_LIMIT,
        peak_rss_bytes=rss_peak(),passes=1),indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    main()
