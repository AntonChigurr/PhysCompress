"""Bounded E1 benchmark. Every measured file is independently decoded and verified."""
import argparse
from dataclasses import asdict
from fractions import Fraction
import csv
import ctypes
import json
import math
import os
from pathlib import Path
import platform
from statistics import median
import time

from generate import generate
from physcompress.codec import Domains, decode_file, zstd_wrap
from physcompress.encode import encode_dataset
from physcompress.verify import Guarantees, verify_dataset


def csv_write(path, rows):
    if not rows:
        raise ValueError("empty table")
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def rss_peak():
    if os.name == "nt":
        from ctypes import wintypes

        class Counters(ctypes.Structure):
            _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD)] + [
                (name, ctypes.c_size_t) for name in (
                    "peak", "working", "peak_paged", "paged",
                    "peak_nonpaged", "nonpaged", "pagefile", "peak_pagefile")
            ]
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.GetCurrentProcess.restype = wintypes.HANDLE
        get_info = ctypes.WinDLL("psapi", use_last_error=True).GetProcessMemoryInfo
        get_info.argtypes = (wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD)
        info = Counters()
        info.size = ctypes.sizeof(info)
        if not get_info(kernel.GetCurrentProcess(), ctypes.byref(info), info.size):
            raise ctypes.WinError(ctypes.get_last_error())
        return info.peak
    import resource
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if platform.system() == "Darwin" else value * 1024


def tune(events, guarantees, domains):
    # Search profiles independently for compressed and uncompressed baselines.
    lowest = tuple(math.ceil(math.log2(s/h)) for s, h in zip(domains.scales, (
        math.log1p(float(guarantees.energy_factor - 1)), float(guarantees.x_cap),
        float(guarantees.y_cap)), strict=True))
    grid = sorted({max(lowest), 13, 14, 15, 16, 17, 18, 20, 22, 24, 28, 32})
    uniform = [(w,)*3 for w in grid]
    axis = [tuple(min(32, v + k) for v in lowest) for k in (0, 1, 2, 3, 5, 7, 10, 15)]
    axis += [(lowest[0], w, w) for w in (13, 14, 15, 16, 18, 22, 28, 32)]
    axis += [(lowest[0] + e, w, w + d) for w in (13, 15, 18, 22)
             for e, d in ((0, 2), (1, -2), (1, 2))]
    profiles = {}
    for name, candidates in (("uniform", uniform), ("axis", axis)):
        best = {}
        for widths in sorted(set(candidates)):
            blob, _, _ = encode_dataset(events, guarantees, domains, name, widths)
            for suffix, size in (("", len(blob)), ("+zstd", len(zstd_wrap(blob)))):
                key = name + suffix
                best[key] = min(best.get(key, (math.inf, ())), (size, widths))
        profiles.update({name: widths for name, (_, widths) in best.items()})
    return profiles


def measure(variants, events, guarantees, domains, repeats, warmups, work):
    samples = {name: [] for name, _ in variants}
    event_samples = {name: [[] for _ in events] for name, _ in variants}
    data = {}
    for trial in range(warmups + repeats):
        encodings = {}
        for name, profile in variants:
            base = name.removesuffix("+zstd")
            start = time.perf_counter()
            cached = encodings.get((base, profile))
            if cached is None:
                before = time.perf_counter()
                inner, size, detail = encode_dataset(events, guarantees, domains, base, profile)
                cached = inner, size, detail, time.perf_counter() - before
                encodings[base, profile] = cached
            inner, size, detail, encoder_time = cached
            start = time.perf_counter()
            blob = zstd_wrap(inner) if name.endswith("+zstd") else inner
            target = work / (name + ".pc")
            target.write_bytes(blob)
            enc = encoder_time + time.perf_counter() - start
            actual_size = target.stat().st_size
            start = time.perf_counter()
            decode_times = []
            restored = decode_file(target.read_bytes(), decode_times)
            dec = time.perf_counter() - start
            start = time.perf_counter()
            verify_times = []
            verified = verify_dataset(events, restored, guarantees, verify_times)
            check = time.perf_counter() - start
            if actual_size != len(blob) or size.total != len(inner) or not all(v.accepted for v in verified):
                raise RuntimeError(f"file accounting or verification failed: {name}")
            if trial >= warmups:
                samples[name].append((enc, dec, check, sum(d.get("optimizer_seconds", 0) for d in detail)))
                for history, row, dt, vt in zip(event_samples[name], detail, decode_times, verify_times, strict=True):
                    history.append((row["event_encode_s"], dt, vt, row.get("optimizer_seconds", 0)))
                if name not in data:
                    data[name] = (actual_size, size, tuple(dict(row) for row in detail), verified, rss_peak())
    for name, (_, _, detail, _, _) in data.items():
        for row, history in zip(detail, event_samples[name], strict=True):
            row.update(zip(("event_encode_s", "event_decode_s", "event_verify_s", "optimizer_seconds"),
                           map(median, zip(*history))))
    return data, {name: list(map(median, zip(*rows))) for name, rows in samples.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("configs/e1.json"))
    parser.add_argument("--out", type=Path, default=Path("results/e1"))
    parser.add_argument("--split", choices=("development", "validation"), default="development")
    parser.add_argument("--profiles", type=Path, help="development profiles for validation")
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    if args.split == "validation" and not args.profiles:
        parser.error("validation requires frozen development profiles")
    if args.smoke:
        config.update(multiplicities=[2, 4], tolerances=["1/100"], repeats=1, warmups=0)
    out = args.out
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    examples = generate(config, args.split)
    events = tuple(row.event for row in examples)
    domains = Domains(**{k: tuple(v) for k, v in config["domains"].items()})
    particles = sum(map(len, events))
    summary, details, profiles = [], [], {}
    frozen = json.loads(args.profiles.read_text(encoding="utf-8")) if args.profiles else None
    print(f"{args.split}: {len(events)} events, {particles} particles", flush=True)
    for tolerance in config["tolerances"]:
        guarantee = Guarantees(Fraction(tolerance), **{k: Fraction(v) for k, v in config["guarantees"].items()})
        chosen = frozen[tolerance] if frozen else tune(events, guarantee, domains)
        profiles[tolerance] = chosen
        variants = [(name, tuple(chosen.get(name, (16,)*3))) for name in
                    ("raw", "raw+zstd", "float32", "float32+zstd", "uniform", "uniform+zstd",
                     "axis", "axis+zstd", "greedy", "greedy+zstd", "phys", "phys+zstd", "phys-noscreen")]
        data, med = measure(variants, events, guarantee, domains, config["repeats"], config["warmups"], work)
        raw = data["raw"][0]
        for method, (size, breakdown, rows, verdicts, peak) in data.items():
            encode, decode, check, opt = med[method]
            maximum = max(v.maximum_relative_error for v in verdicts)
            entry = dict(tolerance=tolerance, percent=float(guarantee.epsilon*100), method=method,
                         events=len(events), particles=particles, actual_bytes=size, inner_bytes=breakdown.total,
                         zstd_delta_bytes=size-breakdown.total, ratio=raw/size, bits_per_particle=8*size/particles,
                         max_error_exact=str(maximum), max_relative_error=float(maximum),
                         physical_violations=sum(v.pair_violations for v in verdicts),
                         coordinate_violations=sum(v.coordinate_violations for v in verdicts),
                         fallback_events=sum(r.get("fallback", False) for r in rows),
                         encode_s=encode, decode_s=decode, verify_s=check, optimizer_s=opt,
                         cumulative_peak_rss_bytes=peak,
                         screened_pairs=sum(r.get("screened", 0) for r in rows),
                         optimizer_pairs=sum(r.get("pairs", 0) for r in rows), **asdict(breakdown))
            summary.append(entry)
            for event_id, (example, row, v) in enumerate(zip(examples, rows, verdicts, strict=True)):
                details.append(dict(tolerance=tolerance, percent=entry["percent"], method=method,
                    event=event_id, kind=example.category, n=len(example.event), pair_count=v.pairs,
                    exact_max_error=str(v.maximum_relative_error), max_error=float(v.maximum_relative_error),
                    physical_violations=v.pair_violations, coordinate_violations=v.coordinate_violations,
                    **row))
        csv_write(out / "summary.csv", summary)
        csv_write(out / "events.csv", details)
        (out / "profiles.json").write_text(json.dumps(profiles, indent=2) + "\n", encoding="utf-8", newline="\n")
        reporting = {k: data[k][0] for k in ("raw+zstd", "float32+zstd", "uniform+zstd",
                                             "axis+zstd", "greedy+zstd", "phys", "phys+zstd")}
        print(tolerance, reporting, flush=True)
    machine = os.environ.get("PROCESSOR_IDENTIFIER") or platform.processor()
    meta = dict(split=args.split, seed=config["seeds"][args.split], events=len(events), particles=particles,
                repeats=config["repeats"], warmups=config["warmups"], python=platform.python_version(),
                operating_system=platform.platform(), processor=machine, peak_rss_bytes=rss_peak())
    (out / "run.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
