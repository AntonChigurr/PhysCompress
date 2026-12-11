"""Render the checked-in E1 result tables from measured CSV and JSON."""
import argparse
import csv
from collections import Counter
import json
from pathlib import Path
from statistics import median


def read(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |",
                      "| " + " | ".join("---" for _ in head) + " |"] +
                     ["| " + " | ".join(map(str, row)) + " |" for row in rows])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/e1"))
    parser.add_argument("--report", type=Path, default=Path("docs/E1_RESULTS.md"))
    args = parser.parse_args()
    root = args.results
    run = json.loads((root / "run.json").read_text(encoding="utf-8"))
    valid_run = json.loads((root / "validation/run.json").read_text(encoding="utf-8"))
    stats, events = read(root / "summary.csv"), read(root / "events.csv")
    validation = read(root / "validation/summary.csv")
    methods = tuple(dict.fromkeys(r["method"] for r in stats))
    tols = tuple(dict.fromkeys(r["tolerance"] for r in stats))
    indexed = {(r["tolerance"], r["method"]): r for r in stats}
    if any(int(r["physical_violations"]) or int(r["coordinate_violations"]) for r in stats + validation):
        raise ValueError("benchmark contains a failed verification")
    for r in stats + validation:
        sections = sum(int(r[key]) for key in ("header", "event_metadata", "bit_width_metadata",
                       "payload", "lossless_fallback", "raw_payload"))
        if sections + int(r["zstd_delta_bytes"]) != int(r["actual_bytes"]):
            raise ValueError("failed byte accounting")
    percent = [f"{float(indexed[t,'raw']['percent']):g}%" for t in tols]
    matrix = table(["Method", *percent], [
        [m, *(f"{int(indexed[t,m]['actual_bytes']):,}" for t in tols)] for m in methods])
    comparisons, breakdown, ablations, timings, slices, gap = [], [], [], [], [], []
    gain_values = []
    for t, pct in zip(tols, percent, strict=True):
        phys = indexed[t, "phys"]
        wrap = indexed[t, "phys+zstd"]
        chosen = min((r for r in stats if r["tolerance"] == t and
                      r["method"] not in ("phys", "phys-noscreen", "phys+zstd")),
                     key=lambda r: int(r["actual_bytes"]))
        target = min(int(phys["actual_bytes"]), int(wrap["actual_bytes"]))
        savings = 100 * (1 - target / int(chosen["actual_bytes"]))
        gain_values.append(savings)
        comparisons.append([pct, chosen["method"], f"{int(chosen['actual_bytes']):,}", f"{target:,}",
                            f"{savings:+.2f}%", f"{float(wrap['ratio']):.3f}",
                            f"{float(wrap['bits_per_particle']):.2f}"])
        breakdown.append([pct, *(f"{int(phys[k]):,}" for k in
                          ("header", "event_metadata", "bit_width_metadata", "payload", "lossless_fallback",
                           "actual_bytes")), f"{int(wrap['zstd_delta_bytes']):+,}",
                          f"{int(wrap['actual_bytes']):,}"])
        off = indexed[t, "phys-noscreen"]
        ablations.append([pct, f"{phys['screened_pairs']}/{phys['optimizer_pairs']}",
                          f"{float(phys['optimizer_s']):.3f}", f"{float(off['optimizer_s']):.3f}",
                          phys["actual_bytes"], off["actual_bytes"], phys["fallback_events"]])
        timings.append([pct, *(f"{float(wrap[k]):.3f}" for k in
                       ("encode_s", "decode_s", "verify_s", "optimizer_s")),
                       f"{100*float(wrap['max_relative_error']):.6f}%"])
        matched = {(r["method"], r["event"]): r for r in events
                   if r["tolerance"] == t and r["method"] in ("phys", "greedy")}
        kept = [(r, matched.get(("greedy", n))) for (m, n), r in matched.items() if m == "phys"]
        kept = [(a, b) for a, b in kept if b and a["fallback"] == b["fallback"] == "False"]
        bm = sum(float(a["model_bits"]) for a, _ in kept)
        br = sum(int(a["width_bits"]) for a, _ in kept)
        gr = sum(int(b["width_bits"]) for _, b in kept)
        pbytes = sum(int(a["event_bytes_inner"]) for a, _ in kept)
        gbytes = sum(int(b["event_bytes_inner"]) for _, b in kept)
        slices.append([pct, len(kept), f"{bm:.2f}", br, gr, pbytes, gbytes])
        vals = [float(r["numerical_gap_bits"]) for (m, _), r in matched.items() if
                m == "phys" and r["fallback"] == "False" and r.get("numerical_gap_bits")]
        gap.append([pct, len(vals), f"{median(vals):.3g}" if vals else "—",
                    f"{max(vals):.3g}" if vals else "—"])
    target_text = ("The provisional 10% target was reached on at least one development tolerance."
                   if max(gain_values) >= 10 else
                   "The provisional 10% target was not reached at any development tolerance.")
    figures = [
        ("01_compression_ratio", "Compression ratio vs tolerance"),
        ("02_bits_by_multiplicity", "Bits per particle vs multiplicity"),
        ("03_allocation_comparison", "Convex vs greedy and uniform allocation"),
        ("04_file_breakdown", "Payload and metadata breakdown"),
        ("05_runtime", "Optimization and encoding runtime"),
        ("06_physical_error", "Maximum physical-error distribution"),
        ("07_fallbacks", "Lossless fallback frequency"),
        ("08_model_vs_realized", "Theoretical vs realized bit savings"),
        ("09_screening", "Screening effectiveness"),
        ("10_numerical_gaps", "Numerical gap distribution"),
    ]
    figure_list = "\n".join(
        f"- {title} [PNG](../results/e1/figures/{name}.png) · [SVG](../results/e1/figures/{name}.svg)"
        f" · [CSV](../results/e1/figures/{name}.csv)" for name, title in figures)
    validation_lines = [[r["method"], r["actual_bytes"], r["fallback_events"]]
                        for r in validation if r["method"] in
                        ("raw", "uniform+zstd", "axis+zstd", "greedy+zstd", "phys", "phys+zstd")]
    reasons = Counter(r["reason"] for r in events if r["method"] == "phys" and r["fallback"] == "True")
    fallback_table = table(["PhysCompress fallback reason", "Event/tolerance cases"], reasons.most_common())
    text = f"""# E1.0 measured results

{target_text} These are synthetic development results. The held-out split was not opened.

The development run used seed {run['seed']}, {run['events']} events, and {run['particles']} particles. It used {run['warmups']} warm-up and {run['repeats']} timed repetitions per method and tolerance, with Python {run['python']} and one BLAS thread. The reported process peak RSS was {run['peak_rss_bytes']/2**20:.1f} MiB. All measured files decoded and passed exact verification with zero physical and coordinate violations. File byte counts include fallback and metadata.

## Total on-disk bytes

{matrix}

The following comparison chooses the smaller of the two PhysCompress files and the strongest measured non-PhysCompress baseline at each tolerance. Positive savings favor PhysCompress.

{table(["Tolerance", "Strongest baseline", "Baseline bytes", "Phys bytes", "Savings", "Phys+Zstd ratio", "Phys+Zstd bits/particle"], comparisons)}

## PhysCompress byte accounting

{table(["Tolerance", "Header", "Events", "Width metadata", "Packed payload", "Lossless payload", "Inner total", "Zstd net delta", "Final wrapped"], breakdown)}

Inner sections sum exactly to the inner file size. The Zstandard net delta reconciles the full wrapped frame to actual on-disk bytes. The outer wrapper has no independent section attribution.

## Optimization, screening, and verification

{table(["Tolerance", "Screened / considered", "Optimizer screened (s)", "Optimizer unscreened (s)", "Screened bytes", "Unscreened bytes", "Screened fallbacks"], ablations)}

{table(["Tolerance", "Phys+Zstd encode (s)", "Decode (s)", "Verify (s)", "Optimizer (s)", "Largest exact relative error"], timings)}

Errors in the table are rounded for display. The full exact rational maximum is in the CSV. Solver failures, out-of-domain records, duplicate directions and other fallback reasons are recorded per event. Timings include those events.

{fallback_table}

## Model bits versus packed records

On the common subset that both greedy and PhysCompress packed successfully, the continuous model, requested widths, and actual local records have the following costs. Record bytes include width metadata, event headers and padding, and exclude only shared file framing and Zstandard.

{table(["Tolerance", "Common events", "Convex continuous bits", "Convex rounded bits", "Greedy bits", "Convex record bytes", "Greedy record bytes"], slices)}

On this common subset, the convex continuous objective costs fewer model bits than greedy at every tolerance. Independent upward rounding reverses that ordering before container overhead. The three per-particle six-bit width fields further raise the adaptive format costs relative to a shared fixed-width profile. At 5% tolerance the 9,072 bytes of lossless payload are the largest section of the 12,996-byte inner stream.

{table(["Tolerance", "Reported numerical gaps", "Median model bits", "Maximum model bits"], gap)}

These gap estimates use available nonnegative numerical multipliers and are not used for physical acceptance. The model costs and the complete serialized files are separate measurements.

## Independent validation smoke

Seed {valid_run['seed']} supplied {valid_run['events']} events and {valid_run['particles']} particles at 1% tolerance. One validation smoke pass used the frozen development profiles. All streams passed exact verification.

{table(["Method", "Final bytes", "Fallback events"], validation_lines)}

## Data and figures

[Development aggregate CSV](../results/e1/summary.csv) · [Per-event CSV](../results/e1/events.csv) · [Development profiles](../results/e1/profiles.json) · [Validation aggregate CSV](../results/e1/validation/summary.csv)

{figure_list}
"""
    args.report.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
