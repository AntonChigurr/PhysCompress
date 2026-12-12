"""All comparisons use real complete files and independent decoded verification."""
import argparse
import os
for var in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[var] = "1"

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import platform
from statistics import median
import sys
from time import perf_counter as clock

import controls
from generate import generate, PLAN, SEED
from physcompress import codec_v4 as v4
from physcompress.codec import zstd_wrap
from physcompress.massive_hybrid import candidates, choose, methods, SCALAR, TREE
from physcompress.verify_massive import Guarantees, verify, subsets

TOLS = ("1/100","1/10000","1/1000","1/200","1/20")
METHODS = ("raw","float32",*SCALAR,"scalar-hybrid",*TREE,"hybrid","hybrid-convex")


def peak():
    if os.name == "nt":
        sys.path.append(str(Path(__file__).resolve().parents[1]/"e1"))
        from run import rss_peak
        return rss_peak()
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform == "darwin" else 1024)


def save(path, rows):
    with path.open("w", newline="", encoding="utf8") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def measure(job):
    tol,work,reps,steps = job
    work = work/tol.replace("/","_")
    work.mkdir(exist_ok=True, parents=True)
    g = Guarantees(Fraction(tol))
    events = generate()
    count = sum(map(len,events))
    history, hashes, searches = {}, {}, []
    started = clock()
    for rep in range(reps+1):
        pools = []
        costs = Counter()
        for idx,event in enumerate(events):
            pool = {}
            for fixed in SCALAR+TREE:
                start = clock()
                result, diag = candidates(event,g,(fixed,),steps)
                costs[fixed] += clock()-start
                pool.update(result)
                searches.append(dict(tolerance=tol,rep=rep,event=idx,method=fixed,**diag[fixed]))
            pools.append(pool)
        summary, details = [], []
        for method in METHODS:
            control = method in ("raw","float32")
            start = clock()
            if control:
                inner, reasons = controls.encode(events,g,method=="float32")
                modes = ["raw" if reason else method for reason in reasons]
                generation = 0.
            else:
                winners = [choose(p,method) for p in pools]
                inner = v4.assemble([w.data for w in winners],count)
                modes = [w.mode for w in winners]
                reasons = [w.reason for w in winners]
                generation = sum(costs[m] for m in methods(method))
            assembly = clock()-start
            for wrapped in (False,True):
                key = method+("+zstd" if wrapped else "")
                path = work/(key+".bin")
                start = clock()
                blob = zstd_wrap(inner) if wrapped else inner
                path.write_bytes(blob)
                cached = assembly+clock()-start
                start = clock()
                output,masks,records,_ = (controls.decode if control else v4.decode)(path.read_bytes())
                decode_s = clock()-start
                start = clock()
                verdict = verify(events,output,g,masks)
                verify_s = clock()-start
                if not verdict.accepted:
                    raise ArithmeticError((tol,key,verdict))
                digest = sha(blob)
                if hashes.setdefault(key,digest) != digest:
                    raise ArithmeticError("unstable output")
                sections = v4.accounting(records)
                if control:
                    sections["header"] = controls.HEAD.size+4
                if sum(sections.values()) != len(inner) or path.stat().st_size != len(blob):
                    raise ArithmeticError("accounting failed")
                if rep:
                    history.setdefault(key,[]).append((generation,cached,generation+cached,decode_s,verify_s,peak()))
                if rep != reps:
                    continue
                if method == "raw" and not wrapped:
                    raw_bytes = len(inner)
                if method == "raw" and wrapped:
                    raw_zstd = len(blob)
                    summary[0]["raw_zstd_ratio"] = raw_zstd/raw_bytes
                timing = dict(zip(("candidate_s","assembly_s","encode_s","decode_s","verify_s","peak_bytes"),
                                  map(median,zip(*history[key]))))
                summary.append(dict(tolerance=tol,percent=100*float(g.epsilon),method=key,
                    actual_bytes=len(blob),inner_bytes=len(inner),wrapper_delta=len(blob)-len(inner),
                    bpp=8*len(blob)/count,raw_ratio=raw_bytes/len(blob),
                    raw_zstd_ratio=raw_zstd/len(blob) if wrapped or method!="raw" else 0,
                    fallbacks=sum(bool(r) and bool(e) for r,e in zip(reasons,events)),
                    raw_empty=sum(m=="raw" and not e for m,e in zip(modes,events)),
                    partial_fields=sections["escape"]//8,
                    modes=json.dumps(Counter(modes),sort_keys=True),sha256=digest,repetitions=reps,
                    **sections,**timing,**vars(verdict)))
                if not wrapped:
                    for idx,((cat,n),record) in enumerate(zip(PLAN,records,strict=True)):
                        if n <= 8 and not subsets(events[idx],output[idx],g.epsilon):
                            raise ArithmeticError("small subset audit")
                        fields = record["sections"]
                        details.append(dict(tolerance=tol,percent=100*float(g.epsilon),method=method,event=idx,
                            category=cat,n=n,mode=modes[idx],reason=reasons[idx],mass_tag=record["mass_tag"],
                            record_bytes=sum(fields.values()),**{k:fields.get(k,0) for k in v4.SECTIONS[1:]}))
        print(tol,rep,round(clock()-started,2),flush=True)
    return summary,details,searches,clock()-started


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,default=Path("results/e2_3_2"))
    parser.add_argument("--work",type=Path,default=Path("tmp/e232"))
    parser.add_argument("--steps",type=int,default=32)
    parser.add_argument("--workers",type=int,default=5)
    parser.add_argument("--reps",type=int,default=3)
    args = parser.parse_args()
    if args.reps < 1:
        parser.error("positive repetitions required")
    out = args.out
    (out/"manifests").mkdir(exist_ok=True,parents=True)
    events = generate()
    raw = controls.encode(events, Guarantees(), False)[0]
    manifest = dict(seed=SEED,plan=PLAN,events=len(events),particles=sum(map(len,events)),units="GeV",
        raw_sha256=sha(raw),generator_sha256=sha(Path(__file__).with_name("generate.py").read_bytes()),
        tolerances=TOLS,profile={k:str(v) for k,v in vars(Guarantees()).items() if k!="epsilon"},
        steps=args.steps,warmups=1,repetitions=args.reps,workers=args.workers,blas_threads=1,
        host=platform.platform(),cpu=platform.processor(),logical=os.cpu_count(),python=sys.version,
        zstd="level 3, checksum and content size",methods=METHODS)
    manifest["sources"] = {str(p.as_posix()): sha(p.read_bytes()) for p in
        [*sorted(Path("python/physcompress").glob("*.py")), *sorted(Path("benchmarks/massive").glob("*.py"))]}
    path = out/"manifests"/"smoke.json"
    path.write_text(json.dumps(manifest,indent=2)+"\n")
    start = clock()
    with ProcessPoolExecutor(args.workers) as pool:
        runs = list(pool.map(measure,[(t,args.work,args.reps,args.steps) for t in TOLS]))
    manifest.update(wall_s=clock()-start,worker_s={t:r[-1] for t,r in zip(TOLS,runs)})
    path.write_text(json.dumps(manifest,indent=2)+"\n")
    for i,name in enumerate(("summary","events","solver")):
        save(out/(name+".csv"),[row for run in runs for row in run[i]])


if __name__ == "__main__":
    main()
