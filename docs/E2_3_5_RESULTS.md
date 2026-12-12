# E2.3.5 | Independent scientific validation

**All three 10% size endpoints failed. All three 2× runtime endpoints passed.** Both strict ordinary non-regression endpoints passed. Engineering checks passed. PX5 fast reduced wrapped size against v4 scalar in every measured stream and tolerance, but gains were modest outside deliberately near-collinear events. There was no incremental wrapped benefit from geometry at 1% in any of the three confirmatory corpora.

## Frozen decisions

| Corpus | Endpoint | Reference | PX5 fast | Effect | Outcome |
|---|---|---:|---:|---:|---|
| Ordinary | 1% size | 23,372 B | 21,778 B | 6.82% | **FAIL** |
| Ordinary | 1% encode | 17.1115 s | 2.8089 s | 6.09× | **PASS** |
| Ordinary | .01% no increase | 30,119 B | 27,957 B | 7.18% | **PASS** |
| Ordinary | .1% no increase | 26,955 B | 24,985 B | 7.31% | **PASS** |
| Mixed | 1% size | 17,559 B | 16,590 B | 5.52% | **FAIL** |
| Mixed | 1% encode | 15.0253 s | 2.2583 s | 6.65× | **PASS** |
| High multiplicity | 1% size | 15,625 B | 15,043 B | 3.72% | **FAIL** |
| High multiplicity | 1% encode | 34.2052 s | 5.7553 s | 5.94× | **PASS** |

Size uses complete level-3 Zstandard frames against v4 scalar. Runtime uses median standalone encoding against v4 geometric, including encoder verification. Strict size tests required equality or improvement only. The two descriptive tolerances had no thresholds. No portfolio was used.

## All measured effects

Each cell reports total wrapped saving versus v4 scalar followed by incremental saving versus matched PX5 scalar, both in percent. C+D is a fresh complete encode. D and C+D are sensitivity analyses.

| Tolerance | A ordinary | B mixed | C high | D near | C+D |
|---|---:|---:|---:|---:|---:|
| .01% | 7.18 / 0 | 4.63 / 0 | 4.73 / .25 | 51.24 / 49.13 | 16.92 / 13.84 |
| .1% | 7.31 / 0 | 5.41 / 0 | 3.50 / .33 | 42.09 / 39.83 | 12.18 / 10.93 |
| .5% | 5.28 / 0 | 5.05 / 0 | 5.65 / .15 | 40.70 / 41.99 | 12.30 / 10.95 |
| 1% | 6.82 / 0 | 5.52 / 0 | 3.72 / 0 | 38.07 / 37.45 | 10.08 / 8.23 |
| 5% | 7.52 / 0 | 5.59 / 0 | 5.27 / .01 | 37.63 / 43.53 | 11.21 / 10.01 |

[Complete benchmark tables](../results/e2_3_5/TABLES.md) contain all 125 method/stream/tolerance rows including SM64 controls, inner and wrapped bytes, compression ratios, timings, rates and memory. [Paired comparisons](../results/e2_3_5/comparisons.csv) include both denominators, actual hashes-equal flags and wins/ties/losses. The [artifact directory](../results/e2_3_5/) contains all counts, strata, profiles and verification logs.

![Savings by stream](../results/e2_3_5/figures/02_savings.png)

## What the wrapper changed at 1%

| Stream | Raw / raw Zstd | v4 scalar bare / wrapped | PX5 fast bare / wrapped | Raw / PX5 wrapped | PX5 record W/T/L vs v4 | vs matched |
|---|---:|---:|---:|---:|---|---|
| A | 78100 / 66143 | 29847 / 23372 | 23800 / 21778 | 3.586× | 320/0/0 | 0/320/0 |
| B | 70292 / 55811 | 22854 / 17559 | 20901 / 16590 | 4.237× | 222/4/62 | 0/288/0 |
| C | 57460 / 46803 | 16347 / 15625 | 23705 / 15043 | 3.820× | 0/0/24 | 1/23/0 |
| D | 16468 / 10917 | 4159 / 3299 | 2076 / 2043 | 8.061× | 16/0/0 | 16/0/0 |
| C+D | 73908 / 57974 | 20429 / 18976 | 25761 / 17064 | 4.331× | 16/0/24 | 17/23/0 |

W/T/L compares bare event records excluding shared headers. Every A record was shorter, yet v4 recovered 6,475 bytes through wrapping against only 2,022 for PX5. Of the 6,047-byte inner advantage, 1,594 bytes survived. In B, bare massless records fell from 5,802 to 4,020 bytes and massive records from 8,931 to 7,083. Mixed-composition records grew from 8,044 to 9,733. All C event records grew versus v4 scalar. The dense 14,336-byte PX5 mass channel contains substantial repetition, and wrapping reversed the aggregate ordering. The effect of each individual channel on a shared frame cannot be measured by subtraction.

At every tolerance A and B had identical matched PX5 hashes. At 1% all 608 events used zero-origin log coding. C selected 23 zero-origin and one box record, saving 16 bare bytes but zero wrapped bytes against matched scalar. C hashes differed. Elsewhere on C the incremental benefit peaked at 0.3322%. Outside D the evidence supports shared coding gains with little further improvement from geometry.

## Near-collinear sensitivity

All 16 D events selected box origins at 1%. The per-cell totals below combine two events. α is the mean event angular contribution fraction. Scalar and fast refer to PX5 bare event records.

| Radius | μ | α | Scalar | Fast | Scalar angular bytes | Fast angular bytes |
|---|---:|---:|---:|---:|---:|---:|
| 1e−6 | 0 | 1 | 602 | 354 | 492 | 212 |
| 1e−6 | 1e−18 | .999995 | 954 | 374 | 252 | 216 |
| 1e−6 | .019 | 4.15e−8 | 258 | 150 | 140 | 0 |
| 1e−6 | 10000 | 3.93e−14 | 266 | 154 | 144 | 0 |
| 1e−5 | 0 | 1 | 554 | 350 | 444 | 208 |
| 1e−5 | 1e−18 | .99999993 | 586 | 370 | 460 | 212 |
| 1e−5 | .019 | 1.63e−6 | 234 | 150 | 116 | 0 |
| 1e−5 | 10000 | 3.19e−12 | 254 | 154 | 132 | 0 |

The two box centers per cell cost 32 extra metadata bytes (54 versus 22). At both radii large mass contributions allowed zero-bit angular residuals after centering. The transmitted origins still carry direction. At zero and tiny mass, angular differences dominate and residual precision matters. At 1% matched scalar also used 64 literal fields across D versus none for fast. The angular column totals exclude literals. Independent draws per cell prevent attributing every byte difference to mass alone.

Adding D increased wrapped geometric savings from zero to 1,530 bytes. D by itself saved 1,223 wrapped bytes. Zstandard context and framing prevent additive attribution. The descriptive 10.08% total on C+D does not rescue the C endpoint.

![Sensitivity](../results/e2_3_5/figures/07_near.png)

## Negative results and historical context

All positive size regressions for the planned comparisons are listed in [regressions.csv](../results/e2_3_5/regressions.csv). Relative to v4 scalar, v4 geometric added 5, 9 and 7 wrapped bytes on A at .01%, .1%, .5% and 5, 2, 14 and 12 on B at .01%, .1%, .5%, 1%. Matched PX5 scalar added 81 and 312 wrapped bytes on D at .5% and 5%. PX5 fast never grew against either scalar after wrapping. Its bare files grew against v4 scalar at every tolerance on C and C+D, by 6,940–7,358 and 2,608–5,411 bytes respectively.

[E2.3.3](E2_3_3_RESULTS.md) reported 6.78% v4 stress savings, .71% after excluding near events and −.04% on generalization. Its four failed endpoints stand. [E2.3.4](E2_3_4_RESULTS.md) reported 19.66% ordinary development savings and 9.25× speedup with identical matched outputs. Independent A retained that identity but achieved 6.82% and 6.09×. The distributions and codec comparisons differ between phases. D demonstrates benefits from local centering even for mass-dominated pairs, unlike the earlier tree-only factorial pattern.

[Protocol](E2_3_5_VALIDATION_PROTOCOL.md) · [Compliance](E2_3_5_PROTOCOL_COMPLIANCE.md) · [Limitations](E2_3_5_LIMITATIONS.md) · [Reproduction](E2_3_5_REPRODUCIBILITY.md) · [Pilot readiness](PX5_ATLAS_READINESS.md)
