# E2.3.4 | Why tree coding often loses

At 1% on 256 ordinary events, v4 greedy tree coding cut angular payload by 1,853 bytes. Its scales and topology cost 4,639 bytes. Energy coding barely changed. The complete greedy file grew by 2,795 bytes before wrapping and 2,171 after wrapping. The v4 hybrid retained only a 19-byte wrapped gain.

| Measured inner component | Scalar hybrid | Greedy tree |
|---|---:|---:|
| Angular payload | 7124 | 5271 |
| Energy payload | 3200 | 3199 |
| Scales | 0 | 3807 |
| Topology | 0 | 832 |
| Width descriptors | 768 | 770 |
| Escape words | 0 | 8 |
| Other including mass and framing | 9629 | 9629 |
| Complete inner | 20721 | 23516 |
| Complete wrapped | 15360 | 17531 |

Mean nonescaped x widths fell from 13.99 to 10.76 bits. Mean q widths stayed near 13. Mean x and y spans were 0.792 and 0.791. Event means of minimum and median slope separation were 0.249 and 0.633. The mean maximum MST depth was 3.99 and mean root path distance 0.641. Absolute and tree residual empirical entropies were 3.476 and 3.446 bits per observed symbol. These small-sample plug-in estimates pool both slopes after multiplying by 512 and rounding. They are a diagnostic of repetition, with strong finite-sample bias. They cannot predict Zstandard cost. On stress events the gap widened to 3.931 versus 3.121.

The [event table](../results/e2_3_4/diagnostics.csv) includes maximum/minimum q and positive μ ratios, widths, scales, escape counts, coordinate spans, mean fractions and absolute energy elasticities. Fractions use exact rational terms before conversion. Pairs with zero reference have a separate count. On ordinary events the event-weighted mean fractions were α=0.9155, β=0.0445 and γ=0.0399. Mean absolute log sensitivities were 0.945 and 0.941. Broad energy precision relaxation would therefore be risky.

## Controlled scale experiment

Within each n, hold all energies and underlying directions fixed across 12 cells. Each entry is the total bare byte gain of the frozen hybrid over the frozen scalar across n=8,16,32. The center is constant and mass squared varies independently.

| Angular multiplier | μ=0 | μ=10⁻¹⁸ | μ=.019 | μ=10000 |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 |
| .01 | 37 | 37 | 0 | 0 |
| .000001 | 261 | 261 | 0 | 0 |

At .01, changing μ from zero to .019 moves mean α from 1 to 0.260. At .000001 it falls below 0.000001. With μ=.019 the pure greedy tree loses 59 bytes even at the smallest scale. With tiny μ but broad angles it loses 73. The combination of small angular spans and high angular contribution makes accurate differences costly for a global scalar representation. Correlated residuals can preserve those differences. Larger mass terms reduce that pressure and the coordinate cap eventually limits further savings. Neither small mass nor proximity alone predicted a win. Each cell has only three events. Repeated source geometry across cells makes whole-factorial Zstandard ratios unsuitable for population inference.

![Factorial results](../results/e2_3_4/figures/03_factorial.png)
