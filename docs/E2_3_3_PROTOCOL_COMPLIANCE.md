# E2.3.3 protocol compliance

**PASS for engineering.** No change to the frozen methods, profiles, sources, distributions, endpoint definitions or timing plan. No incomplete configuration, correctness defect, repair, post hoc exclusion or protocol deviation observed. Scientific outcomes are [separate](E2_3_3_RESULTS.md).

The accepted base was 29974cb9e7484d747a0f29364f7aa333d0a788fc. Local and remote HEAD matched the dedicated [freeze](https://github.com/AntonChigurr/PhysCompress/commit/ffe1f3453b2603fb92d1a4d824f390dfff73fc20) before generation. Both stages checked frozen hashes. The production API received 32 explicitly. No development inputs entered the measurements.

| Input | Seed | Events | Particles | Distinct pairs | Canonical SHA-256 |
|---|---:|---:|---:|---:|---|
| A | 58231 | 112 | 4064 | 172720 | 41df2e4a58987fc37994c2fb43cbe555ae554b2ed80c23f4b770cd99222663fb |
| B | 68231 | 72 | 540 | 2790 | 169ecd81eeb153a806ef5fbeea6fdf06c8118673ad39f00653bc907f55287770 |

## Audit denominator

Each comparison used one warm-up and three measured passes. Both bare and wrapped files were independently read and decoded. A configuration means scope, tolerance, method and wrapping within one corpus. Different configurations sometimes yield the same bytes. The 130 A and 110 B configurations produced 118 and 50 distinct file digests respectively.

| Scope | Files per pass | Pair checks once | Pair checks all four passes |
|---|---:|---:|---:|
| A full | 110 | 18,999,200 | 75,996,800 |
| A filtered | 20 | 3,022,600 | 12,090,400 |
| B full | 110 | 306,900 | 1,227,600 |
| Total | 240 | 22,328,700 | 89,314,800 |

The 960 readbacks cover 175,510 distinct input pairs. Filtered data reuse A ordinals. Extra checks in candidate generation and production self-verification are excluded from these independent totals. Each standalone encode ran its own final verification and returned the same bytes by SHA-256 as the independently verified shared output. Timing repeats add no independent scientific observations.

- PASS for counts, event boundaries, ordered particle comparisons, every mass word and all escape masks. Each decoder enforced framing, checksums and metadata. All writes matched their readbacks. Every section sum matched the inner file, each wrapper expanded exactly, and the retained files matched all 240 summary lengths and hashes.
- PASS for exact relative cross checks including zero references and the coordinate caps. All five violation counters were zero across all passes. Across tolerances and methods, maximum symmetric q factors were 1.005872 and 1.005865 (rounded), maximum x errors 0.00098939 and 0.00097651 or less, maximum y errors 0.00098893 and 0.00098013 or less. All acceptance decisions used fractions.
- PASS for 102,628 A and 124,192 B direct Cartesian subset comparisons through n=8, including empty subsets, with identical ordinal reconstructions reused within a tolerance. Larger events use MassiveTree.subset_bound from exact mass equality and all pair bounds.
- PASS for resource limits. A finished in 3314.21 s and B in 123.70 s. Isolated calls preceded shared work. Local CPU only, four workers maximum and one BLAS thread per worker.
- PASS for regression and proof integrity. All 134 existing tests plus five benchmark cases passed. The pinned build completed 6,662 jobs. Kernel audit preserved 331 earlier and 60 E2.3.1 named theorems and 737 kernel reports including generated declarations.

See the [protocol](E2_3_3_VALIDATION_PROTOCOL.md), [manifest directory](../results/e2_3_3/manifests/) and [reproduction steps](E2_3_3_REPRODUCIBILITY.md).
