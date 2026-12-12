"""Plot the development benchmark from the published source CSVs."""
import argparse
from pathlib import Path

from plots import line, panel, plt, read, save

POLICIES = ("event-v2", "scalar-global", "scalar-local", "scalar-shared",
            "scalar-hybrid", "tree-uniform", "tree-greedy", "tree-convex", "hybrid", "hybrid-convex")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results/e2_1"))
    root = parser.parse_args().out
    dest = root / "figures"
    dest.mkdir(exist_ok=True)
    summary, events = read(root / "summary.csv"), read(root / "events.csv")
    plt.rcParams.update({"svg.hashsalt": "physcompress-e21", "axes.spines.top": False,
                         "axes.spines.right": False})
    compare = [m+"+zstd" for m in POLICIES if m in
               ("event-v2", "scalar-hybrid", "tree-greedy", "hybrid", "hybrid-convex")]
    rows = [r for r in summary if r["method"] in compare]
    fig, ax = panel("Development comparison", "Physical tolerance (%)", "Complete wrapped bytes")
    line(ax, rows, "percent", "actual_bytes", compare)
    ax.set_xscale("log")
    save(fig, dest, "01_complete_bytes", rows)
    names = ("hybrid", "hybrid-convex")
    rows = [r for r in events if r["method"] in names]
    fig, ax = panel("Event-local change relative to scalar hybrid", "Development event", "Inner record difference (bytes)")
    for method in names:
        chosen = [r for r in rows if r["method"] == method and r["tolerance"] == "1/100"]
        ax.scatter([int(r["event"]) for r in chosen], [int(r["bytes_vs_scalar_hybrid"]) for r in chosen],
                   label=method, alpha=.7)
    ax.axhline(0, color="black", lw=.8)
    ax.legend(frameon=False)
    save(fig, dest, "02_paired_events_at_1pct", rows)
    names = ["scalar-hybrid", "scalar-hybrid-literal", "hybrid", "hybrid-literal"]
    rows = [r for r in summary if r["method"] in names]
    fig, ax = panel("Compact common exponent encoding", "Physical tolerance (%)", "Serialized exponent bytes")
    line(ax, rows, "percent", "scales", names)
    ax.set_xscale("log")
    save(fig, dest, "03_scale_bytes", rows)


if __name__ == "__main__":
    main()
