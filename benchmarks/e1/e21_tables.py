"""Produce exact development tables and check the published file accounting."""
import argparse
from collections import Counter
from fractions import Fraction
from pathlib import Path

from plots import read

FOCUS = "1/100"
METHODS = ("event-v2", "scalar-hybrid", "hybrid", "hybrid-convex")
SCALAR = ("scalar-global", "scalar-local", "scalar-shared")
TREE = ("tree-uniform", "tree-greedy", "tree-convex")
SECTIONS = ("header", "events", "tree", "shared", "scales", "widths", "packed", "escape", "raw")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results/e2_1"))
    args = parser.parse_args()
    root = args.out
    bench, event = read(root / "summary.csv"), read(root / "events.csv")
    tol = sorted({r["tolerance"] for r in bench}, key=Fraction)
    if len(tol) != 5 or len(bench) != 190 or len(event) != 3990:
        raise ValueError("incomplete full protocol")
    old = {(r["tolerance"], r["method"]): int(r["actual_bytes"])
           for r in read(Path("results/e1a/summary.csv"))}
    for row in bench:
        inner = sum(int(row[k]) for k in SECTIONS)
        if inner != int(row["inner_bytes"]) or inner+int(row["zstd_delta"]) != int(row["actual_bytes"]):
            raise ValueError("inconsistent byte accounting")
        if int(row["pair_violations"]) or int(row["coordinate_violations"]):
            raise ValueError("certificate failure")
        if row["method"] in ("event-v2", "event-v2+zstd"):
            if int(row["actual_bytes"]) != old[row["tolerance"], row["method"]]:
                raise ValueError("E1.0-A event-candidate baseline changed")
    s = {(r["tolerance"], r["method"]): r for r in bench}

    def size(t, m):
        return int(s[t, m]["actual_bytes"])

    def best(t, modes, suffix):
        return min((size(t, m+suffix), m) for m in modes)[0]

    out = ["## Complete-file bytes", ""]
    for suffix, label in (("+zstd", "Zstandard"), ("", "Bare")):
        out += [f"### {label}", "",
                "| Tolerance | E1.0-A event | Best fixed scalar | Scalar hybrid | Best fixed tree | Hybrid | Convex hybrid |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for t in tol:
            values = [size(t, METHODS[0]+suffix), best(t, SCALAR, suffix), size(t, METHODS[1]+suffix),
                      best(t, TREE, suffix), size(t, METHODS[2]+suffix), size(t, METHODS[3]+suffix)]
            out.append(f"| {100*float(Fraction(t)):g}% | " + " | ".join(f"{b:,}" for b in values) + " |")
        out.append("")
    out += ["## Matched compact-scale ablation", "",
            "Positive byte savings favor compact scales. Complete Zstandard files include the frame.", "",
            "| Tolerance | Scalar hybrid scale bytes saved | Scalar hybrid wrapped bytes saved | Hybrid scale bytes saved | Hybrid wrapped bytes saved |",
            "| --- | ---: | ---: | ---: | ---: |"]
    for t in tol:
        result = []
        for m in ("scalar-hybrid", "hybrid"):
            result.extend((int(s[t, m+"-literal"]["scales"])-int(s[t, m]["scales"]),
                           size(t, m+"-literal+zstd")-size(t, m+"+zstd")))
        out.append(f"| {100*float(Fraction(t)):g}% | " + " | ".join(f"{b:,}" for b in result) + " |")

    out += ["", "## Mode counts and paired event outcomes", "",
            "Paired wins, ties and losses compare unwrapped record lengths against the compact scalar-only hybrid.", "",
            "| Tolerance | Policy | Selections | Wins / ties / losses | Inner bytes saved |",
            "| --- | --- | --- | ---: | ---: |"]
    for t in tol:
        for method in METHODS[1:]:
            rows = [r for r in event if r["tolerance"] == t and r["method"] == method]
            counts = Counter(r["mode"] for r in rows)
            diff = [int(r["bytes_vs_scalar_hybrid"]) for r in rows]
            outcomes = f"{sum(d<0 for d in diff)} / {sum(d==0 for d in diff)} / {sum(d>0 for d in diff)}"
            modes = ", ".join(f"{m} {n}" for m, n in sorted(counts.items()))
            out.append(f"| {100*float(Fraction(t)):g}% | {method} | {modes} | {outcomes} | {-sum(diff):,} |")

    out += ["", "## Median times at 1%", "",
            "Seconds per development corpus for the wrapped files.", "",
            "| Method | Encode | Decode | Exact verify | Optimizer |",
            "| --- | ---: | ---: | ---: | ---: |"]
    for method in (*METHODS, *SCALAR, *TREE):
        r = s[FOCUS, method+"+zstd"]
        out.append(f"| {method} | " + " | ".join(f"{float(r[k]):.3f}" for k in
            ("encode_s", "decode_s", "verification_s", "optimizer_s")) + " |")
    (root / "tables.md").write_text("\n".join(out)+"\n", encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
