# E2.3.3 application performance budget

Ryzen 7 7840HS, Windows x64, CPU only. All numbers below use 1%. Production encode includes candidate checks, assembly, wrapping, decoding and final exact verification. It returns a complete file in memory. Medians of three sequential calls after one warm-up exclude disk I/O.

| Corpus and policy | s/file | Events/s | Particles/s | Files/s | Output B/s | Raw/file ratio | Peak process bytes |
|---|---:|---:|---:|---:|---:|---:|---:|
| A scalar | 94.972 | 1.18 | 42.79 | 0.01053 | 443 | 3.101 | 81850368 |
| A default | 125.373 | 0.89 | 32.42 | 0.00798 | 313 | 3.326 | 108158976 |
| B scalar | 1.336 | 53.90 | 404.26 | 0.74863 | 3391 | 3.883 | 78147584 |
| B default | 2.241 | 32.13 | 240.98 | 0.44626 | 2022 | 3.881 | 78925824 |

The default spent an additional 30.40 s for 2,856 fewer bytes on A and 0.91 s for two extra bytes on B. Standalone process peaks are cumulative within each corpus. Shared workers reached individual peaks of 109,101,056 and 82,685,952 bytes. Summing worker high-water marks bounds their aggregate at 434,728,960 and 329,027,584 bytes. Parent peaks were 87,265,280 and 93,556,736 bytes. Peaks need not coincide.

## Measured components

| Median seconds | A | B |
|---|---:|---:|
| Shared candidate wall, all methods | 28.547 | 2.795 |
| Scalar candidate charge | 75.167 | 1.257 |
| Default candidate charge including scalar | 97.106 | 2.251 |
| Greedy solver | 1.900 | 0.318 |
| Diagnostic convex solver | 5.239 | 8.390 |
| Default assembly | 0.000052 | 0.000033 |
| Default Zstandard | 0.000315 | 0.000067 |
| Default complete wrapped decode | 0.0752 | 0.0150 |
| Default independent exact verification | 9.2385 | 0.1415 |

Charges sum per-event worker seconds with a shared cache. They exclude initial raw checks. Solvers overlap charges. Four workers share the wall interval. Independent verification covers all pairs, coordinates, mass words, escapes and event reporting. The diagnostic optimizer is particularly expensive on B where every multiplicity is eligible.

The frozen supplemental cProfile sample used the first event per multiplicity through 32, five events for A and four for B. These instrumented cumulative seconds are sample totals, with nested calls and profiler overhead. The tree geometry decoder includes reconstruction and parsing. Serialization sums codec_e2.record and v4 framing. Full samples are in [A](../results/e2_3_3/stress/profile.csv) and [B](../results/e2_3_3/generalization/profile.csv).

| Sample | Total | Fraction verify | MST | Geometry decode | Serialization |
|---|---:|---:|---:|---:|---:|
| A scalar hybrid | 0.6023 | 0.4316 | 0 | 0.0136 | 0.1437 |
| A tree greedy | 0.4084 | 0.2700 | 0.0184 | 0.0090 | 0.0618 |
| B scalar hybrid | 0.1618 | 0.0822 | 0 | 0.0057 | 0.0673 |
| B tree greedy | 0.1568 | 0.0745 | 0.0042 | 0.0109 | 0.0341 |

## Estimated capacity and port order

Estimated events per worker-second for the default candidate search divide event count by median summed fixed search seconds. These optimistic estimates omit initial raw checks, final verification, framing the whole stream, I/O and external conversion.

| Multiplicity | 2 | 4 | 8 | 16 | 32 | 64 | 128 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 114.36 | 64.46 | 30.68 | 10.94 | 3.52 | 0.92 | 0.22 |
| B | 131.76 | 73.26 | 35.40 | 13.33 | — | — | — |

Small events incur meaningful serialization cost. Medium events increasingly pay for pair enumeration. At n=128, A spent 72.07 worker seconds searching 16 events. Repeated exact checks dominate the sampled default components.

1. Port the exact cross and coordinate checks to C++20 first. Preserve binary64 semantics, zero handling and an exact fallback. Differentially test against Fraction.
2. Port candidate packing, reconstruction and scalar searches together with byte-for-byte fixtures. Preserve escapes, mass tags and tie order.
3. Profile again before porting MST construction and greedy allocation. Keep convex optimization diagnostic. Wrapping has little leverage here.

No implementation changes or collision-data throughput claims follow from this budget.
