# E2.3.3 independent validation

**Engineering PASS. Both primary endpoints FAIL.** The default hybrid saved 6.78% on stress inputs and increased the generalization file by two bytes. Only the two strict stress endpoints cleared the prespecified 10% target. The evidence supports a concentrated benefit in a synthetic corner case. It does not establish a general compression advantage.

## Complete Zstandard files

S is the scalar-only hybrid and H the default hybrid. Entries are actual bytes including the frame. Savings equal 100(S−H)/S. Each decision uses unrounded counts.

| Corpus | Tolerance | S | H | Savings | Decision |
|---|---:|---:|---:|---:|---|
| Stress | **1%** | 42,095 | 39,239 | 6.78% | **FAIL** |
| Stress | 0.01% | 55,068 | 47,996 | 12.84% | PASS |
| Stress | 0.1% | 51,294 | 43,603 | 14.99% | PASS |
| Stress | 0.5% | 44,252 | 40,614 | 8.22% | Descriptive |
| Stress | 5% | 38,793 | 37,647 | 2.95% | Descriptive |
| Generalization | **1%** | 4,530 | 4,532 | −0.04% | **FAIL** |
| Generalization | 0.01% | 6,027 | 6,027 | 0.00% | FAIL |
| Generalization | 0.1% | 5,259 | 5,267 | −0.15% | FAIL |
| Generalization | 0.5% | 4,750 | 4,755 | −0.11% | Descriptive |
| Generalization | 5% | 4,188 | 4,188 | 0.00% | Descriptive |

![Wrapped savings](../results/e2_3_3/figures/02_savings.png)

## Where the bytes came from

Every median paired bare difference was zero. The default includes all scalar candidates, so it cannot lose bare bytes. A shorter sequence can compress less well under a whole-file wrapper. On B at 1%, one local event saved one byte and the remaining 71 tied. All five B wrapped files tied or grew.

| Tolerance | A wins/ties/losses | B wins/ties/losses | A bare saved | From near | Filtered S wrapped | Filtered H wrapped | Filtered saving |
|---|---|---|---:|---:|---:|---:|---:|
| 0.01% | 29/83/0 | 0/72/0 | 7,843 | 7,415 | 41,901 | 41,498 | 0.96% |
| 0.1% | 34/78/0 | 2/70/0 | 8,192 | 7,648 | 38,338 | 37,696 | 1.67% |
| 0.5% | 21/91/0 | 1/71/0 | 4,794 | 4,492 | 35,287 | 34,978 | 0.88% |
| 1% | 22/90/0 | 1/71/0 | 3,886 | 3,640 | 34,192 | 33,949 | 0.71% |
| 5% | 22/90/0 | 0/72/0 | 2,170 | 1,986 | 32,537 | 32,400 | 0.42% |

At 1%, the 14 near events accounted for 93.67% of bare savings. Clustered events contributed 244 bytes and shared directions two. The five other categories tied. Freshly encoding the 98 retained events gave small positive wrapped savings at all tolerances. This sensitivity analysis cannot separate the effect of angle from the tiny masses used in the near group.

The A default selected global/local/shared scalar records 78/2/10 times and uniform/greedy trees 20/2 times. B selected 71 global records and one uniform tree. See the full paired data for [A](../results/e2_3_3/stress/paired.csv) and [B](../results/e2_3_3/generalization/paired.csv), plus [A strata](../results/e2_3_3/stress/strata.csv) and [B strata](../results/e2_3_3/generalization/strata.csv) by category, multiplicity, mass composition, positive mass-squared range and minimum slope separation.

## Matched controls at 1%

| Method | A inner | A wrapped | B inner | B wrapped |
|---|---:|---:|---:|---:|
| Raw64 | 130516 | 98727 | 17588 | 14086 |
| Verified float32 | 100148 | 75896 | 11180 | 7575 |
| Scalar global | 50996 | 45191 | 5729 | 4530 |
| Scalar local | 51571 | 42957 | 6485 | 4926 |
| Scalar shared | 50101 | 42910 | 6485 | 4926 |
| Scalar hybrid | 46304 | 42095 | 5729 | 4530 |
| Tree uniform | 47223 | 42753 | 6532 | 5101 |
| Tree greedy | 47209 | 42758 | 6528 | 5096 |
| Tree convex | 47204 | 42779 | 6532 | 5101 |
| Default hybrid | 42418 | 39239 | 5728 | 4532 |
| Convex hybrid | 42409 | 39263 | 5728 | 4532 |

Convex search saved nine inner bytes over default on A but added 24 wrapped bytes. It had no size benefit on B at 1%. The isolated default took 125.37 s on A and 2.24 s on B, versus 94.97 s and 1.34 s for scalar-only.

All 240 file configurations passed independent validation, including the filtered comparison. See [engineering checks](E2_3_3_PROTOCOL_COMPLIANCE.md), [timing](PERFORMANCE_PROFILE.md), [limitations](E2_3_3_LIMITATIONS.md), [reproduction](E2_3_3_REPRODUCIBILITY.md), [A summary](../results/e2_3_3/stress/summary.csv), [B summary](../results/e2_3_3/generalization/summary.csv) and [12 figures with data](../results/e2_3_3/figures/).
