# E3.3 | External benchmark on the exposed Track B corpus

[Protocol](E3_3_BENCHMARK_PROTOCOL.md) frozen in [af58838](https://github.com/AntonChigurr/PhysCompress/commit/af58838bdbbc051a6045e577b25f9c361b9a1dd0). The 20,000 events are from two already exposed runs. No new independent validation or population confidence is inferred.

[All size, performance and verification tables](E3_3_TABLES.md) | [Rate sweep](../results/e3_3/figures/05-tolerance.png) | [Machine-readable measurements](../results/e3_3/verification/measurements.csv) | [16 figures with CSV and SVG](../results/e3_3/figures/)

## Research answers

**A. Lossless reference.** Strict MXB1 at 1% used 1,923,971 bytes. The smallest common lossless output was shuffle with Zstandard 19 at 2,294,797 bytes. MXB1 saved 16.16% against this reference. [A3](E2_4_2_BOUNDED_VALIDATION_RESULTS.md) measured 25.21% against the earlier 2,572,504-byte minimum. The strongest selected [ROOT](E3_3_ROOT_COMPARISON.md) result was RNTuple LZMA at 2,133,882 bytes. The lossy total was 9.84% smaller at different granularity. Neither comparison establishes better lossless coding or superiority over an ATLAS production stack.

**B. Athena.** MXB1 saved 5.29% against the verified 14-bit [FloatCompressor-based wrapper](E3_3_ATLAS_COMPARISON.md). The result reverses at 0.01% and 0.1%, where verified Athena used fewer bytes. MXB1 was smallest at 0.5%, 1% and 5% on the registered grid.

**C. Scientific arrays.** At 1%, MXB1 saved 6.73% versus [SZ3 ABS](E3_3_SZ3_COMPARISON.md) and 6.26% versus [ZFP accuracy](E3_3_ZFP_COMPARISON.md). Single-pass SZ3 REL was the closest external verified result at 2,017,985 bytes, a 4.66% gap relative to that result. No parameter was switched after observing these differences.

**D. Quantity preservation.** The [QPET](E3_3_QPET_COMPARISON.md) scalar squared-coordinate test met its numerical targets yet failed 4,408 events before repair. The tested interface lacks a native universal ragged signed-subset constraint. The independently repaired wrapper used 2,037,842 bytes. The separate [BOA CPU experiment](E3_3_BOA_FEASIBILITY.md) demonstrated exact lossless decoding with a substantial checkpoint cost.

**E. Representation.** Just 40 bytes of the historical matched-control difference come from outer MW42 framing. The [accounting](E3_3_PERFORMANCE.md) cannot separate representation alone from information removal and inner layout.

**F. Performance.** MXB1 had lower verified wall time in the tested two-stage comparison, while external numerical encoding itself was much faster. Lossless shuffle plus Zstandard 19 took about 2.02 seconds per full pass versus 72.08 seconds for verified MXB1. Verification and input preparation must accompany any throughput claim.

**G. Observed Pareto results.** At 1% MXB1 alone was nondominated in size and verified wall time among the tested strict methods. On size versus measured pair distortion the strict frontier also includes verified Athena, ZFP accuracy and SZ3 REL. These rankings change when cut migrations, exact preservation, CPU allocation or the requested tolerance change. See [class-specific frontiers](../results/e3_3/verification/pareto.csv).

**H. Weaknesses.** MXB1 produced 121 whole copies versus 3 for ZFP accuracy. It had 27 in/out cut decisions (10 pt, 12 eta, 4 mass and 1 angular), versus zero for verified Athena and ZFP accuracy and one each for SZ3 ABS and QPET. These selections are outside the certificate guarantee. See [reserved research questions](PHYSCOMPRESS_V2_RESEARCH_OPPORTUNITIES.md).

## Physical and engineering checks

All three principal MXB1 passes matched all twenty A3 output digests. Across one pass there were 135,611 objects, 521,642 pairs and 68,894 enumerated moving masks. All strict final variants accounted for all original event keys, collections, objects, masses, MET and auxiliary words. There were zero observed final violations, missing objects, mass-word changes or unresolved required certificates. Each principal variant verified 18,407 causal and 1,593 signed events. Two negative collection mass squares precluded real square-root diagnostics while remaining covered by signed verification. External native candidates generally failed the strict contract. One Athena candidate event had an invalid coordinate domain.

[Stress tests](../results/e3_3/verification/stress.json) covered 42 projected examples, including mixed, exact and near-collinear and high-count cases through 64 initial objects. All five principal strict routes passed. The [separate signed suite](../results/e3_3/verification/signed.json) reproduced 70 accepted and 28 rejected algebraic controls out of 98, seven negative-cross cases and seven sufficient reserve cases. Neither set enters the comparison totals.

Local regressions passed 310 Python and Studio cases, seven native CTest groups and eight optional codec probes. [Audit rules](E3_3_PHYSICAL_FAIRNESS.md), [literature](E3_3_LITERATURE_REVIEW.md), [limitations and Track A](E3_3_LIMITATIONS.md), [reproduction](E3_3_REPRODUCIBILITY.md).

## Before 1.0

Lock down a versioned public decoder and cross-platform corpus checks, publish per-domain limits and cut migrations, then resolve run and fill provenance and preregister the separate confirmatory draw. Preserve the original co-primary gates. No optimization or large-scale sampling was launched.
