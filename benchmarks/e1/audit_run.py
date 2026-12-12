"""E1.0-A factorial benchmark. Keep E1.0 results read-only."""
import argparse
from dataclasses import asdict
from fractions import Fraction
import csv
import json
from pathlib import Path
from statistics import median
import time

from generate import generate
from run import csv_write, rss_peak
from physcompress.audit_a import METHODS, EventTrial, serialize
from physcompress.codec import Domains, zstd_wrap
from physcompress.codec_a import decode_file
from physcompress.encode import encode_dataset
from physcompress.verify import Guarantees, verify_dataset

BASE = ("greedy", "phys")
SLICES = ("", "+zstd")
TOLERANCES = ["1/10000", "1/1000", "1/200", "1/100", "1/20"]


def read_csv(path):
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def compare_reproduction(source, reference):
    left, right = read_csv(source / "summary.csv"), read_csv(reference / "summary.csv")
    key = lambda r: (r["tolerance"], r["method"])
    base = {key(r): r for r in right}
    if len(left) != len(right) or {key(r) for r in left} != set(base):
        raise ValueError("baseline reproduction is incomplete")
    fields = ("events", "particles", "actual_bytes", "inner_bytes", "header", "event_metadata",
              "bit_width_metadata", "payload", "lossless_fallback", "raw_payload", "zstd_delta_bytes",
              "max_error_exact", "fallback_events", "physical_violations", "coordinate_violations")
    differences = []
    for row in left:
        for f in fields:
            if row[f] != base[key(row)][f]:
                differences.append(dict(tolerance=row["tolerance"], method=row["method"],
                                    field=f, published=base[key(row)][f], reproduced=row[f]))
    return {"files": len(left), "fields_compared_per_file": len(fields), "differences": differences}


def read_write(path, blob, events, guarantee):
    start = time.perf_counter()
    path.write_bytes(blob)
    encode_io = time.perf_counter()-start
    start = time.perf_counter()
    decoded = decode_file(path.read_bytes())
    dec = time.perf_counter()-start
    start = time.perf_counter()
    checks = verify_dataset(events, decoded, guarantee)
    ver = time.perf_counter()-start
    if not all(v.accepted for v in checks) or len(blob) != path.stat().st_size:
        raise RuntimeError(f"verification or accounting failure for {path}")
    return encode_io, dec, ver, checks


def measure(events, guarantee, domains, profile, work, repeats, warmups):
    timings = {m+s: [] for m in METHODS for s in SLICES}
    event_times = {(m, i): [] for m in METHODS for i in range(len(events))}
    output = {}
    for trial in range(warmups+repeats):
        contexts = [EventTrial(e, guarantee, domains, profile) for e in events]
        for method in METHODS:
            records, diagnostics = zip(*(context.choose(method) for context in contexts), strict=True)
            start = time.perf_counter()
            inner, size = serialize(method, records, domains, profile)
            serialized = time.perf_counter()-start
            if size.total != len(inner):
                raise RuntimeError("inner byte accounting mismatch")
            for suffix in SLICES:
                start = time.perf_counter()
                blob = zstd_wrap(inner) if suffix else inner
                wrapper = time.perf_counter()-start
                key = method+suffix
                path = work / (key+".pc")
                io, dec, ver, check = read_write(path, blob, events, guarantee)
                if trial >= warmups:
                    timings[key].append((sum(d["event_encode_s"] for d in diagnostics)+serialized+wrapper+io,
                                         dec, ver, sum(d.get("optimizer_s", 0) for d in diagnostics),
                                         sum(d.get("milp_seconds") or 0 for d in diagnostics)))
                    if key not in output:
                        output[key] = (path.stat().st_size, size, records,
                                       [dict(d) for d in diagnostics], check)
            if trial >= warmups:
                for i, d in enumerate(diagnostics):
                    event_times[method, i].append((d["event_encode_s"], d.get("optimizer_s", 0),
                                                   d.get("milp_seconds") or 0))
    for key, (_, _, _, ds, _) in output.items():
        for i, row in enumerate(ds):
            row.update(zip(("event_encode_s", "optimizer_s", "milp_seconds"),
                           map(median, zip(*event_times[key.removesuffix("+zstd"), i]))))
    medians = {k: tuple(map(median, zip(*v))) for k, v in timings.items()}
    return output, medians


def measure_common(events, shared, output, guarantee, domains, profile, work):
    subset = tuple(events[i] for i in shared)
    result = {}
    for name in BASE + METHODS:
        if name in BASE:
            inner, _, _ = encode_dataset(subset, guarantee, domains, name)
        else:
            records = output[name][2]
            inner, _ = serialize(name, [records[i] for i in shared], domains, profile)
        for suffix in SLICES:
            blob = zstd_wrap(inner) if suffix else inner
            key = name+suffix
            path = work / ("common-"+key+".pc")
            read_write(path, blob, subset, guarantee)
            result[key] = path.stat().st_size
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--out", type=Path, default=Path("results/e1a"))
    parser.add_argument("--reproduction", type=Path, default=Path("results/e1a/work/reproduction"))
    args = parser.parse_args()
    config = json.loads(Path("configs/e1.json").read_text(encoding="utf-8"))
    baseline = Path("results/e1")
    if args.smoke:
        config.update(multiplicities=[2, 4], tolerances=["1/100"], repeats=1, warmups=0)
        baseline = args.out / "work" / "baseline"
        import subprocess
        import sys
        subprocess.run([sys.executable, "benchmarks/e1/run.py", "--smoke", "--out", str(baseline)], check=True)
        reproduction = baseline
    else:
        reproduction = args.reproduction
    examples = generate(config, "development")
    events = tuple(e.event for e in examples)
    work = args.out / "work"
    work.mkdir(parents=True, exist_ok=True)
    profiles = json.loads((baseline / "profiles.json").read_text(encoding="utf-8"))
    base_stats = read_csv(reproduction / "summary.csv")
    base_events = read_csv(reproduction / "events.csv")
    domains = Domains(**{k: tuple(v) for k, v in config["domains"].items()})
    report = compare_reproduction(reproduction, baseline)
    (args.out / "reproduction.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    summary, event_rows = [], []
    for tolerance in config["tolerances"]:
        g = Guarantees(Fraction(tolerance), **{k: Fraction(v) for k, v in config["guarantees"].items()})
        profile = tuple(profiles[tolerance]["axis+zstd"])
        out, times = measure(events, g, domains, profile, work, config["repeats"], config["warmups"])
        baseline_rows = {(r["method"], int(r["event"])): r for r in base_events if r["tolerance"] == tolerance}
        shared = [i for i in range(len(events)) if all(baseline_rows[m, i]["fallback"] == "False" for m in BASE) and
                  all(not out[m][3][i]["fallback"] for m in METHODS)]
        common = measure_common(events, shared, out, g, domains, profile, work)
        raw_bytes = next(int(r["actual_bytes"]) for r in base_stats if r["method"] == "raw" and r["tolerance"] == tolerance)
        packed_names = BASE + METHODS
        for r in base_stats:
            if r["tolerance"] != tolerance:
                continue
            meta = dict(r, common_bytes=common.get(r["method"]), common_events=len(shared), source="E1.0 reproduction")
            summary.append(meta)
        for key, (actual, size, records, rows, verdicts) in out.items():
            enc, dec, ver, opt, integer = times[key]
            summary.append(dict(tolerance=tolerance, percent=float(g.epsilon * 100), method=key,
                                events=len(events), particles=sum(map(len, events)), actual_bytes=actual,
                                inner_bytes=size.total, zstd_delta_bytes=actual-size.total, ratio=raw_bytes/actual,
                                bits_per_particle=8*actual/sum(map(len, events)),
                                fallback_events=sum(r["fallback"] for r in rows),
                                max_error_exact=str(max(v.maximum_relative_error for v in verdicts)),
                                physical_violations=sum(v.pair_violations for v in verdicts),
                                coordinate_violations=sum(v.coordinate_violations for v in verdicts),
                                encode_s=enc, decode_s=dec, verify_s=ver, optimizer_s=opt, milp_s=integer,
                                cumulative_peak_rss_bytes=rss_peak(), common_bytes=common[key], common_events=len(shared),
                                source="E1.0-A", **asdict(size)))
            if not key.endswith("+zstd"):
                for i, (r, detail, verdict) in enumerate(zip(records, rows, verdicts, strict=True)):
                    event_rows.append(dict(tolerance=tolerance, method=key, event=i, kind=examples[i].category,
                                           n=len(events[i]), common=i in shared, event_bytes_inner=r.bytes,
                                           event_width_bytes=len(r.metadata),
                                           event_payload_bytes=len(r.payload) if not detail["fallback"] else 0,
                                           event_fallback_bytes=len(r.payload) if detail["fallback"] else 0,
                                           physical_violations=verdict.pair_violations,
                                           coordinate_violations=verdict.coordinate_violations,
                                           exact_max_error=str(verdict.maximum_relative_error), **detail))
        for (m, i), row in baseline_rows.items():
            if m in BASE:
                event_rows.append(dict(row, common=i in shared, fallback_reason=row.get("reason", "")))
        print(tolerance, dict(common=len(shared), **{m: out[m][0] for m in METHODS}), flush=True)
        csv_write(args.out / "summary.csv", summary)
        csv_write(args.out / "events.csv", event_rows)
    (args.out / "run.json").write_text(json.dumps(dict(seed=config["seeds"]["development"], events=len(events),
        particles=sum(map(len, events)), repeats=config["repeats"], warmups=config["warmups"], peak_rss_bytes=rss_peak()),
        indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
