# E1.0 measured results

The provisional 10% target was not reached at any development tolerance. These are synthetic development results. The held-out split was not opened.

The development run used seed 1701, 42 events, and 882 particles. It used 1 warm-up and 3 timed repetitions per method and tolerance, with Python 3.14.10 and one BLAS thread. The reported process peak RSS was 101.8 MiB. All measured files decoded and passed exact verification with zero physical and coordinate violations. File byte counts include fallback and metadata.

## Total on-disk bytes

| Method | 0.01% | 0.1% | 0.5% | 1% | 5% |
| --- | --- | --- | --- | --- | --- |
| raw | 21,361 | 21,361 | 21,361 | 21,361 | 21,361 |
| raw+zstd | 20,492 | 20,492 | 20,492 | 20,492 | 20,492 |
| float32 | 15,407 | 15,407 | 15,407 | 15,407 | 15,407 |
| float32+zstd | 14,638 | 14,638 | 14,638 | 14,638 | 14,638 |
| uniform | 14,651 | 13,519 | 13,139 | 13,139 | 12,575 |
| uniform+zstd | 14,216 | 13,078 | 12,699 | 12,699 | 12,091 |
| axis | 14,467 | 13,519 | 13,519 | 12,827 | 12,383 |
| axis+zstd | 14,030 | 13,079 | 13,079 | 12,363 | 11,899 |
| greedy | 14,571 | 13,940 | 13,507 | 13,327 | 12,962 |
| greedy+zstd | 13,928 | 13,261 | 12,782 | 12,551 | 11,907 |
| phys | 14,656 | 14,011 | 13,560 | 13,376 | 12,996 |
| phys+zstd | 13,966 | 13,404 | 12,961 | 12,709 | 11,982 |
| phys-noscreen | 14,656 | 14,011 | 13,560 | 13,376 | 12,996 |

The following comparison chooses the smaller of the two PhysCompress files and the strongest measured non-PhysCompress baseline at each tolerance. Positive savings favor PhysCompress.

| Tolerance | Strongest baseline | Baseline bytes | Phys bytes | Savings | Phys+Zstd ratio | Phys+Zstd bits/particle |
| --- | --- | --- | --- | --- | --- | --- |
| 0.01% | greedy+zstd | 13,928 | 13,966 | -0.27% | 1.530 | 126.68 |
| 0.1% | uniform+zstd | 13,078 | 13,404 | -2.49% | 1.594 | 121.58 |
| 0.5% | uniform+zstd | 12,699 | 12,961 | -2.06% | 1.648 | 117.56 |
| 1% | axis+zstd | 12,363 | 12,709 | -2.80% | 1.681 | 115.27 |
| 5% | axis+zstd | 11,899 | 11,982 | -0.70% | 1.783 | 108.68 |

## PhysCompress byte accounting

| Tolerance | Header | Events | Width metadata | Packed payload | Lossless payload | Inner total | Zstd net delta | Final wrapped |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.01% | 74 | 210 | 1,134 | 4,118 | 9,120 | 14,656 | -690 | 13,966 |
| 0.1% | 74 | 210 | 1,139 | 3,516 | 9,072 | 14,011 | -607 | 13,404 |
| 0.5% | 74 | 210 | 1,139 | 3,065 | 9,072 | 13,560 | -599 | 12,961 |
| 1% | 74 | 210 | 1,139 | 2,881 | 9,072 | 13,376 | -667 | 12,709 |
| 5% | 74 | 210 | 1,139 | 2,501 | 9,072 | 12,996 | -1,014 | 11,982 |

Inner sections sum exactly to the inner file size. The Zstandard net delta reconciles the full wrapped frame to actual on-disk bytes. The outer wrapper has no independent section attribution.

## Optimization, screening, and verification

| Tolerance | Screened / considered | Optimizer screened (s) | Optimizer unscreened (s) | Screened bytes | Unscreened bytes | Screened fallbacks |
| --- | --- | --- | --- | --- | --- | --- |
| 0.01% | 0/13335 | 2.766 | 2.448 | 14656 | 14656 | 19 |
| 0.1% | 0/13335 | 3.121 | 2.584 | 14011 | 14011 | 18 |
| 0.5% | 0/13335 | 3.953 | 3.688 | 13560 | 13560 | 18 |
| 1% | 0/13335 | 4.493 | 4.151 | 13376 | 13376 | 18 |
| 5% | 10385/13335 | 1.972 | 4.629 | 12996 | 12996 | 18 |

| Tolerance | Phys+Zstd encode (s) | Decode (s) | Verify (s) | Optimizer (s) | Largest exact relative error |
| --- | --- | --- | --- | --- | --- |
| 0.01% | 3.390 | 0.014 | 0.546 | 2.766 | 0.005592% |
| 0.1% | 3.719 | 0.014 | 0.593 | 3.121 | 0.049423% |
| 0.5% | 4.542 | 0.016 | 0.528 | 3.953 | 0.299151% |
| 1% | 5.068 | 0.015 | 0.520 | 4.493 | 0.529151% |
| 5% | 2.565 | 0.017 | 0.529 | 1.972 | 2.989379% |

Errors in the table are rounded for display. The full exact rational maximum is in the CSV. Solver failures, out-of-domain records, duplicate directions and other fallback reasons are recorded per event. Timings include those events.

| PhysCompress fallback reason | Event/tolerance cases |
| --- | --- |
| no robust box at the width limit | 30 |
| duplicate direction | 30 |
| out of domain | 30 |
| SLSQP 0: Optimization terminated successfully; full residual rejected | 1 |

## Model bits versus packed records

On the common subset that both greedy and PhysCompress packed successfully, the continuous model, requested widths, and actual local records have the following costs. Record bytes include width metadata, event headers and padding, and exclude only shared file framing and Zstandard.

| Tolerance | Common events | Convex continuous bits | Convex rounded bits | Greedy bits | Convex record bytes | Greedy record bytes |
| --- | --- | --- | --- | --- | --- | --- |
| 0.01% | 23 | 32104.51 | 32861 | 32385 | 5364 | 5307 |
| 0.1% | 24 | 27231.42 | 28051 | 27471 | 4772 | 4701 |
| 0.5% | 24 | 23769.79 | 24451 | 24020 | 4321 | 4268 |
| 1% | 24 | 22308.48 | 22969 | 22553 | 4137 | 4088 |
| 5% | 24 | 19341.75 | 19953 | 19672 | 3757 | 3723 |

On this common subset, the convex continuous objective costs fewer model bits than greedy at every tolerance. Independent upward rounding reverses that ordering before container overhead. The three per-particle six-bit width fields further raise the adaptive format costs relative to a shared fixed-width profile. At 5% tolerance the 9,072 bytes of lossless payload are the largest section of the 12,996-byte inner stream.

| Tolerance | Reported numerical gaps | Median model bits | Maximum model bits |
| --- | --- | --- | --- |
| 0.01% | 23 | 0.00108 | 0.0376 |
| 0.1% | 24 | 0.000177 | 0.0381 |
| 0.5% | 24 | 1.66e-05 | 0.00509 |
| 1% | 24 | 3.12e-06 | 0.00259 |
| 5% | 24 | 3.04e-07 | 0.000364 |

These gap estimates use available nonnegative numerical multipliers and are not used for physical acceptance. The model costs and the complete serialized files are separate measurements.

## Independent validation smoke

Seed 2701 supplied 14 events and 42 particles at 1% tolerance. One validation smoke pass used the frozen development profiles. All streams passed exact verification.

| Method | Final bytes | Fallback events |
| --- | --- | --- |
| raw | 1089 | 0 |
| uniform+zstd | 664 | 6 |
| axis+zstd | 648 | 6 |
| greedy+zstd | 653 | 6 |
| phys | 764 | 6 |
| phys+zstd | 657 | 6 |

## Data and figures

[Development aggregate CSV](../results/e1/summary.csv) · [Per-event CSV](../results/e1/events.csv) · [Development profiles](../results/e1/profiles.json) · [Validation aggregate CSV](../results/e1/validation/summary.csv)

- Compression ratio vs tolerance [PNG](../results/e1/figures/01_compression_ratio.png) · [SVG](../results/e1/figures/01_compression_ratio.svg) · [CSV](../results/e1/figures/01_compression_ratio.csv)
- Bits per particle vs multiplicity [PNG](../results/e1/figures/02_bits_by_multiplicity.png) · [SVG](../results/e1/figures/02_bits_by_multiplicity.svg) · [CSV](../results/e1/figures/02_bits_by_multiplicity.csv)
- Convex vs greedy and uniform allocation [PNG](../results/e1/figures/03_allocation_comparison.png) · [SVG](../results/e1/figures/03_allocation_comparison.svg) · [CSV](../results/e1/figures/03_allocation_comparison.csv)
- Payload and metadata breakdown [PNG](../results/e1/figures/04_file_breakdown.png) · [SVG](../results/e1/figures/04_file_breakdown.svg) · [CSV](../results/e1/figures/04_file_breakdown.csv)
- Optimization and encoding runtime [PNG](../results/e1/figures/05_runtime.png) · [SVG](../results/e1/figures/05_runtime.svg) · [CSV](../results/e1/figures/05_runtime.csv)
- Maximum physical-error distribution [PNG](../results/e1/figures/06_physical_error.png) · [SVG](../results/e1/figures/06_physical_error.svg) · [CSV](../results/e1/figures/06_physical_error.csv)
- Lossless fallback frequency [PNG](../results/e1/figures/07_fallbacks.png) · [SVG](../results/e1/figures/07_fallbacks.svg) · [CSV](../results/e1/figures/07_fallbacks.csv)
- Theoretical vs realized bit savings [PNG](../results/e1/figures/08_model_vs_realized.png) · [SVG](../results/e1/figures/08_model_vs_realized.svg) · [CSV](../results/e1/figures/08_model_vs_realized.csv)
- Screening effectiveness [PNG](../results/e1/figures/09_screening.png) · [SVG](../results/e1/figures/09_screening.svg) · [CSV](../results/e1/figures/09_screening.csv)
- Numerical gap distribution [PNG](../results/e1/figures/10_numerical_gaps.png) · [SVG](../results/e1/figures/10_numerical_gaps.svg) · [CSV](../results/e1/figures/10_numerical_gaps.csv)
