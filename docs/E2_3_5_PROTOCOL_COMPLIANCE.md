# E2.3.5 | Compliance and integrity

**Engineering PASS. No protocol deviations or unfinished configurations.** The independent scientific outcomes are [reported separately](E2_3_5_RESULTS.md).

The checkout matched 64c6a1548ec90fcf153a58e8b047912456c817ed. The [dedicated freeze](https://github.com/AntonChigurr/PhysCompress/commit/24be4490eb99a20ac1141f656f07b9f70bb38671) was pushed and remote HEAD verified before drawing any event. The [manifest](../results/e2_3_5/manifests/) fixes source and configuration digests after CRLF to LF normalization, installed packages and generator semantics. The before and after inventories matched. The experimental implementation was b135157609bb0de71040c572a592e1c917690c8f35aece3cbe971f5e77696be9. Configuration JSON SHA-256 was d4283aee4f9c33caef774545c514f402953edcff74d9ac8a8cfc3507f95b14c0. No codec, verifier, proposal, historical result or Lean declaration changed. No portfolio or parameter adjustment was used.

| Stream | Seed | Events | Particles | Pairs | Canonical SHA-256 |
|---|---:|---:|---:|---:|---|
| A | 88251 | 320 | 2400 | 12400 | 6b05da847e095d18de758a0ec9f6514cc12ceb82e17e22a34be250c9d34e973f |
| B | 88252 | 288 | 2160 | 11160 | 111d8986abbca4a250dcac0fc5fc174d600b43e8865053f5ea0b7e4738366f0d |
| C | 88253 | 24 | 1792 | 85120 | 4abb0990b3a74f1cd19f61a0199a69137581d235bce39eaf8237ffa6d7e12f17 |
| D | 88254 | 16 | 512 | 7936 | 3e66fe3cae0d905ad6d8ed4b625c2a1dc0694037df9347f761355619d01fdf28 |
| C+D | Reused | 40 | 2304 | 93056 | 1532c693c58f6d0ea596dcd1a3a8e3be73ffdb301eb9cb08041f112028edce0f |

## Audit counts

There are 648 unique source events, 6,864 particles and 116,616 distinct input pairs. C+D adds no new observations. Five streams × five tolerances × five methods × two file forms give 250 configurations with 174 distinct SHA-256 digests. Each principal method used one warm-up and three measured calls, raw one descriptive call. This produced 850 bare and wrapped readbacks.

| Stream | Checks per configuration set | All readback checks | Cartesian subsets | Wall seconds |
|---|---:|---:|---:|---:|
| A | 620000 | 2108000 | 332052 | 934.86 |
| B | 558000 | 1897200 | 300000 | 777.10 |
| C | 4256000 | 14470400 | 0 | 2130.18 |
| D | 396800 | 1349120 | 0 | 238.10 |
| C+D | 4652800 | 15819520 | 0 | 2351.24 |
| Total | 10483600 | 35644240 | 632052 | |

The first column counts each configuration once. Repeated timings, raw references, identical files and the combined stream are dependent. Totals exclude internal encoder checks and supplemental profile probes. Every run used one CPU benchmark process at a time, one BLAS thread and fewer than 7200 seconds per stream. See [totals](../results/e2_3_5/totals.csv).

The harness checked file identity and integrity, metadata and section sums, exact wrapper reproduction, events, ordinal alignment, mass words, literal fields and each pair using the unchanged Fraction verifier. No violation was observed. Maximum q factor was below 1.005877, x error below .000977 and y error below .000977. All decisions used exact values before display rounding. Zero-reference testing remained active, but there were no exact zero-reference pairs in this sample. Direct exact four-vector enumeration covered every subset through n=8, reusing identical reconstructions per event and tolerance. Larger cases use MassiveTree.subset_bound.

PX5 fast used no raw event fallbacks or partial escapes in any stream. The v4 scalar used four raw events at .01% and one at .1% on D and again on C+D. Full literal and raw counts appear in each summary. Raw SM64 rows are intentionally lossless.

All 172 accepted Python tests and eight new infrastructure cases passed. The pinned Lean build completed 6,664 jobs with 399 named results and 746 environment-backed kernel reports. The original v4 and PX5 decoders were exercised on every corresponding output.
