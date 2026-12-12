"""Aggregate E2 event results and make figures with exportable plot data."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np

from plots import line, panel, plt, read, save
from run import csv_write

FOCUS = "1/100"
FIELDS = ("header", "events", "tree", "shared", "scales", "widths", "packed", "escape", "raw")
KINDS = {
    "almost_collinear": "almost_collinear",
    "exact_collinear": "exact_collinear",
    "out of domain": "out_of_domain",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results/e2"))
    out = parser.parse_args().out
    summary, events = read(out / "summary.csv"), read(out / "events.csv")
    figs = out / "figures"
    figs.mkdir(exist_ok=True)
    plt.rcParams.update({"svg.hashsalt": "physcompress-e2", "axes.spines.top": False,
                         "axes.spines.right": False})
    old = [r for r in read(Path("results/e1a/events.csv")) if r["method"] == "phys"]
    bound = {(r["tolerance"], r["event"]) for r in read(Path("results/e1a/width_limit_certificates.csv"))
             if r["exact_box_infeasible"] == "True"}
    audited = []
    for r in old:
        why = r["reason"].lower()
        fallback = r["fallback"] == "True"
        row = dict(tolerance=r["tolerance"], event=r["event"], kind=r["kind"], fallback=fallback,
                   reason=r["reason"])
        row.update({key.replace(" ", "_"): r["kind"] == category for key, category in KINDS.items()})
        row.update(exact_box_infeasible=(r["tolerance"], r["event"]) in bound,
                   solver_failure=fallback and ("slsqp" in why or "residual" in why),
                   decoder_precision_failure=fallback and any(x in why for x in ("exact verification", "decoder", "precision", "quantized")))
        audited.append(row)
    csv_write(out / "fallback_audit.csv", audited)
    groups = defaultdict(Counter)
    for r in events:
        totals = groups[r["tolerance"], r["method"], r["kind"]]
        totals.update(events=1, particles=int(r["n"]), record_bytes=int(r["record_bytes"]),
                      fallbacks=r["fallback"] == "True", raw_bytes=int(r["raw"]),
                      recovered=r["recovered"] == "True", escape_bytes=int(r["escape"]))
    by_kind = [dict(tolerance=t, percent=100*float(Fraction(t)), method=m,
                    kind=k, **v) for (t, m, k), v in groups.items()]
    csv_write(out / "category.csv", by_kind)

    best = ["event-v2", "scalar-noescape", "scalar-global", "scalar-local",
            "scalar-shared", "tree-uniform", "tree-greedy", "tree-convex"]
    wrapped = [r for r in summary if r["method"].endswith("+zstd")]
    fig, ax = panel("Complete files with Zstandard", "Physical tolerance (%)", "Raw bytes / file bytes")
    line(ax, wrapped, "percent", "ratio", [m+"+zstd" for m in best])
    ax.set_xscale("log")
    save(fig, figs, "01_compression_ratio", wrapped)

    primary = [r for r in summary if r["tolerance"] == FOCUS and "+" not in r["method"]]
    fig, ax = panel("Binary record costs at 1% tolerance", "Method", "Unwrapped bytes")
    names = [r["method"] for r in primary]
    bottom = np.zeros(len(names))
    for field in FIELDS:
        y = np.array([int(r[field]) for r in primary])
        ax.bar(names, y, bottom=bottom, label=field)
        bottom += y
    ax.tick_params(axis="x", rotation=40)
    ax.legend(frameon=False, ncols=3)
    save(fig, figs, "02_metadata", primary)

    selected = ["scalar-global", "scalar-local", "tree-convex"]
    recovered = [r for r in by_kind if r["method"] in selected]
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.8), layout="constrained", sharey=True)
    kinds = ("almost_collinear", "exact_collinear", "out_of_domain")
    for i, (ax, kind) in enumerate(zip(axes, kinds, strict=True)):
        line(ax, [r for r in recovered if r["kind"] == kind], "percent", "recovered", selected)
        ax.set(title=kind.replace("_", " "), xlabel="Tolerance (%)", xscale="log", ylim=(-.3, 6.3))
        if i:
            ax.get_legend().remove()
        else:
            ax.set_ylabel("Previously raw events recovered")
    save(fig, figs, "03_fallback_recovery", recovered)

    physical = [r for r in events if r["tolerance"] == FOCUS and r["method"] in best]
    fig, ax = panel("Exact maximum pair error by event at 1%", "Maximum pair relative error (%)",
                    "Cumulative fraction of events")
    for method in best:
        x = sorted(100*float(r["max_error"]) for r in physical if r["method"] == method)
        ax.step(x, np.arange(1, len(x)+1)/len(x), where="post", label=method)
    ax.axvline(1, ls="--", color="black", lw=1)
    ax.legend(frameon=False)
    save(fig, figs, "04_physical_error", physical)

    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.8), layout="constrained")
    selected = ["event-v2+zstd", "scalar-global+zstd", "tree-uniform+zstd", "tree-convex+zstd"]
    for i, (ax, (key, title)) in enumerate(zip(axes, (("encode_s", "Encode"), ("decode_s", "Decode"),
                                ("verification_s", "Exact verification")), strict=True)):
        line(ax, wrapped, "percent", key, selected)
        ax.set(title=title, xlabel="Tolerance (%)", ylabel="Seconds per corpus", xscale="log")
        if i:
            ax.get_legend().remove()
    save(fig, figs, "05_runtime", wrapped)


if __name__ == "__main__":
    main()
