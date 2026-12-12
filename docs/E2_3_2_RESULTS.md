# E2.3.2 · Measured engineering smoke results

**Engineering checks passed on the development corpus.** At 1% the compact nonconvex scalar/tree hybrid used 2,581 wrapped bytes versus 3,297 for the matched scalar hybrid, saving 716 bytes (21.72%). Both near-collinear records account for the entire 1,052-byte bare reduction. The remaining 12 records tied on size. Those two events contain 160 of 343 particles. This mix makes the aggregate sensitive to a single stress case.

[Summary with exact fractions](../results/e2_3_2/summary.csv) · [Event records](../results/e2_3_2/events.csv) · [Solver logs](../results/e2_3_2/solver.csv) · [Retained-file checks](../results/e2_3_2/manifests/checked.csv) · [Ten figures and source tables](../results/e2_3_2/figures/)

## Descriptive comparison at 1%

All numbers are from complete files. The control containers use four canonical fields. Median times in seconds refer to the wrapped files. The packed encode column charges each policy its candidate passes, assembly, wrapping and file write. It includes repeated fallback checks across fixed searches. Standalone production can share those checks. Read and decode are timed together. Exact final verification is a separate measurement.

| Method | Bare bytes | Zstd bytes | Wrapped bits/particle | Partial fields | Nonempty raw fallbacks | Encode | Decode | Verify |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Raw binary64 | 11052 | 7767 | 181.15 | 0 | 0 | 0.0012 | 0.0025 | 0.8545 |
| Float32 triples + exact μ | 9182 | 6056 | 141.25 | 0 | 5 | 0.8827 | 0.0029 | 0.8596 |
| Scalar global | 5293 | 4284 | 99.92 | 382 | 0 | 8.2220 | 0.0124 | 0.8381 |
| Scalar local | 4238 | 3378 | 78.79 | 42 | 0 | 7.6576 | 0.0153 | 0.8903 |
| Scalar shared | 4201 | 3370 | 78.60 | 42 | 0 | 7.5797 | 0.0151 | 0.9297 |
| Scalar hybrid | 3965 | 3297 | 76.90 | 42 | 0 | 23.6870 | 0.0113 | 0.9233 |
| Tree uniform | 3241 | 2860 | 66.71 | 13 | 0 | 2.3034 | 0.0169 | 0.9450 |
| Tree greedy | 3241 | 2860 | 66.71 | 13 | 0 | 2.4511 | 0.0136 | 0.9241 |
| Tree convex | 3239 | 2856 | 66.61 | 13 | 0 | 3.7416 | 0.0129 | 0.9688 |
| Default hybrid | 2913 | 2581 | 60.20 | 12 | 0 | 28.5522 | 0.0109 | 0.9310 |
| Convex hybrid | 2912 | 2584 | 60.27 | 12 | 0 | 32.2299 | 0.0139 | 0.9119 |

The default wrapped result is 4.28× smaller than raw and the raw Zstandard frame is 3.01 times its size. A standalone CLI compression with 32 steps reproduced SHA-256 `a843b5c0401a5d018fda4275e4cf7965ad44cc2bd3ac9a1ec985cdff589b8df0`. Its single encode call including internal verification took 18.58 s under concurrent load. The [CLI report](../results/e2_3_2/manifests/cli-verify.json) records the separate disk verification.

## Tolerance sweep

| Tolerance | Scalar bare | Hybrid bare | Scalar wrapped | Hybrid wrapped | Saved wrapped | Convex hybrid wrapped | Hybrid max relative error |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0.01% | 6091 | 3751 | 5008 | 3412 | 31.87% | 3412 | 0.0083401% |
| 0.1% | 5848 | 3369 | 4783 | 3041 | 36.42% | 3041 | 0.0848407% |
| 0.5% | 4460 | 3084 | 3764 | 2751 | 26.91% | 2751 | 0.4797037% |
| 1% | 3965 | 2913 | 3297 | 2581 | 21.72% | 2584 | 0.9346624% |
| 5% | 3380 | 2823 | 2765 | 2490 | 9.95% | 2494 | 1.6025910% |

![Wrapped hybrid results](../results/e2_3_2/figures/02_scalar_tree.png)

The historical 10% scientific target remains unchanged. The 5% comparison fell below that reference. These development observations do not evaluate a confirmatory endpoint.

## Verification and accounting

All 110 configurations reproduced identical hashes through one warm-up and three measurements. Every pass re-read each complete file, preserving 14 events, 343 particles and 343 mass words per file. The independent audit checked 11,679 distinct pairs per retained file, or 1,284,690 checks across those files. All physical, zero-reference, coordinate, mass and literal violations were zero. Event and particle losses were zero. Small-event Cartesian subset enumeration passed. At 1% the default hybrid's largest symmetric q factor was 1.002933758. Maximum absolute x and y changes were 0.000976168 and 0.000976452. Full rational maxima appear in the summary.

At 1% the default hybrid selected nine scalar-global, one scalar-local, one scalar-shared and two tree-uniform records plus the mandatory raw empty record. All five mass tags occurred. The 2,913 inner bytes break down as follows.

| Section | Bytes |
|---|---:|
| Header and CRC | 77 |
| Event lengths, geometry headers and flags | 195 |
| Mass class, tag, bitmap, dictionary lengths and indices | 123 |
| Lossless μ words | 336 |
| Tree parents | 132 |
| Direction mapping | 8 |
| Scales | 327 |
| Width metadata | 48 |
| Quantized energy | 545 |
| Quantized slopes | 1026 |
| Partial literal fields | 96 |
| Raw fallback payload, separate identity and alignment | 0 |

The identical mass policy cost 459 bytes in every packed method. Partial bytes include their bit padding. The single outer frame reduced the total by 332 bytes.

## Resources and solver behavior

Five single-BLAS-thread workers ran one tolerance each. Wall time was 249.93 s. The largest reported per-worker median high-water mark was 106,332,160 bytes (101.41 MiB). The 1% default hybrid worker reported 105,537,536 bytes. These measurements include interpreter and library memory.

Median 1% solver work was 0.215 s for greedy and 1.365 s for convex. Across the final repetition at all five tolerances, greedy reached its 32-attempt cap 43 times and completed early seven times. Convex skipped 20 events over its particle budget. Both searches routed 15 cases with fixed or escaped fields to uniform search and handled five empty records. Of 30 SLSQP calls, 14 returned status 0, 13 status 8, two status 9 and one status 4. Five rounded proposals failed the numerical box screen. The others still had to pass the exact output check. The optional convex hybrid tied the default wrapped result at three tolerances and cost 3 and 4 extra bytes at 1% and 5%. The default remains nonconvex.

[Reproduction](E2_3_2_REPRODUCIBILITY.md) · [Limitations](E2_3_2_LIMITATIONS.md) · [Tests](../results/e2_3_2/tests.log)
