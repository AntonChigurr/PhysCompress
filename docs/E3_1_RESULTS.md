# E3.1 | Native backend results

The [C++20 library and CLI](E3_1_CPP_ARCHITECTURE.md) implement exact canonical verification and discrete PX5 compression and decoding. [Arithmetic](E3_1_ARITHMETIC_SEMANTICS.md), [wire compatibility](E3_1_BINARY_COMPATIBILITY.md), [CLI](E3_1_NATIVE_CLI.md) and [Studio](E3_1_STUDIO_INTEGRATION.md) describe the trust boundaries. Python remains the default and independent verifier.

## Verification

Seven CTest groups passed in each of Windows and Linux Debug and Release and Linux sanitizer builds. [Differential testing](E3_1_DIFFERENTIAL_TESTING.md) matched all 34 frozen files. Python passed 235 tests. Lean completed 6,664 build jobs with 399 named theorems and 746 kernel reports including generated declarations. The audit covers the existing mathematics. It does not certify the C++ implementation.

## Measurements

[Performance tables](E3_1_PERFORMANCE.md) and [12 plots with source data](../results/e3_1/figures/) cover 56 standalone and 32 Studio worker observations including warm-ups. The three kernel targets passed. Hybrid execution missed end-to-end acceleration. Every measured output passed the Python checks and matched its counterpart byte for byte.

The reused 1,000-entry ATLAS sample retained 6,709 objects across 608 eligible and 392 lossless events, with 11,089 pairs. The 64-entry demonstration retained 472 objects over 28 eligible and 36 lossless events, with 491 pairs. PX5 PCS1 used 132,679 and 9,452 bytes respectively. The shuffle control used 128,429 and 8,969. Historical E2.4.1 results stand. These measurements support implementation parity only.

[Overview](../results/e3_1/screenshots/01.png) · [Verification](../results/e3_1/screenshots/05.png) · [Jobs](../results/e3_1/screenshots/08.png) · [Settings](../results/e3_1/screenshots/09.png)

[Reproduction](E3_1_REPRODUCIBILITY.md) · [Robustness](E3_1_SECURITY_AND_ROBUSTNESS.md) · [Limitations](E3_1_LIMITATIONS.md) · [Proposed E3.2 work](E3_2_OPTIMIZATION_PLAN.md)
