# E2.3.4 | Performance

Ryzen 7 7840HS, single process and single-thread BLAS. One warm-up and three timed repetitions for the ordinary shortlist at every tolerance. The separate independent readback follows the encode timer. Timers include the encoder's own final verification. Generation charges for v4 sum fixed method diagnostics, excluding initial raw checks. PX5 measures generation wall time. Memory is cumulative process peak working set.

| Ordinary 1% | Wrapped | Median encode s | Decode s | Independent check s | Particles/s |
|---|---:|---:|---:|---:|---:|
| Frozen scalar | 15360 | 4.847 | .0425 | .501 | 396 |
| Frozen geometric | 15341 | 11.524 | .0421 | .513 | 167 |
| Bounded scalar | 12395 | .933 | .0103 | .534 | 2059 |
| Bounded fast | 12395 | .921 | .0109 | .502 | 2084 |
| Refined scalar | 12340 | 1.312 | .0099 | .501 | 1464 |
| Refined fast | 12340 | 1.246 | .0105 | .505 | 1541 |

The observed frontier has two points, bounded fast and refined fast. Variations between equal-size implementations include host noise. The selected refined fast encoded 205.47 events/s. Its median generation, assembly/selection and internal final verification were .7475, .0028 and .4955 s respectively. Component medians need not add to the median total. Its observed peak was 80,027,648 bytes. Across the study the maximum was 107,618,304 bytes.

The [cache diagnostic](../results/e2_3_4/profiling.csv) checks each reconstruction twice, substitutes the source first particle and restores the reconstruction. Exact decision vectors agreed. Ordinary median time fell from 1.964 to .389 s (5.05×), stress from 3.399 to .572 and factorial from 1.522 to .266. This repeated-edit workload favors caching. These numbers cannot be multiplied by the end-to-end speedup. A single fresh independent pass remains a significant cost.

The fast bounded selector spent .00263 s computing ordinary features. It agreed with the ten-mode oracle on 254/256 labels and surrendered four inner bytes. Stress matched 8/9 labels at equal summed length. Factorial matched 36/36. The scalar-only choice missed 1,474 stress bytes. See [selector table](../results/e2_3_4/selector.csv). The additional v4-inclusive portfolio cost several seconds per ordinary file. When both files already existed, checking both and choosing took 1.863 s at 1%. These are distinct workloads.

![Pareto frontier](../results/e2_3_4/figures/12_pareto.png)
