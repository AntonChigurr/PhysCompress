"""Frozen independent validation. Candidate work shared across comparison policies."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from e22_freeze import corpus, freeze, sha, write_json
from collections import defaultdict
from dataclasses import asdict
from fractions import Fraction
import json
from pathlib import Path
from statistics import median
import time

from e2_run import baseline
from run import csv_write, rss_peak
from physcompress.codec import zstd_wrap
from physcompress.codec_e2 import decode_file, encode_file, raw_record
from physcompress.e21 import HYBRIDS, SCALAR, TREE, event_candidates, shortest
from physcompress.verify import Guarantees, verify_dataset
from physcompress.audit_a import EventTrial, serialize
from physcompress.codec import Domains
import os


def task(job):
    i, event, g, op, options = job
    if op == "check":
        result = verify_dataset((event,), (options,), g)[0]
    elif op == "control":
        result = EventTrial(event, g, Domains(), options).choose("event-v2")
    else:
        candidates, info = event_candidates(event, g, options, (op,))
        result = candidates[op], info[op]
    return i, result, os.getpid(), rss_peak()


def parallel(original, g, op, options):
    jobs = [(i, e, g, op, options[i] if op == "check" else options)
            for i, e in enumerate(original)]
    jobs.sort(key=lambda x: -len(x[1]))
    results = [None]*len(original)
    for i, value, pid, peak in pool.map(task, jobs, timeout=deadline-time.perf_counter()):
        results[i] = value
        peaks[pid] = peak
    return results


def main():
    global pool, deadline, peaks
    parser = argparse.ArgumentParser()
    parser.add_argument("corpus", choices=("heldout", "large"))
    parser.add_argument("--out", type=Path, default=Path("results/e2_2"))
    parser.add_argument("--work", type=Path, default=Path("tmp/e2_2"))
    args = parser.parse_args()
    out = args.out / args.corpus
    manifests = args.out / "manifests"
    manifests.mkdir(parents=True, exist_ok=True)
    freeze(manifests)
    started = time.perf_counter()
    deadline = started + 3590
    peaks = {}
    pool = ProcessPoolExecutor(16) if args.corpus == "large" else None
    out.mkdir(parents=True, exist_ok=True)
    if pool:
        (out/"solver.jsonl").write_text("")
        (out/"verified.jsonl").write_text("")
    config = json.loads(Path("configs/e1.json").read_text())
    profiles = json.loads(Path("results/e1/profiles.json").read_text())
    examples, identities, raw, wrapped_raw = corpus(args.corpus, config, manifests)
    work = args.work / args.corpus
    work.mkdir(parents=True, exist_ok=True)
    (work / "canonical.pc").write_bytes(raw)
    (work / "canonical+zstd.pc").write_bytes(wrapped_raw)
    original = tuple(e.event for e in examples)
    summaries, events = [], []
    for tol in ("1/100", "1/10000", "1/1000", "1/200", "1/20"):
        dest = work / tol.replace("/", "_")
        dest.mkdir(parents=True, exist_ok=True)
        g = Guarantees(Fraction(tol), **{k: Fraction(v) for k, v in config["guarantees"].items()})
        timings = defaultdict(list)
        final = {}
        last_events = {}
        digests = defaultdict(list)
        for rep in range(config["warmups"] + config["repeats"]):
            if time.perf_counter() - started >= 3600:
                return
            start = time.perf_counter()
            profile = tuple(profiles[tol]["axis+zstd"])
            if pool:
                rows, diagnostics = zip(*parallel(original,g,"control",profile), strict=True)
                data, size = serialize("event-v2",rows,Domains(),profile)
            else:
                data, size, rows, diagnostics = baseline(original, g, profile, "event-v2")
            now = time.perf_counter() - start
            policies = {"event-v2": (data, {"header": size.header, "events": size.event_metadata,
                "tree": 0, "shared": 0, "scales": 0, "widths": size.bit_width_metadata,
                "packed": size.payload, "escape": 0, "raw": size.lossless_fallback},
                now, 0., [(x.candidate if hasattr(x, "candidate") else "event-v2",
                           5+len(x.metadata)+len(x.payload), d["fallback"],
                           len(x.payload) if d["fallback"] else 0, 0, 0, 0,
                           len(x.metadata), 0 if d["fallback"] else len(x.payload))
                          for x, d in zip(rows, diagnostics, strict=True)])}
            generation = {"event-v2": now}
            selection_time = {"event-v2": 0.}
            for compact in (True, False):
                measured = {}
                for method in SCALAR + TREE:
                    start = time.perf_counter()
                    mode_rows, optimizer = [], 0.
                    if pool:
                        jobs = parallel(original,g,method,compact)
                        mode_rows = [row for row, info in jobs]
                        optimizer = sum(info.get("optimizer_s",0.) for row,info in jobs)
                        candidate_elapsed = time.perf_counter()-start
                        if method in TREE[1:]:
                            with (out/"solver.jsonl").open("a") as log:
                                for i,(row,info) in enumerate(jobs):
                                    print(json.dumps([tol,rep,compact,method,i,info["status"],
                                                      info["optimizer_s"],row.size.total,row.kind]),file=log)
                    else:
                        for event in original:
                            cand, info = event_candidates(event, g, compact, (method,))
                            mode_rows.append(cand[method])
                            optimizer += info[method].get("optimizer_s", 0.)
                        candidate_elapsed = time.perf_counter()-start
                    measured[method] = (mode_rows, candidate_elapsed, optimizer)
                variants = {m: (m,) for m in SCALAR+TREE} | HYBRIDS
                for name, methods in variants.items():
                    start = time.perf_counter()
                    selected, selections = [], []
                    for i in range(len(original)):
                        by_method = {m: measured[m][0][i] for m in methods}
                        # Each upstream method already competes against the identical verified raw record.
                        by_method["raw"] = raw_record(original[i])
                        choice = shortest(by_method, methods)
                        row = by_method[choice]
                        selected.append(row)
                        selections.append((choice if row.kind else "raw", row.size.total, row.kind == 0, row.size.raw,
                                           row.size.escape, row.size.tree, row.size.scales,
                                           row.size.widths, row.size.packed))
                    data, size = encode_file(selected)
                    policy = name + ("" if compact else "-literal")
                    generation[policy] = sum(measured[m][1] for m in methods)
                    selection_time[policy] = time.perf_counter() - start
                    encode_s = generation[policy] + selection_time[policy]
                    policies[policy] = (data, asdict(size), encode_s,
                        sum(measured[m][2] for m in methods), selections)
            for name, (inner, size, enc, optimizer, selection) in policies.items():
                if sum(size.values()) != len(inner):
                    raise RuntimeError("bad inner accounting")
                for wrap in (False, True):
                    method = name + ("+zstd" if wrap else "")
                    start = time.perf_counter()
                    blob = zstd_wrap(inner) if wrap else inner
                    file = dest / (method+".pc")
                    file.write_bytes(blob)
                    encode_s = enc + time.perf_counter() - start
                    start = time.perf_counter()
                    decoded = decode_file(file.read_bytes())
                    decode_s = time.perf_counter() - start
                    start = time.perf_counter()
                    checks = parallel(original,g,"check",decoded) if pool else verify_dataset(original, decoded, g)
                    verify_s = time.perf_counter() - start
                    if any(raw_mode and raw_record(before).data != raw_record(after).data
                           for before, after, (_, _, raw_mode, *_) in zip(original, decoded, selection, strict=True)):
                        raise RuntimeError("Lossless fallback differs at binary64 precision")
                    if not all(check.accepted and check.zero_pair_violations == 0 for check in checks):
                        raise RuntimeError("exact final verification failure")
                    if rep >= config["warmups"]:
                        timings[method].append((encode_s, decode_s, verify_s, optimizer,
                                                generation[name], selection_time[name] + encode_s - enc,
                                                rss_peak()+sum(peaks.values())))
                    digests[method].append(sha(blob))
                    if pool:
                        with (out/"verified.jsonl").open("a") as log:
                            print(json.dumps([tol,rep,method,len(blob),digests[method][-1],
                                              encode_s,decode_s,verify_s,time.perf_counter()-started]),file=log)
                    exact = max(z.maximum_relative_error for z in checks)
                    final[method] = dict(tolerance=tol, percent=100*float(g.epsilon), method=method,
                        actual_bytes=file.stat().st_size, inner_bytes=len(inner), zstd_delta=len(blob)-len(inner),
                        particles=sum(map(len, original)), event_count=len(original), fallbacks=sum(z[2] for z in selection),
                        pair_violations=sum(z.pair_violations for z in checks),
                        coordinate_violations=sum(z.coordinate_violations for z in checks),
                        max_error=float(exact), exact_error=str(exact),
                        pairs=sum(z.pairs for z in checks), zero_pair_violations=0,
                        raw_bytes=len(raw), raw_zstd_bytes=len(wrapped_raw),
                        partial_escape_count=size["escape"]//8, sha256=digests[method][-1], **size)
                    if not wrap:
                        last_events[name] = [
                            dict(tolerance=tol, percent=100*float(g.epsilon), method=name,
                                 **identity, mode=mode, record_bytes=b, fallback=fallback,
                                 raw_payload_bytes=raw_payload, escape_bytes=escape, partial_escape_count=escape//8,
                                 tree_bytes=tree, scale_bytes=scales, width_bytes=widths, packed_bytes=packed,
                                 exact_error=str(check.maximum_relative_error))
                            for identity, (mode, b, fallback, raw_payload, escape, tree, scales, widths, packed), check in
                            zip(identities, selection, checks, strict=True)]
            print(tol, rep+1, "warmup" if rep < config["warmups"] else "measured", flush=True)
        for method, row in final.items():
            row.update(dict(zip(("encode_s", "decode_s", "verification_s", "optimizer_s", "candidate_s",
                                 "cached_encode_s", "peak_rss_bytes"),
                                map(median, zip(*timings[method], strict=True)), strict=True)))
            size = row["actual_bytes"]
            row.update(bits_per_particle=8*size/row["particles"], raw_ratio=len(raw)/size,
                       wrapped_raw_ratio=len(wrapped_raw)/size, encode_particles_s=row["particles"]/row["encode_s"],
                       decode_particles_s=row["particles"]/row["decode_s"], repetitions=len(timings[method]),
                       replicate_sha256=";".join(digests[method]), stable_bytes=len(set(digests[method])) == 1)
            for label, reference in (("e10a", "event-v2"), ("scalar_hybrid", "scalar-hybrid")):
                suffix = "+zstd" if method.endswith("+zstd") else ""
                control = final[reference+suffix]["actual_bytes"]
                row[f"bytes_saved_vs_{label}"] = control-size
                row[f"percent_saved_vs_{label}"] = 100*(control-size)/control
            summaries.append(row)
        for group in last_events.values():
            for row, comparator in zip(group, last_events["scalar-hybrid"], strict=True):
                row["bytes_vs_scalar_hybrid"] = row["record_bytes"] - comparator["record_bytes"]
                base = last_events["event-v2"][row["event"]]
                row["bytes_vs_e10a"] = row["record_bytes"] - base["record_bytes"]
                events.append(row)
        csv_write(out / "summary.csv", summaries)
        csv_write(out / "events.csv", events)
        write_json(manifests / f"{args.corpus}_progress.json",
                   dict(completed_tolerances=list(dict.fromkeys(r["tolerance"] for r in summaries)),
                        seconds=time.perf_counter()-started))
        print(f"{args.corpus} completed {tol}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except TimeoutError:
        pool.kill_workers()
        print("TIME LIMIT", flush=True)
        raise
