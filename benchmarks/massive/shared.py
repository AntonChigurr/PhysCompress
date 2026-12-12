"""Complete-stream comparison. Invoke after isolated.py on the same corpus."""
from isolated import ROOT, WORK, POLICIES, check, inputs
from smoke import (peak, save, sha, clock, Guarantees, Path, json, sys, Fraction,
                   TOLS, METHODS, SCALAR, TREE, candidates, choose, methods, controls,
                   v4, zstd_wrap, verify, subsets, ProcessPoolExecutor, os, csv, median)
from collections import Counter
from itertools import combinations
import time
import math
import struct
import cProfile
import pstats
import threading


def search(job):
    idx, event, g, requested = job
    t = clock()
    pool, diag = candidates(event, g, requested, 32)
    return idx, pool, diag, clock()-t, os.getpid(), peak()


def audit(events, data, g, method):
    control = method in ("raw", "float32")
    t = clock()
    output, masks, records, version = (controls.decode if control else v4.decode)(data)
    decode_s = clock()-t
    check(version == (0 if control else 4), version)
    sections = v4.accounting(records)
    if control:
        sections["header"] = 20
    details, small = [], []
    t = clock()
    for i, (a,b,mask,row) in enumerate(zip(events, output, masks, records, strict=True)):
        verdict = verify([a], [b], g, [mask])
        check(verdict.accepted, (method,i,verdict))
        check(all(struct.pack("<d", p[3]) == struct.pack("<d", q[3])
                  for p,q in zip(a,b,strict=True)), "mass word")
        if len(a) <= 8:
            small.append((i,b))
        details.append(dict(kind=row["kind"], mass_tag=row["mass_tag"],
                            size=sum(row["sections"].values()), **row["sections"],
                            **{k:float(v) if isinstance(v,Fraction) else v for k,v in vars(verdict).items()}))
    verify_s = clock()-t
    totals = {k:(max if k.startswith("max_") else sum)(r[k] for r in details)
              for k in vars(verdict)}
    return dict(decode_s=decode_s, verify_s=verify_s, **totals, **sections), details, small


def stream(job):
    path, events, g, method, winners, wrapped = job
    t = clock()
    if winners:
        inner = v4.assemble([w.data for w in winners], sum(map(len,events)))
        modes = [w.mode for w in winners]
    else:
        inner, reasons = controls.encode(events,g,method=="float32")
        modes = ["raw" if reason else method for reason in reasons]
        check(inner[:4] == (b"SM32" if method=="float32" else b"SM64"), method)
    assembly_s = clock()-t
    t = clock()
    blob = zstd_wrap(inner) if wrapped else inner
    wrap_s = clock()-t
    path.write_bytes(blob)
    data = path.read_bytes()
    check(data == blob and v4.unwrap(data) == inner, path)
    stats, details, small = audit(events,data,g,method)
    check(stats["header"]+sum(d["size"] for d in details) == len(inner), method)
    for d, mode in zip(details,modes,strict=True):
        d["mode"] = mode
    return dict(method=method, wrapped=int(wrapped), size=len(blob), inner=len(inner),
                sha256=sha(blob), inner_hash=sha(inner), assembly_s=assembly_s,
                wrap_s=wrap_s, **stats), details, small, os.getpid(), peak()


def cartesian(job):
    a,b,eps = job
    check(subsets(a,b,eps), "subset")
    return 2**len(a), os.getpid(), peak()


def labels(i, row):
    category, composition, event = row
    positive = [p[3] for p in event if p[3]]
    ratio = max(positive)/min(positive) if positive else 0
    dist = min(math.dist(a[1:3],b[1:3]) for a,b in combinations(event,2))
    return dict(event=i,category=category,composition=composition,n=len(event),
                ratio_mu=ratio, min_distance=dist,
                mass_range="none" if not ratio else "1" if ratio==1 else "<=1000" if ratio<=1000 else ">1000",
                separation="zero" if not dist else "tiny" if dist<1e-5 else "close" if dist<.01 else "wide")


def profile(rows, dest):
    seen = set()
    output = []
    for _, _, event in rows:
        n = len(event)
        if n > 32 or n in seen:
            continue
        seen.add(n)
        for method in ("scalar-hybrid","tree-uniform","tree-greedy","tree-convex"):
            pr = cProfile.Profile()
            pool, diag = pr.runcall(candidates,event,Guarantees(),methods(method),32)
            stats = pstats.Stats(pr)
            record = dict(n=n,method=method,total=stats.total_tt,
                          solver=sum(d["solver_s"] for d in diag.values()))
            for label, file, func in (("pair","verify_massive","verify"),("mst","geometry","mst"),
                                      ("geometry","codec_v4","geometry"),("serialize","codec_e2","record"),
                                      ("frame","codec_v4","frame")):
                record[label] = sum(v[3] for (f,_,fn),v in stats.stats.items()
                                    if Path(f).stem == file and fn == func)
            output.append(record)
    save(dest/"profile.csv",output)


def shared(name):
    dest, work = ROOT/name, WORK/name
    start = float((work/"start").read_text())
    rows, _, manifest = inputs(name)
    check(json.loads((ROOT/f"manifests/{name}.json").read_text()) == manifest, "corpus")
    with (dest/"isolated.csv").open() as f:
        isolated = list(csv.DictReader(f))
    check(len(isolated)==8, "missing standalone runs")
    logs, details, searches, passes = [], [], [], []
    peaks, hashes, inners = Counter(), {}, {}
    with ProcessPoolExecutor(4) as workers:
        alarm = threading.Timer(max(0,7200+start-time.time()), workers.terminate_workers)
        alarm.daemon = True
        alarm.start()
        for tol in TOLS:
            g = Guarantees(Fraction(tol))
            percent = float(g.epsilon*100)
            audited = set()
            for scope in (("full","filtered") if name=="stress" else ("full",)):
                ids = [i for i,r in enumerate(rows) if scope=="full" or r[0]!="near"]
                events = tuple(rows[i][2] for i in ids)
                requested = SCALAR+TREE if scope=="full" else methods("hybrid")
                policies = METHODS if scope=="full" else POLICIES
                for rep in range(4):
                    meta = dict(percent=percent,scope=scope,rep=rep)
                    t = clock()
                    jobs = [(i, rows[i][2], g, requested)
                            for i in sorted(ids,key=lambda i:-len(rows[i][2]))]
                    pools = {}
                    charges = Counter()
                    for i,pool,diag,seconds,pid,rss in workers.map(search,jobs):
                        pools[i] = pool
                        peaks[pid] = max(peaks[pid],rss)
                        for m,d in diag.items():
                            charges[m] += d["seconds"]
                            searches.append(dict(**meta,event=i,n=len(rows[i][2]),method=m,
                                                 event_search_s=seconds,**d))
                    generation = clock()-t
                    jobs = []
                    for method in policies:
                        winners = [] if method in ("raw","float32") else [choose(pools[i],method) for i in ids]
                        for wrapped in (False,True):
                            path = work/f"{scope}_{percent}_{method}_{int(wrapped)}.bin"
                            jobs.append((path,events,g,method,winners,wrapped))
                    tasks = []
                    for stats, records, small, pid, rss in workers.map(stream,jobs):
                        peaks[pid] = max(peaks[pid],rss)
                        m, w = stats["method"], stats["wrapped"]
                        key = (percent,scope,m)
                        check(inners.setdefault(key,stats["inner_hash"])==stats["inner_hash"],key)
                        check(hashes.setdefault((*key,w),stats["sha256"])==stats["sha256"],key)
                        if percent==1 and scope=="full" and w and m in POLICIES:
                            check(all(r["sha256"]==stats["sha256"] for r in isolated if r["method"]==m),m)
                        charge = sum(charges[a] for a in methods(m)) if m not in ("raw","float32") else 0
                        logs.append(dict(**meta,**stats,candidate_s=charge))
                        if not rep and not w:
                            for i,record in zip(ids,records,strict=True):
                                details.append(dict(percent=percent,scope=scope,method=m,
                                                    **labels(i,rows[i]),**record))
                            for j,b in small:
                                token = (ids[j],b)
                                if token not in audited:
                                    tasks.append((events[j],b,g.epsilon))
                                    audited.add(token)
                    count = 0
                    for number,pid,rss in workers.map(cartesian,tasks):
                        count += number
                        peaks[pid] = max(peaks[pid],rss)
                    record = dict(**meta,generation_s=generation,pass_s=clock()-t,subset_checks=count,
                                  worker_sum=sum(peaks.values()),worker_max=max(peaks.values()),
                                  parent_peak=peak(),elapsed=time.time()-start)
                    print(record,flush=True)
                    passes.append(record)
                    for file,values in (("runs",logs),("events",details),("search",searches),("passes",passes)):
                        save(dest/(file+".csv"),values)
                    check(record["elapsed"]<7200,"timeout")
        alarm.cancel()
    profile(rows,dest)
    elapsed = time.time()-start
    (dest/"elapsed.txt").write_text(str(elapsed)+"\n")
    print("elapsed",elapsed,flush=True)


if __name__=="__main__":
    shared(sys.argv[1])
