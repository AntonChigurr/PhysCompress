# Interpreting the E2.2 results

## Scope of the evidence

Both corpora use the same synthetic generator as development. The seeds are independent of development and the category mix is fixed by design. The original held-out sample has only one event per category and multiplicity. The large sample has four. The results support the six prespecified comparisons on these exact streams. They do not estimate the frequency of nearly collinear cases in detector data. The thresholds at 0.01% and 0.1% arose from development observations.

The matched scalar comparison isolates the practical benefit of allowing tree records under the frozen search and escape rules. At strict tolerances almost-collinear events accounted for over 95% of bare savings in every comparison. Most events tied. The 128-particle result uses records within the large stream. Zstandard compresses across records, so attributing individual wrapped bytes to that stratum would require a different experiment.

The primary control uses archived event-v2 with different representation and fallback options. The primary percentage includes the effect of moving away from full raw fallbacks. At 1% the matched scalar comparison saved only 72 wrapped bytes on held-out and cost 129 bytes on large. At 0.5% and 5% both corpora showed less than 2% improvement against scalar. A shortest bare record policy cannot guarantee the shortest wrapped stream.

## Cost of encoding

The benchmark reused each fixed candidate pass across policies. Its reported hybrid time charges the full sum of the relevant passes. Direct production encoding can reuse event contexts within a policy. Supplemental runs called the production encoder, wrapped and wrote each file and verified its reconstruction. Each median uses three measured repetitions after one warm-up. All direct outputs had the benchmark hashes.

| Corpus | Tolerance | Scalar direct seconds | Hybrid direct seconds | Hybrid wrapped bytes saved vs scalar |
|---|---:|---:|---:|---:|
| Held-out | 0.01% | 18.245 | 19.964 | 1838 |
| Held-out | 0.1% | 20.388 | 31.008 | 1211 |
| Held-out | 0.5% | 14.950 | 23.704 | 97 |
| Held-out | 1% | 13.556 | 13.884 | 72 |
| Held-out | 5% | 5.567 | 12.971 | 41 |
| Large | 1% | 251.508 | 190.849 | −129 |

[Held-out samples](../results/e2_2/heldout/standalone.csv) · [Large samples](../results/e2_2/large/standalone.csv)

Direct runs overlapped the benchmark and supplemental diagnostics. The large scalar timing ran under parallel load. Later hybrid repetitions ran after the worker pool finished. The apparent direct speed advantage on large is confounded by that change in load. Only the primary tolerance received additional direct timing on large. All methods and tolerances have benchmark timings. The measured RSS sums over workers can count shared pages multiple times.

The large benchmark charged 29.12 versus 15.98 seconds at 0.01% and 38.62 versus 24.81 seconds at 0.1% for hybrid versus scalar. The strict savings could matter when storage or transfer dominates. At loose tolerances the marginal bytes do little to justify the extra search. No application-specific compute or bandwidth budget was supplied. The convex hybrid offered zero additional wrapped savings here. Iteration-boundary limits and the fixed candidate grid constrain what that observation says about convex optimization more generally.

## Correctness and novelty

The Lean audit preserves the existing mathematical statements. The exact decoded checks supply evidence for these binary64 files, with positional identity and a nonnegative pair decomposition underlying the subset guarantee. This experiment adds no implementation proof, optimality theorem or priority claim. The synthetic comparisons establish no ranking against SZ3, ZFP, QPET or CERN production systems. No external-data experiment or C++ work was started.
