# E2.4.2-A3 | 13 December 2026

Decision | Outcome
---|---
A. [Access](E2_4_2_A3_TRANSPORT.md) and [staging](E2_4_2_A3_STAGING.md) | Historical direct XRootD and complete staging succeeded. HTTPS fallback worked. Range probe failed. Both independent sources reused.
B. [Admission](E2_4_2_A3_SOURCE_ADMISSION.md) | Two file-specific Track B bindings accepted. One unsupported schema and one incomplete source retained in the A2 ledger.
C. [Registration](E2_4_2_BOUNDED_VALIDATION_PROTOCOL.md) | Frozen and pushed in 31181cd0f0de8464c96d6f1cdf65f7467595928f before physics.
D. [Bounded experiment](E2_4_2_BOUNDED_VALIDATION_RESULTS.md) | Completed 20,000 events. Both descriptive references exceeded. Strict saved 25.21% versus the aggregate lossless winner. Nonempty whole fallback reduction was 98.59%.
E. Confirmatory experiment | Blocked and unlaunched. Zero approved Track A clusters. Preserve 40-cluster design and both confidence gates.

Measured temporary ROOT peak under tmp was 3,305,347,939 bytes including historical and A2 sources. Successful cleanup left the prior 2,582,179,378 bytes intact. Disk free was 47,711,367,168 bytes at the first-file checkpoint. Output files total 14,989,546 bytes. The working copy of the outputs remains under ignored tmp/a3-output for audit. No ROOT files published. Phase start approximately 22:03 Dubai, bounded run finished about 22:33. No change to the accepted codec, physical audit, Studio, original protocol or proof tree.

Local tests passed 293 Python and Studio cases including 18 new tests and seven native CTest groups. The preregistration passed [Lean](https://github.com/AntonChigurr/PhysCompress/actions/runs/49145114910), [native](https://github.com/AntonChigurr/PhysCompress/actions/runs/49145114949) and [Python](https://github.com/AntonChigurr/PhysCompress/actions/runs/49145114971). See [reproduction](E2_4_2_A3_REPRODUCIBILITY.md), [limitations](E2_4_2_A3_LIMITATIONS.md) and [unsent support draft](ATLAS_SUPPORT_REQUEST.md).
