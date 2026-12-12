# E2.3.1 semantic audit

## Gate result

The pinned Lean 4.36.0-rc2 build completed 6,662 jobs with no warnings or errors. The audit checked 737 kernel theorem entries including generated declarations. All 331 named theorems at `088a5386f35fcebb0f87c2a5432738a74f7baf27` remain, with 60 additional named results for a total of 391. The Python regression suite passed 65 tests. No formal obligation remains open within the requested scope.

The final local build used an empty project build directory under WSL with the existing pinned Mathlib dependencies. From the repository root, run the following on a fresh checkout with the pinned dependencies available.

```bash
LEAN_NUM_THREADS=3 bash scripts/verify.sh docs/E2_3_1_BUILD.log --export-e231
PYTHONPATH=python python -m pytest python/tests -q
```

The extended audit compares all previous Lean files except the audit driver against the accepted commit. It requires all baseline names in the loaded environment and direct dependency reports for the new claims. It imports every proof module with private access, rejects project axioms and checks transitive dependencies of every project theorem against the existing allowlist of propext, Classical.choice and Quot.sound. The source scan remains active. Generated helper names count toward kernel reports only.

[Fresh build](E2_3_1_BUILD.log) · [Elaborated declarations and axioms](E2_3_1_THEOREM_STATEMENTS.txt) · [Direct theorem references](E2_3_1_PROOF_DEPENDENCIES.md)

## Review of the elaborated statements

The review compared Lean's rendered types for all 60 new named results with the definitions and full explicit export. It checked binder order, physical assumptions, reference observables, quantifiers, endpoint directions and units.

- `muMomentum` takes squared mass directly. `mu_agrees` substitutes m² into that slot. Only the bridge to the existing extrema uses sqrt μ. `mu_shell` requires positive q. `mu_future` and the input structure impose nonnegative μ. `mu_boundary` covers every future causal p with E+pz ≤ 0.
- `source` and `restored` build actual four-vectors. The unchanged identity-indexed μ occurs in both. `pair_total` uses the old square of a sum on a two-element finset. The distinctness hypothesis prevents set collapse. `cross` and `changed` are twice the Minkowski product. The inherited scalar name `massivePairSq` also denotes this cross quantity.
- `backward_simulation` quantifies over any admitted proxy errors. Its final type records both energy assignments, both signed differences and the resulting physical equality. Distinct identities are required even at a shared vertex. `extrema` quantifies over all admitted global errors and gives separate existential witnesses. The endpoint formulas use the full path radius once. Extra caps are redundant only when bounded by the coordinate-radius test.
- `robust_iff` has two directions and a nonnegative tolerance. Its right side checks both endpoints. `zero_iff` forces exact reconstructed zero. `zero_cross` requires both zero masses and equal slopes. `shared_group` lets every identity have a separate energy error. It does not identify particles.
- `unordered_expansion` uses a linear order to count each pair once. `subset_bound` uses the ordered Gram expansion with coefficient one per orientation, cancels the diagonal and proves both inequalities for every admitted e and s ⊆ u. Necessity for full subsets appears only in `massless_recovery`, where μ vanishes everywhere and the right side is the original TreeEvent criterion.
- `corners_exact` ranges over both Boolean signs independently. `universal_lower` transports the sufficient loss bound to each actual error. `feasible_convex` fixes the tree and mask before taking blends. `feasible_sound` returns nonnegative radii, the pair criteria and coordinate caps for all admitted errors. Use ε ≥ 0 when invoking the physical certificate. `tilted_square` treats a zero weight vector separately. Inactive slots contribute exact zero.
- The binary64 model uses bounded integer fields and a rational interpretation. `cartesian_exact`, `cross_exact`, `compare_exact` and `subset_exact` relate rational computations to the actual real observables. The last theorem sums half a cross per ordered off-diagonal entry. These results do not certify a byte parser, floating-point export or external conversion.

## Witness review

All identifiers here belong to `PhysCompress.MassiveExamples`. They use the common event, box, reconstruction and invariant definitions.

| Requirement | Checked result and interpretation |
|---|---|
| A, B | `physical_mixed` gives μ₀=1, μ₁=0, px₀=1 and future causality for all four identities. |
| C | `nontrivial_shell` changes px in an admitted reconstruction and proves the new square is 1. |
| D | `cancellation` uses nonzero root and shared-edge errors of 0.1 each. The angular separation changes from 1 to 1.002. |
| E, J | `one_percent` covers every distinct ordered pair. `every_subset` covers all 16 subsets and every admissible reconstruction. The admitted nontrivial witness prevents an empty box. |
| F | `excessive` exhibits existence of an admitted violation after increasing the branch radii at the same tolerance. |
| G | `attained` gives both global witnesses for identities 0 and 1. |
| H | `noncorner` uses coincident unit shells and energy radii log 2 and log 4. Equal shifts −log 2 attain 2, with the second shift strictly interior. All four corners are strictly larger. |
| I | `shared_masses` gives three coincident identities, positive massive–massive and massive–massless crosses and explicit independent energy dependence. `MassiveTree.shared_null` handles two null identities. |
| K | `spread_coordinates` and `pair_not_subset` give three unit shells initially at rest. Each pair starts at 4 and gains 0.04 or 0.0389. The event starts at 9 and gains 0.1178, exceeding 0.09. The counterexample concerns a concrete admissible reconstruction. |
| L | `independent_rejected` checks the correlated criterion at 1% and a strict upper violation for the independent box using the actual root-to-vertex radii. |

The scope ends with the mathematical model and [proposed format](MASSIVE_CODEC_SPECIFICATION.md). A production implementation, external-data policy validation and measured compression performance remain future work.
