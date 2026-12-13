# Predeclared verification limits

Only the accepted 1,000-entry development prefix. Use at most 64 events and 4,096 objects per block, 256 objects per event, 160-bit Arb with one retry at 320 bits. Enumerate every nontrivial subset for signed events through multiplicity eight (at most 256 masks). Above eight use a signed sufficient bound or lossless preservation. Allow one precision refinement of the codec, then promotion and full fallback. At most 120 full pilot passes. Use a warm-up and three measured runs for principal methods. All measurements are development evidence.

## Independent checks

A bounded producer forms canonical candidates in PX5. Every attempt undergoes exact Fraction comparison and a source check. After a failed attempt, halve the block epsilon, then promote the first remaining active ordinal of each failing event, then all its remaining active objects. Rebuild the block each time. Four attempts maximum. A failure after that aborts the job. An unsupported object whose vector cannot be established requires lossless preservation of the entire event. [Promotion logs](../results/e3_2_b/logs/combined-1-strict.json) record the entry, attempt index, decision, cause and promoted ordinals. Earlier candidate failures never authorize a final output.

The [readback auditor](../python/physcompress/atlas/mixed_audit.py) decodes the actual container, streams fresh original windows, checks table alignment, auxiliary bytes, native mass bytes and escaped records, and recomputes all canonical originals. It calls the unchanged independent Fraction verifier and compares native decoded words, escape masks and verification against the reconstructed PX5 byte stream when the persistent backend is selected. No cached writer verdict authorizes publication. The same source predicates are used during search and independently reapplied by the auditor.

Supported pairs use the accepted Arb external comparison including source conversion, compression and actual export, both q directions ≤1.01, both slope errors ≤0.001 and each cross error ≤εC. Export uses the archived mass word or exact derived constant. Every supported-to-escaped comparison uses the original and exported Cartesian products with the escaped partner fixed, requiring |ΔC|≤ε|C|. Escaped-to-escaped pairs are exact by source identity and fixed interpretation. Undefined semantics never receive a vector certificate. Real interval comparisons are accepted only by separation or proved equality. Failure and unresolved are distinct results. Neither becomes a pass through floating residual thresholds.

## Scope

- Causal universal uses the old nonnegative theorem.
- Strict signed universal enumerates through eight, omitting only exact singletons, empty and entirely preserved subsets. Larger events require the [reserve condition](E3_2_B_SIGNED_THEORY.md). Unchanged signed events are exact.
- Experimental absolute applies a 1 GeV² global absolute budget to signed subsets with zero diagonal error. It retains all supported and mixed pair checks. This budget was too restrictive to retain any moving signed event in this experiment.
- Experimental selected tests the full signed event only in addition to pair checks. It does not infer universal validity. Experimental modes are separate scope IDs, excluded from the strict portfolio.
- Undefined data have source-byte preservation only. A certificate of defined physics cannot follow from an undefined input.

A separate [320-bit check](../benchmarks/mixed/check.py) directly squared Cartesian sums rather than using the pair-expansion algorithm. All 16,025 signed-event subsets of size ≥2 through eight objects passed, with maximum diagnostic relative error 0.00965003. The 13,921 signed-event pairs had strictly positive observed cross terms, minimum 0.00775171 GeV² and maximum diagnostic relative change 0.00966079. Negative cross terms and cancellation are tested separately. The largest supported-source relative pair error across the principal file was 0.00999482.

The implementation is tested against the formal results. The formal proofs do not verify the converter, native binary, wire parser or numerical library.
