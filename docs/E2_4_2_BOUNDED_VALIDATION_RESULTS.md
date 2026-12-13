# Track B | 20,000 unseen events

Registration [31181cd](https://github.com/AntonChigurr/PhysCompress/commit/31181cd0f0de8464c96d6f1cdf65f7467595928f) was pushed before access. [Frozen protocol](E2_4_2_BOUNDED_VALIDATION_PROTOCOL.md) and [exact input plan](../results/e2_4_2_bounded/manifests/plan.json). All 20 scheduled windows completed without replacement or changes. No failures among 120 files. The units below are complete MW42 bytes for the selected records.

Method | 283608 (2015) | 300487 (2016) | Total | Method seconds including readback
---|---:|---:|---:|---:
Historical PX5 | 1,220,607 | 1,386,587 | 2,607,194 | 312.46
Native rows | 1,252,097 | 1,433,836 | 2,685,933 | 236.31
Native columns | 1,224,238 | 1,399,041 | 2,623,279 | 233.74
Shuffle plus Zstandard | 1,204,138 | 1,368,366 | 2,572,504 | 239.46
Matched lossless | 1,200,690 | 1,375,975 | 2,576,665 | 76.82
Strict MXB1/MW42 | 906,051 | 1,017,920 | 1,923,971 | 176.81

The best lossless method changed by file. Pooled shuffle wins by 4,161 bytes over matched lossless. Its aggregate size divided by strict is 1.33708. Strict saved 648,533 bytes (25.21%) against shuffle and 683,223 (26.21%) against PX5.

Run | Events | Savings vs best lossless | vs PX5 | Nonempty full copies PX5 to strict | Reduction | Window savings range
---|---:|---:|---:|---:|---:|---:
283608 | 10,000 | 24.54% | 25.77% | 4,248 to 65 | 98.47% | 23.74 to 25.39%
300487 | 10,000 | 25.61% | 26.59% | 4,343 to 56 | 98.71% | 25.16 to 25.95%
Pooled | 20,000 | 25.21% | 26.21% | 8,591 to 121 | 98.59% | 23.74 to 25.95%

Window fallback reductions ranged from 97.31% to 99.54%. Both files exceeded both descriptive targets. The observed strict advantage was 1.07 percentage points higher in the second run. These files have different object counts (61,449 and 74,162). The design cannot separate run, year, occupancy and other effects. No confidence intervals or population estimates.

![Per-window comparisons](../results/e2_4_2_bounded/figures/windows.png)

## Independent verification

Every strict output was read back and audited against its original records. The second inventory pass checked all entries and unique run/event keys, counts, method hashes and completion records. No lost events, lost objects, mass-word violations, identity or boundary failures, unsupported-domain events or unresolved certificates. The audit preserves ordered auxiliary streams and 11,067 producer-derived muon masses.

Measure | 283608 | 300487 | Pooled
---|---:|---:|---:
Canonical objects | 60,149 | 72,799 | 132,948
Exact escaped objects | 1,300 | 1,363 | 2,663
Supported-supported pairs | 206,401 | 298,025 | 504,426
Supported-escaped pairs | 5,244 | 7,118 | 12,362
Escaped-escaped pairs | 2,210 | 2,644 | 4,854
Universal causal events | 9,219 | 9,188 | 18,407
Universal signed enumeration | 431 | 315 | 746
Universal signed reserve | 285 | 442 | 727
Signed exact preservation | 65 | 55 | 120
Enumerated moving subset masks | 37,090 | 31,804 | 68,894

All 135,611 objects accounted for, 98.04% canonical and 1.96% exact escapes. All 521,642 pairs accounted for. Universal event coverage was 20,000/20,000 including empty and unchanged events. Exact identity covers fixed subsets. Zero-reference inequalities admit no additive slack. Mask counts exclude structural cases and reserve proofs.

The maximum recorded relative change in the supported pair cross term was 0.999988616%. Maximum relative light-cone q change was 0.542985% and maximum absolute slope change 0.000976533. Maximum mass change was zero. The verifier tests signed subset obligations directly or by sufficient conditions and does not log a realized maximum over all signed subsets. The pair maximum cannot be interpreted as that maximum.

Diagnostic maxima include absolute energy change 20.5665 GeV, pt change 8.5640 GeV and angular distance change 0.1281. The 1% contract does not separately constrain all such observables. Two source collections had negative total mass squared, making the real square-root mass undefined. The signed invariant remains defined. No diagnostic transition of that kind was recorded.

Wall time including staging and gates was 1,331.74 seconds. Per-window work summed to 601.38 and 724.70 seconds respectively. Maximum sampled worker plus children was 249,819,136 bytes. Timings include source reads and verification with this machine and staging strategy.

[Window table](../results/e2_4_2_bounded/benchmarks/windows.csv) | [Complete summaries](../results/e2_4_2_bounded/benchmarks/summary.json) | [Verification records](../results/e2_4_2_bounded/verification/) | [Compressed outputs](../results/e2_4_2_bounded/benchmarks/outputs/) | [Logs](../results/e2_4_2_bounded/logs/)
