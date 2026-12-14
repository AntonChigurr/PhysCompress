# Decoded physical validation

The [per-window evidence](../results/e2_4_2_b/benchmarks/) covers actual decoded streams, with independent source identity, order, boundary, auxiliary, MET, Float32 mass and derived muon checks. MXB1 represented 1,820,359 objects canonically and escaped 46,473 exactly, including 21,409 mixed events. The 83,670 muon masses follow the registered accessor. No mass-word failures, event losses, object losses, unresolved certificate cases or final strict violations were observed.

All 200,000 events have universal certificates conditional on the admitted stored semantics. The 176,834 causal and 23,166 signed events include 16,112 signed reserve proofs, 5,297 signed enumerations with 521,936 masks and 1,757 exact signed fallbacks. Pair checks total 12,880,786 with 12,299,546 supported-supported, 440,824 mixed and 140,416 escape-escape pairs. The maximum source-relative cross error was 0.99999791%. Each verified wrapper covered the same pair total. [Counts and maxima](../results/e2_4_2_b/verification/physical.json) distinguish proof paths.

## MXB1 decisions

Selection | Original true | Decoded true | Enter | Leave | Changed per 200,000
---|---:|---:|---:|---:|---:
pT at least 25 GeV | 160044 | 160057 | 94 | 81 | 0.0875%
Absolute eta at least 2.5 | 128144 | 128167 | 31 | 8 | 0.0195%
Delta R below 0.4 | 112490 | 112483 | 8 | 15 | 0.0115%
Pair mass at least 90 GeV | 157621 | 157621 | 19 | 19 | 0.0190%

All paired decisions were defined. Equal mass-selection totals conceal 38 migrations. Across 800,000 decisions there were 275 changes (0.034375%). These are decisions, potentially multiple per event. [All methods](../results/e2_4_2_b/verification/selection.csv) include PX5, strict wrappers and the exact reference. Lossless equivalence transfers the latter to all exact encodings.

[Observable distributions](../results/e2_4_2_b/verification/observables.csv) give joint defined counts, separate undefined counts, maximum errors, magnitude histograms and absolute and relative errors including wrapped phi. Use GeV, GeV squared and radians. Report relative errors only for nonzero references. Full collection mass was undefined for 87 negative squared sums on each side. The signed squared values remain defined. There were 192,688 nonempty events. Maxima included 24.355 GeV in pT, 0.14170 in eta, 0.13534 radians in phi, 0.14150 in delta R and 11.451 GeV in pair mass. The 1% invariant contract does not impose a uniform 1% error on arbitrary diagnostics.
