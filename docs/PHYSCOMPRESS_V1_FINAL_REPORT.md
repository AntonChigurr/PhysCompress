# PhysCompress 1.0 review

[Manuscript](../paper/PhysCompress.pdf) · [Sources](../paper/main.tex) · [Audit](E5_SCIENTIFIC_AUDIT.md) · [Replication](E5_REPRODUCIBILITY.md) · [Release decision](E5_RELEASE_READINESS.md)

## Repository abstract

PhysCompress controls signed invariant mass squared for every subset of selected reconstructed particles. It combines light-cone precision bounds, explicit treatment of cancellation and exact storage for difficult objects. On 200,000 registered ATLAS Open Data events, the 1% setting reduced 50,601,872 raw selected bytes to 24,315,658 bytes with no observed final certificate failures. Four selection tests still recorded 275 changed decisions. The results apply to the admitted source semantics and guarded run sample.

## Scope of completion

The paired primary endpoints passed under the registered conditional assumptions. The stronger secondary lossless control reduced the observed advantage to 16.8132%. MXB1 saved 4.9262% against verified Athena. Athena encoded numerical candidates much faster and required fewer whole copies. On the exposed two-file sweep Athena used fewer bytes at 0.01% and 0.1%. Full production storage, detector truth and universal downstream equivalence remain outside scope. The original million-event design remains unexecuted.

Local regression covered 326 Python and Studio tests, seven Windows native and seven Linux sanitizer groups and eight optional codec probes. The Lean audit separates 425 named statements from 797 kernel reports. [Windows acceptance](E5_CLEAN_WINDOWS_TEST.md) covers a separate hosted runner and both unsigned distributions. [Release notes](../RELEASE_NOTES.md) and the [checklist](E5_RELEASE_CHECKLIST.md) distinguish review from publication.
