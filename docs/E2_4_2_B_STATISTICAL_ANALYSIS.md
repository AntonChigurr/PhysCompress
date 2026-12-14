# Paired inference under the guarded run-block model

The [screen](E2_4_2_B_CLUSTER_DESIGN.md) and [individual admissions](E2_4_2_B_SOURCE_ADMISSION.md) support 40 distinct guarded blocks as conditional units. Run ranges are 266919 to 284285 and 301932 to 311365. Each year contributes 100,000 events, respectively 634,454 and 1,232,378 objects. The difference in object density makes equal event counts quite different byte weights. The target is the ratio of pooled totals with equal block allocation by year. Neither individual events nor windows count as independent replicates.

[Analysis](../benchmarks/b42/stats.py) reproduced the original paired estimates and lower bounds exactly. In 10,000 paired draws, stratify by year, resample 20 blocks per year, recompute the minimum of the four primary lossless totals and take the 250th smallest value for each endpoint. No zero denominators. The registered intersection requires both strict inequalities.

Endpoint | Estimate | One-sided 97.5% lower | Threshold | Conditional result
---|---:|---:|---:|---
Complete savings | 25.1368% | 24.7370% | >2% | Pass
Whole fallback reduction | 97.7865% | 97.4128% | >50% | Pass

Savings by year were 24.2289% and 25.6830%. Whole copies fell from 35,463 to 703 and 43,912 to 1,054, reductions of 98.0177% and 97.5997%. The worst block for savings was 2015-02 at 20.9061%, the best 2016-30 at 28.6269%. Fallback reduction ranged from 88.1013% in 2016-34 to 99.8582% in 2016-30. Window savings ranged from 20.4181% to 28.9923%, reductions from 85.1351% to 100%. No negative savings appeared against primary or tested secondary controls.

Merging successive selected blocks in pairs gave descriptive lower values of 24.7016% and 97.3686%. Quartets gave 24.5873% and 97.3184%. These checks reduce effective replication and cannot identify long-range dependencies. If the assumed conditional exchangeability or separation fails, only descriptive estimates survive.

[All draws](../results/e2_4_2_b/figures/05_bootstrap.csv) | [Bounds](../results/e2_4_2_b/statistics/bounds.json) | [Runs and blocks](../results/e2_4_2_b/statistics/cluster.csv) | [Windows](../results/e2_4_2_b/statistics/window.csv) | [Year totals](../results/e2_4_2_b/statistics/aggregate.csv)
