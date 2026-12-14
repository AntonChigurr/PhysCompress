# Scientific review of version 1

The [scientific snapshot](https://github.com/AntonChigurr/PhysCompress/tree/8504beab203beff39c779bd3ee6efe9f8e26caf7) is unchanged. See the [hash inventory](../paper/supplementary/freeze.json), [recomputed aggregates](../paper/supplementary/audit.json), [registration](../results/e2_4_2_b/manifests/plan.json) and [proof appendix](../paper/appendices/proofs.tex). Source hashes normalize CRLF to LF. Native executable hashes refer to the historical builds. A separately packaged executable has its own digest.

## Independent checks and reused code

The [audit](../scripts/e5_audit.py) checked 208 ledger entries, including eight timing-only entries, against stored digests. In local mode it also checked sizes and digests of 2,080 outputs and recovered all 200 scientific raw projections from level-19 lossless outputs. The 2,000 scientific results are ten configurations on each of 200 windows. No timing pass adds events. Source ROOT files were not reread in E5. This is a reconciliation with accepted evidence. It reuses the published analysis routines and the lossless decoder. It does not constitute independent experimental replication or a new numerical proof of the historical event certificates.

The first audit implementation omitted a duplicate summary field when comparing accounting schemas. Including complete_bytes alongside strict resolved the comparison. No measured values changed. No material discrepancy was found. The earlier memory interruption and retry remain in the [record](E2_4_2_B_PERFORMANCE.md).

## Numerical checks

* The application received 8,836,523,756 bytes including repeat transfers. Unique full sources totaled 4,339,422,243 bytes. Neither measures raw selected input.
* 6,400,000 event bytes plus 29,534,632 object bytes plus 14,600,000 MET bytes give 50,601,872. Subtracting 24,315,658 yields 26,286,214 bytes saved. The ratio is 2.08104062 and reduction 51.94711769%.
* Primary shuffle was 32,480,131 bytes. Secondary level 19 was 29,230,189. Savings were 25.1368% and 16.8132% respectively. Verified Athena, ZFP and SZ3 used 25,575,557, 25,874,330 and 26,092,933 bytes. The 1% ranking does not extend to the [exposed sweep](../paper/figures/athena.csv).
* [Exact bounds](../results/e2_4_2_b/statistics/bounds.json) for the registered endpoints remain 0.24736985646025986 and 0.9741276225676704. Estimates are 0.2513682287796192 and 0.9778645669291338. Historical whole copies fell from 79,375 to 1,757. The stratified paired procedure uses the 250th ordered result among 10,000, conditional on guarded-block exchangeability. Fill independence is unproven.
* [Certificate evidence](E2_4_2_B_PHYSICAL_VALIDATION.md) covers 200,000 events, 1,866,832 objects, 12,880,786 pairs and 521,936 enumerated masks. No observed final violations, losses or mass changes. Four decisions per event gave 275 changes among 800,000 decisions. A negative squared invariant still has a defined sign even when its real square root is unavailable.
* [Times](../paper/figures/runtime.csv) are accumulated worker seconds. Session wall time is 2,983.76 s. Sampled RSS reached 6,260,060,160 bytes. Decimal MB and GB use powers of 1,000.

## Mathematical scope

The signed expansion holds without positivity. The causal relative implication needs nonnegative terms, and equivalence with pair tests is established on the null slice. Sharp independent-box extrema do not justify replacing the signed certificate with that causal argument. The reserve and convex lower-loss tests are sufficient only. The paper gives a fixed-endpoint counterexample and states the boundary at q = 0. The proof base contains 425 named theorems and 797 kernel reports, including supporting results. The numerical verifier, policy evidence, C++ encoder, GUI and third-party software are outside the Lean trust claim.
