# Research log

| Phase | Reference | Verified work |
| --- | --- | --- |
| M7.1 | `feaeaf6bd468c40950644a48225b623587c30827` | Pinned Lean foundations, physical definitions, algebraic identities, and subset certificates. |
| M7.1-A | `76f3d463d8ab0992561a3a571c42f683b50e6e0f` | Reviewed all baseline statements, added the named massless equivalence and concrete positive and negative witnesses, exported elaborated declarations and reproducible proof-audit artifacts. |
| M7.2 | `1338a517343a0d6eabd7efd2d450d6ebb36728f9` | Proved scalar and angular extrema, exact massless and massive physical pair extrema, and the universal massless event certificate. Added witnesses and environment-backed axiom coverage. |
| M7.3 | `3e43d65b70d10e38e088366adf0989ef35f06061` | Verified the exact massless convex formulation, strict feasibility and optimizer existence, model bit rounding, and the improved massive convex sufficient model. |
| M7.4 | `9dfbe30fd513efaa469ca4896edeafdf33b0b421` | Verified uniqueness, exact derivatives, KKT and duality, continuous and rounded gap certificates, sparse active supports, screening, and worst-case irredundancy. |
| E1.0 | `1e44caae9fcda465db765b3e093bc27c4886292e` | Built and measured the CPU Python codec, independent exact verifier, packed baselines, and synthetic development experiment. [Measured results](E1_RESULTS.md) |
| E1.0-A | Dedicated discrete and serialization audit commit | Reproduced E1.0, implemented bounded and joint rounding, and compared shared v2 formats. Joint rounding reduced payload bits. The 10% complete-file target remained unmet. [Audit results](E1_A_RESULTS.md) |
| E2.0 | Dedicated correlated geometry commit | Derived exact path extrema and convex constraints, implemented v3 residual and scalar coding, and exact-verified the five-tolerance development comparison. The best scalar file reached 5,722 bytes at 1%. Tree coding recovered all prior fallback cases. [Results](E2_RESULTS.md) |
| E2.1 | Dedicated hybrid and correlated proof commit | Kernel-checked the global correlated box certificate and coordinate caps, compared verified event-local policies, and froze the independent validation protocol. [Audit](E2_1_SEMANTIC_AUDIT.md) |
| E2.2 | `088a5386f35fcebb0f87c2a5432738a74f7baf27` | Completed both frozen synthetic corpora. All six byte endpoints passed. [Results](E2_2_RESULTS.md) |
| E2.3.1 | Massive and mixed formal theory | Preserved 331 named Lean theorems and added 60. Verified attainable extrema, subset guarantees, convex sufficient constraints, rational semantics and non-vacuity witnesses. [Audit](E2_3_1_SEMANTIC_AUDIT.md) |
| E2.3.2 | Canonical PHYC v4 Python codec | Implemented lossless mass serialization, exact independent verification, matched scalar and correlated tree methods. All 110 development smoke files passed. [Measured results](E2_3_2_RESULTS.md) |
| E2.3.3 | Frozen at ffe1f3453b2603fb92d1a4d824f390dfff73fc20 | Independent synthetic validation passed engineering checks. Both primary endpoints failed. Only the two stricter stress endpoints passed. [Results](E2_3_3_RESULTS.md) |
| E2.3.4 | PX5 development | Added sensitivity and cluster proofs, 399 named results total. Ordinary development savings reached 19.66% against frozen scalar with zero incremental geometric savings. [Measurements](E2_3_4_RESULTS.md) |
| E2.3.5 | Frozen at 24be4490eb99a20ac1141f656f07b9f70bb38671 | All three 1% size targets failed. All three runtime and both strict ordinary non-regression endpoints passed. [Independent results](E2_3_5_RESULTS.md) |

[E2.4.1](E2_4_1_RESULTS.md) retained 1,000 ATLAS events and 6,709 selected objects. At 1% PX5 fast used 3.48% fewer bytes than v4 scalar and 4.51% more than native shuffle. 392 events required source fallback.

[E3.0 Studio Alpha](E3_0_TEST_REPORT.md) adds Windows desktop workflows. The 64-entry application demonstration retained 472 selected objects. PX5 fast used 9,452 bytes versus 8,969 for shuffle. [Versioned source investigation](ATLAS_FALLBACK_RESEARCH.md) leaves the accepted fallback policy unchanged.

## E3.1 | Native parity

[Implementation and measurements](E3_1_RESULTS.md) on frozen inputs matched all 34 files and met the three kernel targets. Full hybrid PX5 latency rose from 19.912 to 22.309 seconds on the reused 1,000 entries. The original negative size result stands.

## E3.2-A | End-to-end native acceleration

[Measured ablation](E3_2_A_RESULTS.md) found a 2.99× matched improvement at four lanes. Bounded source reuse provided the largest reduction. Exact verification and fallback coverage stayed unchanged. Five new Lean results bring the total to 404. Signed fallback remains a [proposal](E3_2_B_FALLBACK_THEORY_PLAN.md).

## E3.2-B | Signed invariants and MXB1

[Development results](E3_2_B_RESULTS.md) under the bound Athena interpretation extended universal coverage to 653 causal and 347 signed events. The strict file saved 18.38% versus the smaller measured lossless control. One pt selection migrated. The 26.662 s full job is slower. [Independent protocol](E2_4_2_PROPOSED_PROTOCOL.md) remains a proposal.

## 2026-12-13 | E2.4.2-A

[Development results](E2_4_2_A_RESULTS.md) preserve the prior outcomes. Matched strict median improved 2.350 times with unchanged bytes and independent readback. MW42 split storage saved 17.952% against the minimum control. One pt selection migrated. The two related file fixtures share one cluster. The [metadata review](E2_4_2_A_SAMPLING_FRAME.md) admits no independent source. [Conditional preregistration](E2_4_2_VALIDATION_PROTOCOL.md) retains 40 components and one million events. Stop before selection.

## 2026-12-14 | E3.3

[Registration](E3_3_BENCHMARK_PROTOCOL.md) af58838 preceded the external campaign on the exposed A3 windows. [Measurements](E3_3_RESULTS.md) reproduce all A3 strict bytes. Shuffle with Zstandard 19 narrows the common lossless gap to 16.16%. Verified MXB1 wins the principal size comparison, while verified Athena wins at 0.01% and 0.1%. MXB1 had more selection changes and whole copies. Keep runs 283608 and 300487 outside future unseen validation. No Track A launch.

## 2026-12-14 | E2.4.2-B

[Registration](E2_4_2_B_FINAL_PROTOCOL.md) 52d9276 preceded any independent physics read. [Results](E2_4_2_B_RESULTS.md) cover 40 guarded acquisition blocks, 200,000 events and ten methods. Both original endpoints passed under conditional block assumptions. Strict physical verification covered 12,880,786 pairs. Preserve the 275 changed decisions and one operational memory restart. Exclude the newly exposed runs from future unseen sampling. The million-event proposal remains unexecuted.

## 2026-12-14 | E4

[Studio 1.0.0-rc.1](E4_RELEASE_READINESS.md) integrates registered policy checks, bounded storage, independent verification and selected-record exports. The [raw supplement](E4_HISTORICAL_RAW_SIZE_ACCOUNTING.md) recovered 200 original input hashes without new sampling. The [Windows test report](E4_TEST_REPORT.md) records actual application workflows, memory limits and release gaps. E5 review remains pending.
