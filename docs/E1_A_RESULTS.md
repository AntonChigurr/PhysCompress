# E1.0-A measured results

The complete development comparison uses seed 1701, 42 events and 882 particles. One warm-up preceded 3 timed repetitions. Process peak RSS was 114.7 MiB. Every measured full and common-subset file passed independent exact verification and byte accounting. The held-out split remained unopened.

The pinned E1.0 reproduction compared 15 byte, count, error and verification fields across 65 files. It found **0 discrepancies**. Timing variation is excluded from this deterministic comparison.

## Complete corpus, actual stored bytes

| Method | 1/10000 | 1/1000 | 1/200 | 1/100 | 1/20 |
| --- | --- | --- | --- | --- | --- |
| greedy | 14571 | 13940 | 13507 | 13327 | 12962 |
| greedy+zstd | 13928 | 13261 | 12782 | 12551 | 11907 |
| phys | 14656 | 14011 | 13560 | 13376 | 12996 |
| phys+zstd | 13966 | 13404 | 12961 | 12709 | 11982 |
| independent-v1 | 14628 | 14011 | 13560 | 13376 | 12996 |
| independent-v1+zstd | 13940 | 13404 | 12961 | 12709 | 11982 |
| joint-v1 | 14558 | 13934 | 13499 | 13317 | 12958 |
| joint-v1+zstd | 13980 | 13334 | 12871 | 12644 | 11908 |
| greedy-v2 | 13630 | 12967 | 12534 | 12255 | 10505 |
| greedy-v2+zstd | 13149 | 12502 | 12041 | 11740 | 10102 |
| independent-v2 | 13657 | 12969 | 12552 | 12256 | 10505 |
| independent-v2+zstd | 13202 | 12503 | 12055 | 11739 | 10102 |
| joint-v2 | 13641 | 12969 | 12551 | 12255 | 10505 |
| joint-v2+zstd | 13170 | 12503 | 12053 | 11740 | 10102 |
| event-v2 | 13665 | 12971 | 12554 | 12256 | 10505 |
| event-v2+zstd | 13220 | 12506 | 12059 | 11739 | 10102 |

Legacy `phys` and `greedy` use the original allocator and format. The additional `independent-v1` control uses the bounded relaxation but retains the original format. This separates the width bound from MILP rounding.

| Tolerance | Best PhysCompress | Bytes | Strongest baseline | Bytes | PhysCompress savings |
| --- | --- | --- | --- | --- | --- |
| 1/10000 | joint-v2+zstd | 13170 | greedy-v2+zstd | 13149 | -0.16% |
| 1/1000 | independent-v2+zstd | 12503 | greedy-v2+zstd | 12502 | -0.01% |
| 1/200 | joint-v2+zstd | 12053 | greedy-v2+zstd | 12041 | -0.10% |
| 1/100 | independent-v2+zstd | 11739 | event-v2+zstd | 11739 | +0.00% |
| 1/20 | independent-v2+zstd | 10102 | greedy-v2+zstd | 10102 | +0.00% |

## Common successfully packed events, actual stored bytes

| Method | 1/10000 (23 events) | 1/1000 (24 events) | 1/200 (24 events) | 1/100 (24 events) | 1/20 (24 events) |
| --- | --- | --- | --- | --- | --- |
| greedy | 5384 | 4778 | 4345 | 4165 | 3800 |
| greedy+zstd | 5137 | 4461 | 3993 | 3804 | 3151 |
| phys | 5441 | 4849 | 4398 | 4214 | 3834 |
| phys+zstd | 5124 | 4613 | 4160 | 3942 | 3217 |
| independent-v1 | 5441 | 4849 | 4398 | 4214 | 3834 |
| independent-v1+zstd | 5124 | 4613 | 4160 | 3942 | 3217 |
| joint-v1 | 5371 | 4772 | 4337 | 4155 | 3796 |
| joint-v1+zstd | 5170 | 4553 | 4105 | 3867 | 3150 |
| greedy-v2 | 4445 | 3805 | 3372 | 3093 | 2744 |
| greedy-v2+zstd | 4370 | 3722 | 3286 | 3000 | 2636 |
| independent-v2 | 4472 | 3807 | 3390 | 3094 | 2744 |
| independent-v2+zstd | 4398 | 3721 | 3302 | 3001 | 2636 |
| joint-v2 | 4456 | 3807 | 3389 | 3093 | 2744 |
| joint-v2+zstd | 4383 | 3721 | 3301 | 3000 | 2636 |
| event-v2 | 4480 | 3809 | 3392 | 3094 | 2744 |
| event-v2+zstd | 4407 | 3723 | 3304 | 3001 | 2636 |

Each column uses identical event indices across all rows and measures a newly serialized file with its own whole-file framing. The complete corpus above is the primary result.

## Discrete allocation

| Tolerance | Incumbents | Bounded continuous bits | Independent ceiling bits | MILP bits | Bits reclaimed |
| --- | --- | --- | --- | --- | --- |
| 1/10000 | 24 | 32220.00 | 32981 | 32418 | 563 |
| 1/1000 | 24 | 27231.42 | 28051 | 27416 | 635 |
| 1/200 | 24 | 23769.79 | 24451 | 23953 | 498 |
| 1/100 | 24 | 22308.48 | 22969 | 22490 | 479 |
| 1/20 | 24 | 19341.75 | 19953 | 19655 | 298 |

Only events with a local incumbent appear here. Bits represent the radius-box allocation, before selection among physical file candidates. A zero HiGHS gap pertains to the supplied finite compatibility model.

Three independently enumerated two-particle references use widths **12–16** on each of six coordinates, for 15,625 allocations per fixture. The continuous lower estimates in this table are numerical. The integer reference values use rational enclosures.

| Fixture | Numerical lower estimate | Ceiling | Greedy | Joint | Exact bounded reference |
| --- | --- | --- | --- | --- | --- |
| axis | 73.81869 | 74 | 74 | 74 | 74 |
| diagonal | 75.10842 | 76 | 76 | 76 | 76 |
| closer | 80.03431 | 82 | 81 | 81 | 81 |

| Tolerance | Incumbents | States total | Conflict rows total | Median MILP seconds/event | Max MILP seconds/event | Max reported gap |
| --- | --- | --- | --- | --- | --- | --- |
| 1/10000 | 24 | 4004 | 25042 | 0.0228 | 0.1386 | 0 |
| 1/1000 | 24 | 3984 | 24410 | 0.0222 | 0.1246 | 0 |
| 1/200 | 24 | 3858 | 28218 | 0.0203 | 0.1276 | 0 |
| 1/100 | 24 | 3681 | 26358 | 0.0187 | 0.1184 | 0 |
| 1/20 | 24 | 1284 | 1325 | 0.0107 | 0.0663 | 0 |

| MILP termination | Count |
| --- | --- |
| HiGHS 0: Optimization terminated successfully. (HiGHS Status 7: Optimal) | 120 |

Incumbent costs, lower bounds, individual gaps, solver times, state counts and conflicts are available per event. MILP seconds include state construction. HiGHS receives a five-second time limit per event.

## Serialization and fallback

| Method at 1% | Header | Events | Widths | Packed payload | Lossless | Inner | Zstd delta | Final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| greedy | 74 | 210 | 1139 | 2832 | 9072 | 13327 | -776 | 12551 |
| phys | 74 | 210 | 1139 | 2881 | 9072 | 13376 | -667 | 12709 |
| independent-v1 | 74 | 210 | 1139 | 2881 | 9072 | 13376 | -667 | 12709 |
| joint-v1 | 74 | 210 | 1139 | 2822 | 9072 | 13317 | -673 | 12644 |
| greedy-v2 | 74 | 210 | 66 | 2833 | 9072 | 12255 | -515 | 11740 |
| independent-v2 | 74 | 210 | 66 | 2834 | 9072 | 12256 | -517 | 11739 |
| joint-v2 | 74 | 210 | 66 | 2833 | 9072 | 12255 | -515 | 11740 |
| event-v2 | 74 | 210 | 66 | 2834 | 9072 | 12256 | -517 | 11739 |

| Tolerance | Original width-limit fallbacks | Bounded allocator recovered | Other legacy fallbacks recovered by bounded v1 |
| --- | --- | --- | --- |
| 1/10000 | 6 | 0 | 1 |
| 1/1000 | 6 | 0 | 0 |
| 1/200 | 6 | 0 | 0 |
| 1/100 | 6 | 0 | 0 |
| 1/20 | 6 | 0 | 0 |

A recovered width-limit event requires a bounded ceiling, independent of any shared-profile success. Independent rational enclosures identify a violating pair at all-32 widths for each of the 30 original width-limit fallbacks. Monotonicity rules out every supported robust box for those cases. Format-level recovery can still occur when a particular shared-profile reconstruction verifies. [Exact width-limit witnesses](../results/e1a/width_limit_certificates.csv)

| Method | Detected lossless fallback reason | Event/tolerance cases |
| --- | --- | --- |
| event-v2 | actual decoded reconstruction rejected | 25 |
| event-v2 | duplicate directions | 30 |
| event-v2 | out-of-domain coordinates | 30 |
| greedy-v2 | duplicate directions | 30 |
| greedy-v2 | out-of-domain coordinates | 30 |
| greedy-v2 | width-limit infeasibility | 25 |
| independent-v1 | duplicate directions | 30 |
| independent-v1 | out-of-domain coordinates | 30 |
| independent-v1 | width-limit infeasibility | 30 |
| independent-v2 | duplicate directions | 30 |
| independent-v2 | out-of-domain coordinates | 30 |
| independent-v2 | width-limit infeasibility | 25 |
| joint-v1 | duplicate directions | 30 |
| joint-v1 | out-of-domain coordinates | 30 |
| joint-v1 | width-limit infeasibility | 30 |
| joint-v2 | duplicate directions | 30 |
| joint-v2 | out-of-domain coordinates | 30 |
| joint-v2 | width-limit infeasibility | 25 |

## Runtime and scientific conclusions

| Method at 1% | Encode s | Optimizer incl. MILP s | MILP s | Decode s | Verify s |
| --- | --- | --- | --- | --- | --- |
| greedy+zstd | 1.007 | 0.660 | 0.000 | 0.012 | 0.372 |
| phys+zstd | 2.979 | 2.623 | 0.000 | 0.013 | 0.339 |
| independent-v1+zstd | 2.862 | 2.490 | 0.000 | 0.010 | 0.337 |
| joint-v1+zstd | 3.975 | 3.297 | 0.844 | 0.014 | 0.355 |
| greedy-v2+zstd | 1.453 | 0.678 | 0.000 | 0.016 | 0.356 |
| independent-v2+zstd | 3.237 | 2.490 | 0.000 | 0.012 | 0.339 |
| joint-v2+zstd | 4.142 | 3.297 | 0.844 | 0.011 | 0.353 |
| event-v2+zstd | 0.679 | 0.000 | 0.000 | 0.013 | 0.392 |

- **A. Discrete recovery.** Joint rounding reclaimed 479 payload bits from independent ceiling at 1% across 24 incumbents. On the 24 matched greedy events, the joint allocation requested 22,490 bits versus 22,553 packed greedy width bits. The independent references show when joint selection repairs independent ceiling.
- **B. Serialization.** At 1%, joint rounding changes the original-format inner file from 13,376 B to 13,317 B. After v2 representation selection and Zstandard, the comparison is 11,739 B versus 11,740 B.
- **C. Greedy under the same format.** At 1%, joint v2 plus Zstandard uses 11,740 B and greedy v2 plus Zstandard uses 11,740 B. The signed savings for all tolerances are in figure 05.
- **D. Event-level fixed profiles.** At 1%, event-only v2 plus Zstandard uses 11,739 B. It has the same shared profile search and adds no allocation solver.
- **E. Cost.** At 1%, joint v2 plus Zstandard takes 4.142 s to encode, including 0.844 s for joint optimization. The corresponding event-only and greedy timings are above.
- **F. Provisional target.** The best complete-corpus savings over the strongest matched baseline were +0.00%. The 10% threshold was not reached. These are synthetic development measurements.

## Sources and figures

[Aggregate CSV](../results/e1a/summary.csv) · [Per-event CSV](../results/e1a/events.csv) · [Paired deltas](../results/e1a/paired.csv) · [Exhaustive reference CSV](../results/e1a/reference.csv) · [Reproduction comparison](../results/e1a/reproduction.json)

- 01 continuous discrete bits [PNG](../results/e1a/figures/01_continuous_discrete_bits.png) · [SVG](../results/e1a/figures/01_continuous_discrete_bits.svg) · [CSV](../results/e1a/figures/01_continuous_discrete_bits.csv)
- 02 metadata [PNG](../results/e1a/figures/02_metadata.png) · [SVG](../results/e1a/figures/02_metadata.svg) · [CSV](../results/e1a/figures/02_metadata.csv)
- 03 actual bytes [PNG](../results/e1a/figures/03_actual_bytes.png) · [SVG](../results/e1a/figures/03_actual_bytes.svg) · [CSV](../results/e1a/figures/03_actual_bytes.csv)
- 04 compression ratio [PNG](../results/e1a/figures/04_compression_ratio.png) · [SVG](../results/e1a/figures/04_compression_ratio.svg) · [CSV](../results/e1a/figures/04_compression_ratio.csv)
- 05 same format increment [PNG](../results/e1a/figures/05_same_format_increment.png) · [SVG](../results/e1a/figures/05_same_format_increment.svg) · [CSV](../results/e1a/figures/05_same_format_increment.csv)
- 06 runtime vs savings [PNG](../results/e1a/figures/06_runtime_vs_savings.png) · [SVG](../results/e1a/figures/06_runtime_vs_savings.svg) · [CSV](../results/e1a/figures/06_runtime_vs_savings.csv)
- 07 fallback reasons [PNG](../results/e1a/figures/07_fallback_reasons.png) · [SVG](../results/e1a/figures/07_fallback_reasons.svg) · [CSV](../results/e1a/figures/07_fallback_reasons.csv)
