"""Generate PNG, SVG and one source CSV per measured E1 figure."""
import argparse
from collections import defaultdict
import csv
from io import StringIO
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def read(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def save(fig, dest, name, source):
    fig.savefig(dest / (name + ".png"), dpi=150)
    svg = StringIO()
    fig.savefig(svg, format="svg", metadata={"Date": None})
    (dest / (name + ".svg")).write_text(
        "\n".join(line.rstrip() for line in svg.getvalue().splitlines()) + "\n",
        encoding="utf-8", newline="\n")
    plt.close(fig)
    with (dest / (name + ".csv")).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(source[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(source)


def line(ax, rows, x, y, methods):
    for name in methods:
        points = sorted((float(r[x]), float(r[y])) for r in rows if r["method"] == name)
        if points:
            xx, yy = zip(*points)
            ax.plot(xx, yy, "o-", label=name)
    ax.legend(frameon=False)


def panel(title, x, y):
    fig, ax = plt.subplots(figsize=(7.2, 4.2), layout="constrained")
    ax.set(title=title, xlabel=x, ylabel=y)
    ax.grid(alpha=.24)
    return fig, ax


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("results", nargs="?", type=Path, default=Path("results/e1"))
    out = parser.parse_args().results
    plots = out / "figures"
    plots.mkdir(exist_ok=True)
    summary, events = read(out / "summary.csv"), read(out / "events.csv")
    plt.rcParams.update({"svg.hashsalt": "physcompress-e1", "axes.spines.top": False,
                         "axes.spines.right": False, "font.family": "DejaVu Sans"})
    comparison = ["uniform", "axis", "greedy", "phys"]
    wrapped = ["raw+zstd", "float32+zstd", "uniform+zstd", "axis+zstd", "greedy+zstd", "phys+zstd"]
    focus = "1/100"

    src = [r for r in summary if r["method"] in wrapped + ["phys"]]
    fig, ax = panel("Lossless and lossy file sizes relative to raw", "Physical tolerance (%)", "Raw bytes / file bytes")
    line(ax, src, "percent", "ratio", wrapped + ["phys"])
    ax.set_xscale("log")
    save(fig, plots, "01_compression_ratio", src)

    grouped = defaultdict(lambda: [0, 0])
    for r in events:
        if r["tolerance"] == focus and r["method"] in comparison + ["raw"]:
            k = r["method"], int(r["n"])
            grouped[k][0] += int(r["event_bytes_inner"])
            grouped[k][1] += int(r["n"])
    src = [dict(method=m, n=n, bytes=b, particles=p, bits_per_particle=8*b/p)
           for (m, n), (b, p) in sorted(grouped.items())]
    fig, ax = panel("Unwrapped event-record cost at 1% tolerance", "Particles per event",
                    "Bits per particle, excluding shared file header")
    line(ax, src, "n", "bits_per_particle", comparison + ["raw"])
    ax.set_xticks(sorted({r["n"] for r in src}))
    save(fig, plots, "02_bits_by_multiplicity", src)

    src = [r for r in summary if r["method"] in comparison]
    fig, ax = panel("Convex versus uniform and greedy allocation", "Physical tolerance (%)", "Actual file bytes")
    line(ax, src, "percent", "actual_bytes", comparison)
    ax.set_xscale("log")
    save(fig, plots, "03_allocation_comparison", src)

    src = [r for r in summary if r["method"] in comparison and r["tolerance"] == focus]
    sections = ["header", "event_metadata", "bit_width_metadata", "payload", "lossless_fallback"]
    fig, ax = panel("Binary file composition at 1% tolerance", "Method", "Bytes")
    bottom = np.zeros(len(src))
    for sec in sections:
        heights = np.array([int(r[sec]) for r in src])
        ax.bar([r["method"] for r in src], heights, bottom=bottom, label=sec.replace("_", " "))
        bottom += heights
    ax.legend(frameon=False)
    save(fig, plots, "04_file_breakdown", src)

    src = [r for r in summary if r["method"] in ["greedy", "phys", "phys-noscreen", "phys+zstd"]]
    fig, sub = plt.subplots(1, 2, figsize=(9, 3.9), layout="constrained")
    for ax, key, title in zip(sub, ["optimizer_s", "encode_s"], ["Optimizer", "Full encoding"], strict=True):
        line(ax, src, "percent", key, ["greedy", "phys", "phys-noscreen", "phys+zstd"])
        ax.set(title=title, xlabel="Tolerance (%)", ylabel="Median seconds per corpus", xscale="log")
        ax.grid(alpha=.24)
    save(fig, plots, "05_runtime", src)

    src = [r for r in events if r["tolerance"] == focus and r["method"] in comparison]
    fig, ax = panel("Exact maximum pair error per event at 1% tolerance",
                    "Maximum pair relative error (%)", "Cumulative fraction of events")
    for method in comparison:
        x = sorted(100*float(r["max_error"]) for r in src if r["method"] == method)
        ax.step(x, np.arange(1, len(x)+1)/len(x), where="post", label=method)
    ax.axvline(1, ls="--", color="black", lw=1)
    ax.legend(frameon=False)
    save(fig, plots, "06_physical_error", src)

    src = [dict(r, fallback_fraction=int(r["fallback_events"])/int(r["events"]))
           for r in summary if r["method"] in comparison + ["float32"]]
    fig, ax = panel("Lossless fallback frequency", "Physical tolerance (%)", "Fraction of events")
    line(ax, src, "percent", "fallback_fraction", comparison + ["float32"])
    ax.set_xscale("log")
    save(fig, plots, "07_fallbacks", src)

    src = []
    for t in sorted({r["tolerance"] for r in events}):
        rows = [r for r in events if r["tolerance"] == t and r["method"] == "phys"
                and r.get("width_bits") and r.get("model_bits") and r["fallback"] == "False"]
        if rows:
            particles = sum(int(r["n"]) for r in rows)
            for stage, field, multiplier in (
                ("continuous model", "model_bits", 1), ("rounded widths", "width_bits", 1),
                ("record incl. widths + padding", "event_bytes_inner", 8),
            ):
                value = sum(float(r[field])*multiplier for r in rows)
                src.append(dict(method=stage, percent=float(rows[0]["percent"]), events=len(rows),
                                particles=particles, saved_bits_per_particle=192-value/particles))
    fig, ax = panel("Savings on the same successfully packed PhysCompress events",
                    "Physical tolerance (%)", "Bits saved per particle vs 192 raw coordinate bits")
    line(ax, src, "percent", "saved_bits_per_particle", list(dict.fromkeys(r["method"] for r in src)))
    ax.set_xscale("log")
    save(fig, plots, "08_model_vs_realized", src)

    src = [dict(r, screened_fraction=int(r["screened_pairs"])/max(1, int(r["optimizer_pairs"])))
           for r in summary if r["method"] in ("phys", "phys-noscreen")]
    fig, sub = plt.subplots(1, 2, figsize=(9, 3.9), layout="constrained")
    for ax, key, title, ylabel in zip(sub, ("screened_fraction", "optimizer_s"),
        ("Exact cap screening", "Optimization time with screening"), ("Pairs screened / pairs examined", "Median seconds"), strict=True):
        line(ax, src, "percent", key, ["phys", "phys-noscreen"])
        ax.set(title=title, xlabel="Tolerance (%)", ylabel=ylabel, xscale="log")
        ax.grid(alpha=.24)
    save(fig, plots, "09_screening", src)

    src = [r for r in events if r["method"] == "phys" and r.get("numerical_gap_bits")
           and r["fallback"] == "False"]
    fig, ax = panel("Numerical optimality-gap diagnostics", "Gap estimate (model bits per event)",
                    "Cumulative fraction of reported events")
    for percent in sorted({float(r["percent"]) for r in src}):
        x = sorted(float(r["numerical_gap_bits"]) for r in src if float(r["percent"]) == percent)
        ax.step(x, np.arange(1, len(x)+1)/len(x), where="post", label=f"{percent:g}%")
    ax.set_xscale("symlog", linthresh=1e-7)
    ax.legend(frameon=False)
    save(fig, plots, "10_numerical_gaps", src)


if __name__ == "__main__":
    main()
