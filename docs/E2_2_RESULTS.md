# E2.2 · Frozen independent validation

**All six byte thresholds passed.** The compact nonconvex hybrid reduced complete Zstandard streams by 53–55% against archived event-v2 at 1%. At strict tolerances it saved 16–22% against the equally equipped compact scalar hybrid. The strict advantage came mostly from almost-collinear events. At 1% the large scalar hybrid actually used 129 fewer wrapped bytes.

## Confirmatory comparisons

The frozen rule requires at least 10% savings in each row. Savings equal 100 times control minus candidate, divided by control. No pooling or alternative candidate selection enters the decision.

| Corpus | Tolerance | Control | Control bytes | Hybrid bytes | Saved bytes | Saved | Result |
|---|---:|---|---:|---:|---:|---:|---|
| Held-out | 1% | event-v2 | 11,823 | 5,526 | 6,297 | 53.26% | PASS |
| Held-out | 0.01% | scalar hybrid | 9,608 | 7,770 | 1,838 | 19.13% | PASS |
| Held-out | 0.1% | scalar hybrid | 7,710 | 6,499 | 1,211 | 15.71% | PASS |
| Large | 1% | event-v2 | 94,533 | 42,622 | 51,911 | 54.91% | PASS |
| Large | 0.01% | scalar hybrid | 78,503 | 62,202 | 16,301 | 20.76% | PASS |
| Large | 0.1% | scalar hybrid | 66,345 | 51,947 | 14,398 | 21.70% | PASS |

[Endpoint table](../results/e2_2/endpoints.csv) · [Protocol compliance](E2_2_PROTOCOL_COMPLIANCE.md) · [Limitations](E2_2_LIMITATIONS.md) · [Reproduction](E2_2_REPRODUCIBILITY.md)

## Complete streams and runtime

The first four size columns are wrapped bytes. The remaining columns describe the compact nonconvex hybrid. Times are medians in seconds. Encode includes allocated candidate generation, selection, serialization, wrapping and writing. Solver CPU is already included in candidate work. The large benchmark parallelized events. Comparing throughput across corpora would mix two scheduling strategies.

| Corpus | % | event-v2 | Scalar | Hybrid | Convex hybrid | Hybrid bare | Wrapped bits/particle | Generate | Encode | Decode | Verify | Solver CPU |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Held-out | 0.01 | 13171 | 9608 | 7770 | 7770 | 7951 | 70.48 | 35.083 | 35.085 | 0.033 | 0.581 | 4.797 |
| Held-out | 0.1 | 12531 | 7710 | 6499 | 6499 | 6719 | 58.95 | 23.036 | 23.037 | 0.016 | 0.305 | 4.078 |
| Held-out | 0.5 | 12073 | 5842 | 5745 | 5745 | 5958 | 52.11 | 24.092 | 24.093 | 0.024 | 0.516 | 4.250 |
| Held-out | 1 | 11823 | 5598 | 5526 | 5526 | 5731 | 50.12 | 24.276 | 24.277 | 0.024 | 0.584 | 4.328 |
| Held-out | 5 | 11341 | 4940 | 4899 | 4899 | 5098 | 44.44 | 20.703 | 20.705 | 0.026 | 0.537 | 4.281 |
| Large | 0.01 | 106136 | 78503 | 62202 | 62202 | 63460 | 70.52 | 29.111 | 29.115 | 0.126 | 0.628 | 33.984 |
| Large | 0.1 | 101001 | 66345 | 51947 | 51947 | 53352 | 58.90 | 38.611 | 38.617 | 0.249 | 0.971 | 35.203 |
| Large | 0.5 | 97501 | 45827 | 45087 | 45087 | 46383 | 51.12 | 25.640 | 25.642 | 0.117 | 0.624 | 33.125 |
| Large | 1 | 94533 | 42493 | 42622 | 42622 | 44221 | 48.32 | 30.720 | 30.724 | 0.196 | 0.799 | 34.203 |
| Large | 5 | 83620 | 37006 | 36775 | 36775 | 38149 | 41.70 | 21.087 | 21.090 | 0.102 | 0.605 | 32.656 |

The [held-out](../results/e2_2/heldout/summary.csv) and [large](../results/e2_2/large/summary.csv) summaries include every fixed method, hybrid and literal-scale control, complete file sizes, both raw ratios, throughput, metadata, exact fractions, fallback payloads and all repetition digests. See the [figure directory](../results/e2_2/figures/) for ten PNG/SVG pairs and source tables.

![Wrapped savings relative to compact scalar](../results/e2_2/figures/03_scalar.png)

## What the tree contributed

Each pair compares the same event's bare record under the hybrid and scalar hybrid. A win means fewer bytes. The hybrid can always select the scalar winner. Whole-frame Zstandard compression need not preserve this ordering.

| Corpus | % | Wins | Ties | Losses | Median delta | Bare bytes saved | From almost-collinear events |
|---|---:|---:|---:|---:|---:|---:|---:|
| Held-out | 0.01 | 9 | 33 | 0 | 0 | 1820 | 1816 |
| Held-out | 0.1 | 10 | 32 | 0 | 0 | 1215 | 1195 |
| Large | 0.01 | 32 | 136 | 0 | 0 | 15027 | 14368 |
| Large | 0.1 | 39 | 129 | 0 | 0 | 12977 | 12805 |

At 128 particles the hybrid won eight of 28 records and tied the rest at each strict tolerance. Totals fell from 40,392 to 32,600 bytes at 0.01% and from 35,067 to 27,036 at 0.1%. The full-stream gains therefore coexist with a zero median record change. At 1% on large data, 44,651 scalar bytes fell to 44,221 bare hybrid bytes, yet wrapping reversed that ordering.

Every strict large tree selection used uniform coding. Held-out used one greedy record at each strict tolerance. Adding convex candidates produced identical compact hybrid wrapped SHA-256 values in all ten comparisons. At large 1% the convex hybrid took 39.23 s versus 30.72 s for the benchmark hybrid. The measured benefit comes from access to the correlated representation. The results give no byte-based reason to pay for convex search here.

[Held-out paired breakdown](../results/e2_2/heldout/paired.csv) · [Large paired breakdown](../results/e2_2/large/paired.csv) · [Held-out selections](../results/e2_2/heldout/modes.csv) · [Large selections](../results/e2_2/large/modes.csv)

## Engineering result

**PASS.** All 380 configurations reproduced across four passes. Every complete file passed the exact pair, zero-reference and coordinate checks across seven categories. The confirmatory hybrid used zero whole-event fallbacks. At 1%, event-v2 used 18 of 42 and 72 of 168. This helps explain why the primary comparison alone cannot isolate the effect of geometry.

No external codec or real physics sample was evaluated. The next recommended stage is external physics-data evaluation, with particular attention to the prevalence of nearly collinear directions and the cost of encoding. E2.2 stops here.
