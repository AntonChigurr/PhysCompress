# E2.3.4 | Development results

**Engineering passed. The ordinary development targets were met. Independent validation is pending.** The selected PX5 refined policy saved 19.66% against the frozen scalar hybrid and encoded 9.25 times as fast as the frozen geometric hybrid at 1%. Its improved scalar-only counterpart produced byte-identical ordinary files at every tolerance. The ordinary advantage belongs to shared coding and precision changes. E2.3.3 retains its original four failed endpoints.

## Ordinary development, 256 events and 1,920 particles

Complete level-3 Zstandard files in bytes. The selected policy is fast feature selection, discrete allocation, default log indices, 64-event byte-shuffled columns at every tolerance. All speedups use standalone encodes including final verification. The columns headed scalar and geometric refer to frozen v4.

| Tolerance | Scalar | Geometric | Matched PX5 scalar | Refined PX5 | Saving vs scalar | Speedup vs geometric |
|---|---:|---:|---:|---:|---:|---:|
| .01% | 20788 | 20797 | 18354 | 18354 | 11.71% | 9.22× |
| .1% | 18249 | 18249 | 15444 | 15444 | 15.37% | 8.10× |
| .5% | 15989 | 16008 | 13176 | 13176 | 17.59% | 6.63× |
| 1% | 15360 | 15341 | 12340 | 12340 | 19.66% | 9.25× |
| 5% | 14069 | 14069 | 11203 | 11203 | 20.37% | 6.56× |

At 1% the 16,933 inner bytes comprise 10 header and CRC, 44 block headers, 608 metadata, 8,192 mass payload, 2,471 energy, 2,808 x and 2,800 y bytes. There were no escapes or raw fallbacks. The 12,340-byte frame used 51.42 bits per particle and achieved a 5.064× ratio against the 62,484-byte four-word raw container. All 256 events chose scalar log coding. The [summary](../results/e2_3_4/summary.csv) reconciles complete inner sections including padding and measured wrapped sizes for every method.

## Secondary development screens at 1%

| Corpus | Frozen scalar | Frozen geometric | Refined scalar | Refined | Gain vs frozen scalar | Additional geometry gain |
|---|---:|---:|---:|---:|---:|---:|
| Stress | 3634 | 3225 | 3236 | 2759 | 24.08% | 14.74% |
| Stress excluding near | 2586 | 2561 | 2203 | 2202 | 14.85% | 0.045% |
| Matched factorial | 2189 | 1978 | 2776 | 2295 | −4.84% | 17.33% |

The seven-event exclusion corpus was completely re-encoded. Four of nine stress events used box origins. On the repeated factorial design the refined candidate regressed by 106 bytes relative to frozen scalar. The separate [available-file guard](../results/e2_3_4/guard.csv) retained the 2,189-byte scalar file. The standalone figures above never receive a precomputed baseline.

The bounded policy was faster, but the refined policy reduced size at both strict tolerances and on stress, while retaining substantial runtime headroom. It gives up 15 wrapped bytes versus bounded at 5%. We selected the single refined configuration for the [proposed next protocol](E2_3_5_PROPOSED_PROTOCOL.md).

[Root causes](E2_3_4_ROOT_CAUSE_ANALYSIS.md) · [Theory](E2_3_4_MATHEMATICAL_THEORY.md) · [Design](E2_3_4_ALGORITHMIC_DESIGN.md) · [Ablation](E2_3_4_ABLATION.md) · [Performance](E2_3_4_PERFORMANCE.md) · [Audit](E2_3_4_SEMANTIC_AUDIT.md) · [Limitations](E2_3_4_LIMITATIONS.md) · [Reproduction](E2_3_4_REPRODUCIBILITY.md) · [14 figures](../results/e2_3_4/figures/)
