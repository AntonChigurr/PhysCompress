# E2.1 limitations

The correlated proofs apply to finite rooted trees, massless chart momenta, and an independent product of root, edge and energy intervals. Coupling the errors with additional realized-coordinate constraints can remove physical extremizers. The full coordinate-image theorem makes it possible to check when these extra restrictions are redundant. The implementation additionally supports branch-reset escapes and exact verification of the final binary64 record.

Convexity applies to positive log radii and a fixed topology, with separately fixed zero radii. It establishes no guarantee of best integer widths, shortest serialized records or best topology. The Euclidean MST remains a deterministic experimental geometry. SLSQP and greedy search use finite CPU budgets and numerical residuals. Convex coding is an optional research mode. Time-based solver exits can change which candidates are available in repeated runs.

The v3 extension uses two event flag bits for common exponent encoding. The current decoder accepts original v3 records. A decoder from before E2.1 rejects records carrying the new flags. When every nonescaped field on an angular axis has the same local exponent and at least two coefficients, one exponent byte represents them all. All other scales keep the previous literal representation. Mode tags, padding, root and parent indices, shared vertex maps and escape semantics use the same machinery across scalar and tree candidates.

Event selection minimizes the complete inner record over the generated verified candidates with a fixed tie order, scalar-global, scalar-local, scalar-shared, tree-uniform, tree-greedy, tree-convex, then raw. Zstandard works on the assembled file. A policy with smaller event records can still produce a larger wrapped file. Per-event byte differences therefore use inner records.

The benchmark covers only the original synthetic development corpus. Seed 3701 and the additional independent evaluation plan remain unopened. Follow the frozen protocol for validation. Development savings establish engineering evidence on the configured corpus, with no scientific novelty claim.
