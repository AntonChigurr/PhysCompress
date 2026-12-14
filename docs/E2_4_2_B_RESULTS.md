# E2.4.2-B | Registered multi-run evaluation

[Protocol](E2_4_2_B_FINAL_PROTOCOL.md) and [plan](../results/e2_4_2_b/manifests/plan.json) were pushed and checked remotely at [52d9276](https://github.com/AntonChigurr/PhysCompress/commit/52d9276f44d7c5dd184316359e8587f37db775a2) before physics reads. All 40 first-ranked files passed, with 20 disjoint runs per year. The registered 200 windows completed for every method. Timing repetitions are excluded. The sample contains 200,000 events and 1,866,832 objects. No event or object was lost.

## Complete bytes at 1%

Method | 2015 | 2016 | Total | Verified worker seconds
---|---:|---:|---:|---:
Historical PX5 | 12,341,515 | 20,660,069 | 33,001,584 | 1184.0
Native rows | 12,767,552 | 21,528,717 | 34,296,269 | 344.8
Native columns | 12,478,738 | 20,978,537 | 33,457,275 | 362.1
Native shuffle | 12,199,910 | 20,280,221 | 32,480,131 | 345.4
Matched lossless | 12,218,608 | 20,394,525 | 32,613,133 | 305.6
Strict MXB1 | 9,244,007 | 15,071,651 | 24,315,658 | 1321.1
Shuffle Zstandard 19 | 10,903,618 | 18,326,571 | 29,230,189 | 19.9
Verified Athena | 9,725,111 | 15,850,446 | 25,575,557 | 2141.6
Verified SZ3 relative | 9,762,586 | 16,330,347 | 26,092,933 | 2073.9
Verified ZFP accuracy | 9,805,808 | 16,068,522 | 25,874,330 | 1981.8

Both [co-primary endpoints](E2_4_2_B_STATISTICAL_ANALYSIS.md) passed under the guarded acquisition model. MXB1 saved 25.1368% against original shuffle and reduced PX5 whole copies from 79,375 to 1,757. The stronger secondary lossless comparison narrowed savings to 16.8132%. [Athena](E2_4_2_B_EXTERNAL_COMPARISON.md) was closest in total strict bytes. Its three changed decisions compared favorably with MXB1's 275. [Physical results](E2_4_2_B_PHYSICAL_VALIDATION.md) support the specified certificate only.

![Complete storage](../results/e2_4_2_b/figures/01_complete.png)

See [all sixteen figure sets](../results/e2_4_2_b/figures/), [performance and recovery](E2_4_2_B_PERFORMANCE.md), [limitations](E2_4_2_B_LIMITATIONS.md) and [reproduction](E2_4_2_B_REPRODUCIBILITY.md).

## E4 readiness

The frozen implementation completed the scientific workload with one operational restart. Proceed to release review with a conditional stored-record claim. Keep the 1% scope and source policy visible to users, document the selection changes and high-multiplicity memory risk, and include recovery and binary compatibility in packaging checks. Preserve the exclusions for these 40 runs. Any wider acquisition claim needs separate evidence. E4 and algorithm changes were outside this phase.
