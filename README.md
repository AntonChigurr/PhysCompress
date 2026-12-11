# PhysCompress

PhysCompress studies mathematical certificates for preserving observables under compression of relativistic particle data. The current observable is the squared invariant mass of a finite subset of particles.

Given two events indexed by the same finite set, the goal is to bound the change in the Minkowski square of the total four-momentum for every subset. The conditions use the original and reconstructed Gram entries, exact preservation of individual mass shells, and, when needed, a finite absolute-error budget shared across all subsets.

## Verified foundations

The Lean 4 formalization covers Minkowski geometry, the massless and massive light-cone chart, the null boundary ray, mass-shell preservation, and the pairwise identities. It derives the subset Gram expansion from the square of the summed four-momentum. It proves the massless equivalence between distinct-pair relative constraints and all-subset guarantees, the massive cross-term sufficient condition, and the mixed absolute-relative certificate.

The non-vacuity suite includes accepted and rejected reconstructions, exact accounting of ordered-pair allowances, and a massive counterexample in which every two-particle subset meets a relative tolerance that the three-particle subset violates.

## Scope and research roadmap

The current phase is M7.1-A, the semantic and non-vacuity audit. The proofs work over exact real numbers. The project has no executable compressor, finite-precision implementation, performance measurements, or guarantees for observables beyond the formalized invariant mass. Later research may address constructive algorithms, numerical error bounds, and a C++20 implementation. A separate literature audit is required before making claims of scientific novelty. A verified theorem establishes the Lean proposition under its stated hypotheses.

## Build and inspect

Install Elan and run these commands in Ubuntu, WSL, or another supported Lean environment from the repository root.

```bash
lake exe cache get
bash scripts/verify.sh /tmp/physcompress-build.log
```

The repository pins Lean and Mathlib. The default target includes the witness module and the kernel axiom checks. The audit script can also export the fully elaborated statements and proof snapshots with `--export`.

- [Research log](docs/RESEARCH_LOG.md)
- [Theorem registry](docs/THEOREM_REGISTRY.md)
- [Semantic audit](docs/SEMANTIC_AUDIT.md)
- [Non-vacuity report](docs/NON_VACUITY_REPORT.md)
- [Complete elaborated statements](docs/THEOREM_STATEMENTS.txt)

The source is available under the [MIT License](LICENSE).
