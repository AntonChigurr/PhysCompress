"""Generate measured conclusions and paired event deltas from E1.0-A records."""
import csv
from collections import Counter
import json
from pathlib import Path
from statistics import median

from run import csv_write

ROOT = Path("results/e1a")
METHODS = ("greedy", "phys", "independent-v1", "joint-v1", "greedy-v2",
           "independent-v2", "joint-v2", "event-v2")


def read(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def table(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |",
                      "| " + " | ".join("---" for _ in header) + " |"] +
                     ["| " + " | ".join(map(str, row)) + " |" for row in rows])


def main():
    summaries, events, refs = read("summary.csv"), read("events.csv"), read("reference.csv")
    meta = json.loads((ROOT/"run.json").read_text())
    reproduction = json.loads((ROOT/"reproduction.json").read_text())
    idx = {(r["tolerance"], r["method"]): r for r in summaries}
    tols = list(dict.fromkeys(r["tolerance"] for r in summaries))
    if len(tols) != 5 or meta["events"] != 42 or meta["particles"] != 882:
        raise ValueError("incomplete full-corpus run")
    for r in summaries:
        s = sum(int(r[k]) for k in ("header", "event_metadata", "bit_width_metadata", "payload",
                                   "raw_payload", "lossless_fallback"))
        if s != int(r["inner_bytes"]) or s + int(r["zstd_delta_bytes"]) != int(r["actual_bytes"]):
            raise ValueError("byte accounting failed")
        if int(r["physical_violations"]) or int(r["coordinate_violations"]):
            raise ValueError("nonzero final violations")

    def size(t, m):
        return int(idx[t,m]["actual_bytes"])

    pairs, gains, bits, solvers, recoveries = [], [], [], [], []
    data = {(r["tolerance"], int(r["event"]), r["method"]): r for r in events}
    for t in tols:
        for i in range(meta["events"]):
            paired = {"tolerance": t, "event": i, "kind": data[t,i,"phys"]["kind"],
                      "common": data[t,i,"phys"]["common"]}
            for m in METHODS:
                r = data[t,i,m]
                paired[m+"_bytes"] = r["event_bytes_inner"]
                paired[m+"_fallback"] = r["fallback"]
            for a, b in (("joint-v1","independent-v1"), ("joint-v2","greedy-v2"), ("joint-v2","event-v2")):
                paired[a+"_minus_"+b] = int(paired[a+"_bytes"]) - int(paired[b+"_bytes"])
            pairs.append(paired)
        candidates = [m+s for m in ("phys","independent-v1","joint-v1","independent-v2","joint-v2")
                      for s in ("","+zstd")]
        controls = [r["method"] for r in summaries if r["tolerance"] == t and r["method"] not in candidates
                    and r["method"] != "phys-noscreen"]
        best = min(candidates, key=lambda m: size(t,m))
        benchmark = min(controls, key=lambda m: size(t,m))
        gains.append([t,best,size(t,best),benchmark,size(t,benchmark),
                      100*(1-size(t,best)/size(t,benchmark))])
        joint = [data[t,i,"joint-v1"] for i in range(meta["events"])]
        solved = [r for r in joint if r.get("milp_incumbent")]
        diff = sum(int(r["ceiling_bits"])-float(r["milp_incumbent"]) for r in solved)
        bits.append([t,len(solved),f"{sum(float(r['bounded_model_bits']) for r in solved):.2f}",
                      sum(int(r["ceiling_bits"]) for r in solved),
                      int(sum(float(r["milp_incumbent"]) for r in solved)),int(diff)])
        solvers.append([t,len(solved),sum(int(r["milp_states"]) for r in solved),
                        sum(int(r["milp_conflicts"]) for r in solved),
                        f"{median(float(r['milp_seconds']) for r in solved):.4f}" if solved else "—",
                        f"{max(float(r['milp_seconds']) for r in solved):.4f}" if solved else "—",
                        f"{max(float(r['milp_gap']) for r in solved if r['milp_gap']):.3g}" if solved else "—"])
        original_width = [i for i in range(meta["events"]) if data[t,i,"phys"]["fallback"] == "True"
                          and "width limit" in data[t,i,"phys"].get("reason","")]
        recovered = sum(bool(data[t,i,"independent-v1"].get("ceiling_bits")) for i in original_width)
        residual = sum(data[t,i,"phys"]["fallback"] == "True" and not data[t,i,"independent-v1"]["fallback"] == "True"
                       and i not in original_width for i in range(meta["events"]))
        recoveries.append([t,len(original_width),recovered,residual])
    csv_write(ROOT/"paired.csv", pairs)
    matrix = [[m+s, *(size(t,m+s) for t in tols)] for m in METHODS for s in ("","+zstd")]
    common = [[m+s, *(idx[t,m+s]["common_bytes"] for t in tols)] for m in METHODS for s in ("","+zstd")]
    counts = [idx[t,"joint-v2"]["common_events"] for t in tols]
    focus = "1/100"
    primary = [g for g in gains if g[0] == focus][0]
    times = [[m,*(f"{float(idx[focus,m][k] or 0):.3f}" for k in
               ("encode_s","optimizer_s","milp_s","decode_s","verify_s"))]
             for m in (x+"+zstd" for x in METHODS)]
    accounting = [[m,*(idx[focus,m][k] for k in ("header","event_metadata","bit_width_metadata",
                    "payload","lossless_fallback","inner_bytes")),idx[focus,m+"+zstd"]["zstd_delta_bytes"],
                    size(focus,m+"+zstd")] for m in METHODS]
    failures = Counter((r["method"], r["fallback_reason"]) for r in events
                       if r["method"] not in ("greedy","phys") and r["fallback"] == "True")
    stop = Counter(r["milp_status"] for r in events if r["method"] == "joint-v1"
                   and r.get("milp_status") and r["milp_status"] != "not run")
    cbytes = size(focus,"joint-v2+zstd")
    greedy = size(focus,"greedy-v2+zstd")
    event = size(focus,"event-v2+zstd")
    matched = [(data[focus,i,"joint-v1"], data[focus,i,"greedy"]) for i in range(meta["events"])
               if data[focus,i,"joint-v1"].get("milp_incumbent") and data[focus,i,"greedy"]["fallback"] == "False"]
    matched_joint = int(sum(float(r["milp_incumbent"]) for r, _ in matched))
    matched_greedy = sum(int(r["width_bits"]) for _, r in matched)
    reference = [[r["case"], f"{float(r['numerical_relaxation_lower_bound']):.5f}",
                  r["ceiling_bits"],r["greedy_bits"],int(float(r["joint_bits"])),r["exact_reference_bits"]]
                 for r in refs]
    figure_names = ("01_continuous_discrete_bits", "02_metadata", "03_actual_bytes", "04_compression_ratio",
                    "05_same_format_increment", "06_runtime_vs_savings", "07_fallback_reasons")
    figures = "\n".join(f"- {name.replace('_',' ')} [PNG](../results/e1a/figures/{name}.png) · "
        f"[SVG](../results/e1a/figures/{name}.svg) · [CSV](../results/e1a/figures/{name}.csv)" for name in figure_names)
    print(f"Primary {primary}; files {len(summaries)}; paired rows {len(pairs)}")
    text = f"""# E1.0-A measured results

The complete development comparison uses seed {meta['seed']}, {meta['events']} events and {meta['particles']} particles. One warm-up preceded {meta['repeats']} timed repetitions. Process peak RSS was {meta['peak_rss_bytes']/2**20:.1f} MiB. Every measured full and common-subset file passed independent exact verification and byte accounting. The held-out split remained unopened.

The pinned E1.0 reproduction compared {reproduction['fields_compared_per_file']} byte, count, error and verification fields across {reproduction['files']} files. It found **{len(reproduction['differences'])} discrepancies**. Timing variation is excluded from this deterministic comparison.

## Complete corpus, actual stored bytes

{table(["Method", *tols], matrix)}

Legacy `phys` and `greedy` use the original allocator and format. The additional `independent-v1` control uses the bounded relaxation but retains the original format. This separates the width bound from MILP rounding.

{table(["Tolerance", "Best PhysCompress", "Bytes", "Strongest baseline", "Bytes", "PhysCompress savings"],
        [[*g[:-1],f"{g[-1]:+.2f}%"] for g in gains])}

## Common successfully packed events, actual stored bytes

{table(["Method", *(f"{t} ({n} events)" for t,n in zip(tols,counts,strict=True))], common)}

Each column uses identical event indices across all rows and measures a newly serialized file with its own whole-file framing. The complete corpus above is the primary result.

## Discrete allocation

{table(["Tolerance", "Incumbents", "Bounded continuous bits", "Independent ceiling bits", "MILP bits", "Bits reclaimed"], bits)}

Only events with a local incumbent appear here. Bits represent the radius-box allocation, before selection among physical file candidates. A zero HiGHS gap pertains to the supplied finite compatibility model.

Three independently enumerated two-particle references use widths **12–16** on each of six coordinates, for 15,625 allocations per fixture. The continuous lower estimates in this table are numerical. The integer reference values use rational enclosures.

{table(["Fixture", "Numerical lower estimate", "Ceiling", "Greedy", "Joint", "Exact bounded reference"], reference)}

{table(["Tolerance","Incumbents","States total","Conflict rows total","Median MILP seconds/event","Max MILP seconds/event","Max reported gap"], solvers)}

{table(["MILP termination","Count"], stop.most_common())}

Incumbent costs, lower bounds, individual gaps, solver times, state counts and conflicts are available per event. MILP seconds include state construction. HiGHS receives a five-second time limit per event.

## Serialization and fallback

{table(["Method at 1%", "Header", "Events", "Widths", "Packed payload", "Lossless", "Inner", "Zstd delta", "Final"], accounting)}

{table(["Tolerance","Original width-limit fallbacks","Bounded allocator recovered","Other legacy fallbacks recovered by bounded v1"], recoveries)}

A recovered width-limit event requires a bounded ceiling, independent of any shared-profile success. Independent rational enclosures identify a violating pair at all-32 widths for each of the 30 original width-limit fallbacks. Monotonicity rules out every supported robust box for those cases. Format-level recovery can still occur when a particular shared-profile reconstruction verifies. [Exact width-limit witnesses](../results/e1a/width_limit_certificates.csv)

{table(["Method", "Detected lossless fallback reason", "Event/tolerance cases"],
        [[m,c,n] for (m,c),n in sorted(failures.items())])}

## Runtime and scientific conclusions

{table(["Method at 1%", "Encode s", "Optimizer incl. MILP s", "MILP s", "Decode s", "Verify s"], times)}

- **A. Discrete recovery.** Joint rounding reclaimed {bits[3][-1]} payload bits from independent ceiling at 1% across {bits[3][1]} incumbents. On the {len(matched)} matched greedy events, the joint allocation requested {matched_joint:,} bits versus {matched_greedy:,} packed greedy width bits. The independent references show when joint selection repairs independent ceiling.
- **B. Serialization.** At 1%, joint rounding changes the original-format inner file from {size(focus,'independent-v1'):,} B to {size(focus,'joint-v1'):,} B. After v2 representation selection and Zstandard, the comparison is {size(focus,'independent-v2+zstd'):,} B versus {cbytes:,} B.
- **C. Greedy under the same format.** At 1%, joint v2 plus Zstandard uses {cbytes:,} B and greedy v2 plus Zstandard uses {greedy:,} B. The signed savings for all tolerances are in figure 05.
- **D. Event-level fixed profiles.** At 1%, event-only v2 plus Zstandard uses {event:,} B. It has the same shared profile search and adds no allocation solver.
- **E. Cost.** At 1%, joint v2 plus Zstandard takes {float(idx[focus,'joint-v2+zstd']['encode_s']):.3f} s to encode, including {float(idx[focus,'joint-v2+zstd']['milp_s']):.3f} s for joint optimization. The corresponding event-only and greedy timings are above.
- **F. Provisional target.** The best complete-corpus savings over the strongest matched baseline were {max(g[-1] for g in gains):+.2f}%. The 10% threshold {'was reached' if max(g[-1] for g in gains) >=10 else 'was not reached'}. These are synthetic development measurements.

## Sources and figures

[Aggregate CSV](../results/e1a/summary.csv) · [Per-event CSV](../results/e1a/events.csv) · [Paired deltas](../results/e1a/paired.csv) · [Exhaustive reference CSV](../results/e1a/reference.csv) · [Reproduction comparison](../results/e1a/reproduction.json)

{figures}
"""
    Path("docs/E1_A_RESULTS.md").write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
