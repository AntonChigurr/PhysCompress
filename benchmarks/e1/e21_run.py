"""Development measurements. Candidate work shared across comparison policies."""
import argparse
from collections import defaultdict
from dataclasses import asdict
from fractions import Fraction
import json
from pathlib import Path
from statistics import median
import time

from e2_run import baseline
from generate import generate
from run import csv_write
from physcompress.codec import zstd_wrap
from physcompress.codec_e2 import decode_file, encode_file, raw_record
from physcompress.e21 import HYBRIDS, SCALAR, TREE, event_candidates, shortest
from physcompress.verify import Guarantees, verify_dataset


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results/e2_1"))
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    config = json.loads(Path("configs/e1.json").read_text())
    profiles = json.loads(Path("results/e1/profiles.json").read_text())
    if args.smoke:
        config.update(multiplicities=[2, 4], tolerances=["1/100"], repeats=1, warmups=0)
    examples = generate(config, "development")
    original = tuple(e.event for e in examples)
    summaries, events = [], []
    for tol in config["tolerances"]:
        dest = out / "work" / tol.replace("/", "_")
        dest.mkdir(parents=True, exist_ok=True)
        g = Guarantees(Fraction(tol), **{k: Fraction(v) for k, v in config["guarantees"].items()})
        timings = defaultdict(list)
        final = {}
        last_events = {}
        for rep in range(config["warmups"] + config["repeats"]):
            start = time.perf_counter()
            data, size, rows, diagnostics = baseline(original, g, tuple(profiles[tol]["axis+zstd"]), "event-v2")
            now = time.perf_counter() - start
            policies = {"event-v2": (data, {"header": size.header, "events": size.event_metadata,
                "tree": 0, "shared": 0, "scales": 0, "widths": size.bit_width_metadata,
                "packed": size.payload, "escape": 0, "raw": size.lossless_fallback},
                now, 0., [(x.candidate if hasattr(x, "candidate") else "event-v2",
                           5+len(x.metadata)+len(x.payload), d["fallback"])
                          for x, d in zip(rows, diagnostics, strict=True)])}
            for compact in (True, False):
                measured = {}
                for method in SCALAR + TREE:
                    start = time.perf_counter()
                    mode_rows, optimizer = [], 0.
                    for event in original:
                        cand, info = event_candidates(event, g, compact, (method,))
                        mode_rows.append(cand[method])
                        optimizer += info[method].get("optimizer_s", 0.)
                    measured[method] = (mode_rows, time.perf_counter()-start, optimizer)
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
                        selections.append((choice if row.kind else "raw", row.size.total, row.kind == 0))
                    data, size = encode_file(selected)
                    encode_s = sum(measured[m][1] for m in methods) + time.perf_counter()-start
                    policies[name+("" if compact else "-literal")] = (data, asdict(size), encode_s,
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
                    checks = verify_dataset(original, decoded, g)
                    verify_s = time.perf_counter() - start
                    if not all(check.accepted for check in checks):
                        raise RuntimeError("exact final verification failure")
                    if rep >= config["warmups"]:
                        timings[method].append((encode_s, decode_s, verify_s, optimizer))
                    final[method] = dict(tolerance=tol, percent=100*float(g.epsilon), method=method,
                        actual_bytes=file.stat().st_size, inner_bytes=len(inner), zstd_delta=len(blob)-len(inner),
                        particles=sum(map(len, original)), event_count=len(original), fallbacks=sum(z[2] for z in selection),
                        pair_violations=sum(z.pair_violations for z in checks),
                        coordinate_violations=sum(z.coordinate_violations for z in checks),
                        max_error=float(max(z.maximum_relative_error for z in checks)), **size)
                    if not wrap:
                        last_events[name] = [
                            dict(tolerance=tol, percent=100*float(g.epsilon), method=name,
                                event=i, category=example.category, n=len(example.event), mode=mode,
                                record_bytes=b, fallback=raw, exact_error=str(check.maximum_relative_error))
                            for i, (example, (mode, b, raw), check) in enumerate(
                                zip(examples, selection, checks, strict=True))]
            print(tol, rep+1, "warmup" if rep < config["warmups"] else "measured", flush=True)
        for method, row in final.items():
            row.update(dict(zip(("encode_s", "decode_s", "verification_s", "optimizer_s"),
                                map(median, zip(*timings[method], strict=True)), strict=True)))
            summaries.append(row)
        for group in last_events.values():
            for row, comparator in zip(group, last_events["scalar-hybrid"], strict=True):
                row["bytes_vs_scalar_hybrid"] = row["record_bytes"] - comparator["record_bytes"]
                events.append(row)
        csv_write(out / "summary.csv", summaries)
        csv_write(out / "events.csv", events)


if __name__ == "__main__":
    main()
