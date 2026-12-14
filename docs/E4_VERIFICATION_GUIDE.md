# What each check establishes

1. **Decode and check** parses supported structures, versions, lengths and applicable checksums and enforces stream alignment. It does not need the original. Integrity is separate from scientific correctness.
2. **Internal checks** include format-specific decoder consistency such as MI42 policy binding, event extents and stored mass consistency. No source-independent physical pass is inferred. Legacy canonical verification uses the matching input. An unsupported internal proof is unavailable.
3. **Audit against source** requires the exact source and matching policy. Strict compression invokes the historical exact and interval audit including all pair types, zero cases, signed or causal subset coverage, collection structure and escapes. Lossless profiles check identities, ordering, counts, native words and soft MET instead. Any failed check stops the job. Only successful jobs may publish.

Use Jobs for failure details. The Verification workspace reports available method-specific counters and maxima. Missing diagnostics cannot be interpreted as measured zeros. Signed invariant square can remain defined with undefined real mass. The historical selection diagnostics can change despite verification. A hash match is insufficient to certify unsupported producer semantics.

The selected-record export rereads the written JSON rows or ROOT columns and compares them with a fresh decoder pass. Float64 reconstructed coordinates in the analysis export carry no new compression guarantee. For lossless data the JSON native hex preserves exact selected source words. Keep the original to repeat the independent audit.
