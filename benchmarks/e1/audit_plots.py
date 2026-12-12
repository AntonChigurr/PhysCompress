"""Seven E1.0-A figures from the measured CSV files."""
import argparse
from collections import Counter
from pathlib import Path

from plots import line, panel, read, save
import matplotlib.pyplot as plt
import numpy as np

NEW = ("independent-v1", "joint-v1", "greedy-v2", "independent-v2", "joint-v2", "event-v2")
METHODS = ("greedy", "phys", *NEW)
FOCUS = "1/100"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("results", nargs="?", type=Path, default=Path("results/e1a"))
    args = parser.parse_args()
    out = args.results / "figures"
    out.mkdir(exist_ok=True)
    rows, events = read(args.results / "summary.csv"), read(args.results / "events.csv")
    plt.rcParams.update({"svg.hashsalt": "physcompress-e1a", "axes.spines.top": False,
                         "axes.spines.right": False, "font.family": "DejaVu Sans"})
    tols = dict.fromkeys((r["tolerance"], float(r["percent"])) for r in rows)
    index = {(r["tolerance"], r["method"]): r for r in rows}

    src = []
    for t, percent in tols:
        matching = [r for r in events if r["tolerance"] == t and r["method"] == "joint-v1"
                    and r.get("milp_incumbent") and r.get("ceiling_bits") and r.get("bounded_model_bits")]
        for name, field in (("bounded continuous", "bounded_model_bits"),
                            ("independent ceiling", "ceiling_bits"), ("local MILP", "milp_incumbent")):
            src.append(dict(method=name, percent=percent, events=len(matching),
                            bits=sum(float(r[field]) for r in matching)))
    fig, ax = panel("Bits on events with a local MILP incumbent", "Physical tolerance (%)", "Total model payload bits")
    line(ax, src, "percent", "bits", ("bounded continuous", "independent ceiling", "local MILP"))
    ax.set_xscale("log")
    save(fig, out, "01_continuous_discrete_bits", src)

    src = [index[FOCUS,m] for m in METHODS]
    fig, ax = panel("Width metadata and event framing at 1%", "Method", "Inner bytes")
    labels = [s["method"] for s in src]
    width = np.asarray([int(r["bit_width_metadata"]) for r in src])
    ax.bar(labels, width, label="width metadata")
    ax.bar(labels, [int(r["event_metadata"]) for r in src], bottom=width, label="event records")
    ax.tick_params(axis="x", rotation=28)
    ax.legend(frameon=False)
    save(fig, out, "02_metadata", src)

    src = [dict(method=m, bare=int(index[FOCUS,m]["actual_bytes"]),
                wrapped=int(index[FOCUS,m+"+zstd"]["actual_bytes"])) for m in METHODS]
    fig, ax = panel("Complete development file at 1%", "Method", "Actual bytes")
    positions = np.arange(len(src))
    ax.bar(positions-.18, [r["bare"] for r in src], width=.35, label="inner file")
    ax.bar(positions+.18, [r["wrapped"] for r in src], width=.35, label="plus Zstandard")
    ax.set_xticks(positions, [r["method"] for r in src], rotation=28)
    ax.legend(frameon=False)
    save(fig, out, "03_actual_bytes", src)

    selected = ["raw+zstd", "greedy+zstd", "phys+zstd", "joint-v1+zstd", "greedy-v2+zstd",
                "joint-v2+zstd", "event-v2+zstd"]
    src = [r for r in rows if r["method"] in selected]
    fig, ax = panel("Compression ratio on complete development events", "Physical tolerance (%)", "Canonical raw bytes / actual bytes")
    line(ax, src, "percent", "ratio", selected)
    ax.set_xscale("log")
    save(fig, out, "04_compression_ratio", src)

    src = []
    for t, percent in tols:
        for m in ("independent-v2", "joint-v2", "event-v2"):
            for suffix in ("", "+zstd"):
                control = int(index[t, "greedy-v2"+suffix]["actual_bytes"])
                actual = int(index[t, m+suffix]["actual_bytes"])
                src.append(dict(method=m+suffix, percent=percent, control_bytes=control, actual_bytes=actual,
                                savings_bytes=control-actual))
    fig, ax = panel("Incremental savings under the same v2 format", "Physical tolerance (%)",
                    "Bytes saved relative to matched greedy v2")
    line(ax, src, "percent", "savings_bytes", sorted({r["method"] for r in src}))
    ax.set_xscale("log")
    ax.axhline(0, color="black", linewidth=.8)
    save(fig, out, "05_same_format_increment", src)

    src = [dict(r, savings_bytes=int(index[FOCUS,"greedy-v2+zstd"]["actual_bytes"])-int(r["actual_bytes"]))
           for r in rows if r["tolerance"] == FOCUS and r["method"] in tuple(m+"+zstd" for m in METHODS)]
    fig, ax = panel("Runtime versus savings at 1% tolerance", "Median encoding seconds", "Bytes saved vs greedy v2 + Zstd")
    for r in src:
        ax.scatter(float(r["encode_s"]), r["savings_bytes"], label=r["method"])
    ax.legend(frameon=False, fontsize=8)
    save(fig, out, "06_runtime_vs_savings", src)

    counts = Counter((r["tolerance"], r["method"], r["fallback_reason"]) for r in events
                     if r["fallback"] == "True" and r["method"] in NEW)
    src = [dict(tolerance=t, method=m, reason=c, count=n) for (t,m,c),n in sorted(counts.items())]
    fig, ax = panel("Lossless events at 1% tolerance", "Method", "Event count")
    bottom = np.zeros(len(NEW))
    for cause in sorted({r["reason"] for r in src}):
        values = np.asarray([counts[FOCUS,m,cause] for m in NEW])
        ax.bar(NEW, values, bottom=bottom, label=cause)
        bottom += values
    ax.tick_params(axis="x", rotation=28)
    ax.legend(frameon=False, fontsize=8)
    save(fig, out, "07_fallback_reasons", src)


if __name__ == "__main__":
    main()
