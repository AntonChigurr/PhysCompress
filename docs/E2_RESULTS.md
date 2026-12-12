# E2.0 development results

The smallest 1% development file was **5,722 bytes** (51.90 bits per particle) with global scalar scales and partial escapes. It is **51.26% smaller** than the 11,739-byte E1.0-A control, clearing the provisional 10% target of at most 10,565 bytes. The smallest tree file was **6,136 bytes**, 47.73% smaller than E1.0-A and 414 bytes larger than the strongest scalar. Tree coding recovered all original whole-event fallbacks at every tolerance and led the complete-file comparison at 0.01% and 0.1%. Convex allocation tied tree-greedy at those tolerances and at 1%, and cost one additional byte at 0.5% and 5%.

Every file was read from disk and decoded without the input event or selected widths. Independent Fraction verification found zero pair and coordinate violations across 90 files, 3,780 decoded event cases and 79,380 particle instances. Pair counts and coordinate rules use the unchanged E1 verifier. Exactly zero original pair masses require exactly zero reconstructed pair masses. The established massless subset equivalence supplies the guarantee for all finite subsets.

## Complete wrapped file sizes

All wrapped streams use the same Zstandard settings. Both control sizes reproduce their archived E1.0-A values. Unwrapped sizes and timings are in [summary.csv](../results/e2/summary.csv).

| Tolerance | Greedy v2 | Event v2 | Scalar no escape | Scalar global | Scalar local | Scalar shared | Tree uniform | Tree greedy | Tree convex |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.01% | 13,149 | 13,220 | 11,892 | 9,684 | 9,796 | 9,888 | 8,007 | 8,004 | 8,004 |
| 0.1% | 12,502 | 12,506 | 10,794 | 8,647 | 7,979 | 8,069 | 6,806 | 6,801 | 6,801 |
| 0.5% | 12,041 | 12,059 | 10,021 | 6,756 | 6,011 | 6,107 | 6,323 | 6,320 | 6,321 |
| 1% | 11,740 | 11,739 | 8,989 | 5,722 | 5,761 | 5,862 | 6,139 | 6,136 | 6,136 |
| 5% | 10,102 | 10,102 | 7,813 | 4,938 | 5,435 | 5,532 | 6,016 | 6,012 | 6,013 |

## Original fallback audit and recovery

The original E1.0-A physical method reported 91 whole-event fallbacks across the five tolerances. The event-level audit covers all 210 event/tolerance cases and joins the archived exact 32-bit width-limit certificates.

| Original mechanism | Unique events | Event/tolerance cases | Evidence |
| --- | ---: | ---: | --- |
| Almost collinear | 6 | 30 | Exact pair witnesses exclude the independent robust box even at all-32-bit widths. |
| Exactly collinear | 6 | 30 | Duplicate-direction guard under a pure relative guarantee. |
| Global quantization-domain violation | 6 | 30 | Global-domain guard. |
| Numerical solver failure | 1 | 1 | Clustered event, 0.01%, nominal SLSQP success followed by residual rejection. |
| Recorded decoder precision fallback | 0 | 0 | No final fallback attributed to this mechanism in the archived physical-method records. |

Tree methods recovered all 91 of these event/tolerance cases. Scalar-global recovered 79, including all 30 exact-collinear and all 30 out-of-domain cases. Recovery means the event uses a packed record, possibly containing some individually lossless fields. At 1%, scalar-global retains one full fallback and spends 48 bytes on its raw coordinates. Tree-convex spends zero full fallback bytes and zero escape bytes. The v2 event control spends 9,072 bytes on full fallback coordinates before Zstandard. Raw and escape counts exclude their framing.

At 1%, the original six almost-collinear events contribute 1,188 scalar-global record bytes (5 recovered) and 1,005 tree-convex record bytes (6 recovered). The six exactly collinear events contribute 720 and 1,075 bytes respectively (6 recovered each). The six out-of-domain events contribute 776 and 1,011 bytes (6 recovered each). Category sizes exclude the common header and Zstandard frame. [Case-by-case fallback audit](../results/e2/fallback_audit.csv) · [Every category and tolerance](../results/e2/category.csv)

## Matched ablations at 1%

Within v3, noescape → global scalar saves 3,267 wrapped bytes and reduces whole-event fallbacks from 11 to one. Adding local scalar ranges costs 39 bytes at 1%, though it saves 668 at 0.1% and 745 at 0.5%. The shared-direction scalar step costs 101 bytes at 1%. The shared mapping guarantees identical decoded angles for equal input angles by construction. Switching to uniform tree residuals saves 366 packed payload bytes and removes the last whole-event fallback relative to shared scalar, while adding 563 tree-index bytes and increasing wrapped size by 277. Convex widths save 3 wrapped bytes over tree-uniform and tie tree-greedy. Across the five tolerances convex saves 2–5 wrapped bytes relative to uniform. The historical v2 comparison combines format and candidate-policy changes. The noescape control provides the matched v3 estimate of the escape contribution.

| 1% byte section | Event v2 | Scalar global | Scalar local | Scalar shared | Tree convex |
| --- | ---: | ---: | ---: | ---: | ---: |
| File header and checksum | 74 | 77 | 77 | 77 | 77 |
| Event framing | 210 | 251 | 251 | 251 | 252 |
| Parents | 0 | 0 | 0 | 0 | 563 |
| Shared mapping | 0 | 0 | 0 | 104 | 104 |
| Local scales | 0 | 0 | 1,744 | 1,732 | 1,752 |
| Widths and escape tags | 66 | 164 | 168 | 168 | 126 |
| Packed coordinates | 2,834 | 5,163 | 4,502 | 4,488 | 4,120 |
| Partial escapes | 0 | 240 | 192 | 192 | 0 |
| Full raw fields | 9,072 | 48 | 48 | 48 | 0 |
| Inner total | 12,256 | 5,943 | 6,982 | 7,060 | 6,994 |
| Zstandard net delta incl. frame | −517 | −221 | −1,221 | −1,198 | −858 |
| Complete wrapped file | **11,739** | **5,722** | **5,761** | **5,862** | **6,136** |

At 1%, convex produced 35 numerical candidates totaling 14,997.36 continuous model bits and 15,571 upward-rounded bits. At the five tolerances in order, the corresponding rounded minus continuous gaps were 695.18, 577.13, 621.72, 573.64 and 1,229.17 bits. These are optimizer-candidate totals over respectively 35, 35, 35, 35 and 41 events. The serializer chooses among verified uniform, repaired and adaptive records by full record bytes. The optimizer returned 181 numerical solutions across all 210 cases and reached its CPU cap in 29. Its width sums exclude serialization metadata and its residuals are numerical.

## Runtime and error at 1%

| Wrapped method | Encode s | Decode s | Exact verify s | Optimizer s | Maximum pair error | Bits per particle |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Event v2 | 1.143 | 0.013 | 0.538 | 0 | 0.98328% | 106.48 |
| Scalar global | 4.986 | 0.034 | 0.715 | 0 | 0.98328% | 51.90 |
| Scalar local | 3.907 | 0.041 | 0.683 | 0 | 0.98293% | 52.25 |
| Tree uniform | 2.825 | 0.047 | 0.816 | 0 | 0.78775% | 55.68 |
| Tree greedy | 8.645 | 0.061 | 0.705 | 4.719 | 0.78775% | 55.66 |
| Tree convex | 8.580 | 0.034 | 0.688 | 4.922 | 0.78775% | 55.66 |

Single-pass wall times measure the configured development run. Peak process RSS was 109,215,744 bytes (104.16 MiB) in the main pass and 82,780,160 bytes (78.95 MiB) in the matched control pass. The CSV RSS field is cumulative within each process.

[Compression ratios](../results/e2/figures/01_compression_ratio.svg) · [Metadata](../results/e2/figures/02_metadata.svg) · [Recovery](../results/e2/figures/03_fallback_recovery.svg) · [Physical error distribution](../results/e2/figures/04_physical_error.svg) · [Runtime](../results/e2/figures/05_runtime.svg)
