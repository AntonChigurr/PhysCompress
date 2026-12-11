# Proof dependencies

The table identifies project and mathematical dependencies used by each proof. The [elaborated declaration export](THEOREM_STATEMENTS.txt) records implicit parameters, elaborated types and definition bodies. The [Lake log](M7_1_A_BUILD.log) contains the authoritative transitive kernel axiom set for every theorem. Each row in this inventory has the same three dependencies in that audit, `propext`, `Classical.choice` and `Quot.sound`.

## Baseline and central addition

Identifiers in this table have prefix `PhysCompress.`.

| Theorem | Direct proof ingredients |
| --- | --- |
| `minkowski_signature` | `minkowski`, ring normalization. |
| `lightCone_coordinates` | `momentum`, coordinate projections, ring normalization. |
| `mass_shell` | `minkowski`, `momentum`, clearing the nonzero denominator, ring normalization. |
| `massless_shell` | `mass_shell` when `q ≠ 0`, direct simplification at zero. |
| `exact_mass_preservation` | Two applications of `mass_shell` with a shared mass parameter. |
| `momentum_futureCausal` | `mass_shell` and nonnegativity of squares, sums, products and quotients. |
| `lightCone_inverse` | `minkowski_signature`, `div_eq_iff`, clearing denominators and reconstruction coordinate by coordinate. |
| `future_shell_parametrization` | `minkowski_signature`, `lightCone_inverse`, square nonnegativity and the sign split on `E+pz`. |
| `boundaryRay_future_massless` | `minkowski`, `boundaryRay`, `FutureCausal` and ring normalization. |
| `minkowski_nonneg` | `minkowski_signature`, the sum of the three squared spatial minors, `mul_le_mul` and order arithmetic. |
| `massive_pair_identity` | `momentum`, `minkowski`, clearing the two nonzero denominators and ring normalization. |
| `massless_pair_identity` | `massless`, `momentum`, `minkowski`, zero numerator simplification and ring normalization. |
| `invariantMassSq_gram` | `totalMomentum`, `invariantMassSq`, `gram`, `Finset.sum_product`, sum distributivity and commutativity. |
| `gram_nonneg` | `minkowski_nonneg` and `Finset.mem_product`. |
| `invariantMassSq_expansion` | `invariantMassSq_gram`, `Finset.sum_filter`, `Finset.sum_product`, `Finset.sum_eq_single`, and the complementary filter sum. |
| `invariantMassSq_pair` | `invariantMassSq_gram`, `Finset.sum_product`, `Finset.sum_insert` and ring normalization of the symmetric cross terms. |
| `finite_sum_mixed` | `Finset.abs_sum_le_sum_abs`, `Finset.sum_le_sum` and finite sum distributivity. |
| `relative_error_all_subsets` | `invariantMassSq_gram`, `finite_sum_mixed` with zero allowances, and product membership. |
| `massless_pair_constraints_necessary` | `invariantMassSq_pair`, shell cancellation, `abs_mul` and cancellation of two by order arithmetic. |
| `massless_pair_constraints_iff` | `relative_error_all_subsets`, `massless_pair_constraints_necessary` and zero diagonal terms. |
| `mixed_error_certificate` | `invariantMassSq_expansion`, `finite_sum_mixed`, `Finset.sum_congr`, `Finset.sum_nonneg`, and `Finset.sum_le_sum_of_subset_of_nonneg`. |
| `massive_cross_constraints_sufficient` | `mixed_error_certificate` with zero allowances and zero budget. |

## Witnesses

Identifiers below have prefix `PhysCompress.NonVacuity.`. Each row links a concrete proposition to the actual production definitions or certificates used to prove it. Rational evaluations use `norm_num`, comparisons use checked order reasoning, and finite cases use `fin_cases` or explicit finite-sum evaluation.

| Theorem | Direct proof ingredients | Status |
| --- | --- | --- |
| `event_physical` | Three index cases, `event`, `FutureCausal`, `minkowski`. | PASS |
| `original_distinct` | All index pairs, coordinate constructor injectivity. | PASS |
| `original_cross_positive` | Distinct index pairs, `event` and `minkowski`. | PASS |
| `accepted_event_differs` | Project index zero and its energy. | PASS |
| `accepted_pairwise` | Enumerate distinct ordered pairs using `minkowski`. | PASS |
| `accepted_all_subsets` | `massless_pair_constraints_iff`, `event_physical` and `accepted_pairwise`. | PASS |
| `rejected_pairwise` | Direct Gram evaluation for indices zero and one. | PASS |
| `rejected_subset` | `invariantMassSq_pair` at indices zero and one. | PASS |
| `collinear_physical` | Both indices, `boundaryRay`, `FutureCausal`, `minkowski`. | PASS |
| `collinear_zero_cross` | All index pairs, `boundaryRay` and `minkowski`. | PASS |
| `collinear_changed` | Energy projection and explicit strict energy comparisons. | PASS |
| `collinear_zero_tolerance` | `relative_error_all_subsets`, `collinear_zero_cross`, subtract-to-equality. | PASS |
| `massive_coordinates` | Direct rational normalization of `momentum`. | PASS |
| `massive_shells` | `mass_shell` for each rational chart momentum. | PASS |
| `massive_identity_values` | `massive_pair_identity` before and after changing the first momentum. | PASS |
| `naive_individual_shells` | Both explicit events, `FutureCausal`, `minkowski`. | PASS |
| `naive_pair_values` | `invariantMassSq_pair` and distinct index enumeration. | PASS |
| `naive_every_pair` | `naive_pair_values` and exact rational comparison. | PASS |
| `naive_cross_exceeds` | Direct ordered Gram entry comparison at the stated tolerance. | PASS |
| `naive_triple_values` | `invariantMassSq`, `totalMomentum`, `Fin.sum_univ_succ`, `minkowski`. | PASS |
| `naive_triple_rejected` | `naive_triple_values` and exact rational comparison. | PASS |
| `ordered_allowances` | `allowance` evaluated on all six ordered pairs using `gram`. | PASS |
| `ordered_budget` | `crossPairs`, filter and product sum expansion, explicit finite sums. | PASS |
| `mixed_accepts` | `mixed_error_certificate`, `event_physical`, `ordered_budget` and maximum bounds. | PASS |
| `mixed_triple_error` | Direct invariant mass from summed momenta before and after. | PASS |
| `mixed_zero_budget_fails` | `mixed_triple_error` and direct evaluation of the reference total. | PASS |
| `missing_shell_fails` | Empty singleton cross set and direct singleton Minkowski square. | PASS |
| `signed_budget_counterexample` | Ordered entry enumeration, product sum, and `invariantMassSq_pair` on the violating subset. | PASS |
| `negative_diagonal_fails` | Direct singleton evaluation for an unchanged spacelike vector. | PASS |
| `negative_tolerance_fails` | Direct singleton evaluation for unchanged unit mass. | PASS |
| `massive_chart_physical` | Three applications of `momentum_futureCausal`. | PASS |
| `empty_subset` | Four empty coordinate sums and `minkowski`. | PASS |
| `singleton_massless` | Four singleton coordinate sums and `event_physical`. | PASS |
| `chart_boundaries` | `boundaryRay_future_massless`, energy projection, and `massive_coordinates`. | PASS |
| `chart_inverse_example` | `lightCone_inverse` instantiated on an explicit rational vector. | PASS |
| `zero_chart_nonzero_mass_fails` | Direct evaluation of `momentum` and `minkowski` at `q=0,m=1`. | PASS |

## Verification procedure

The root module publicly imports `Audit`, which publicly imports `NonVacuity`, which imports both production modules transitively. The default Lake library builds this chain. The fresh local run moved only PhysCompress's ignored project build directory aside, kept the pinned dependency cache, and compiled all five project modules.

`scripts/verify.sh` runs Lake with Bash `pipefail`, captures both output streams, and calls `scripts/audit.py` after Lake exits successfully. The Python report checks all tracked and non-ignored untracked Lean files, compares the baseline declaration inventory with the current one, requires exact coverage by the `#print axioms` directives and emitted kernel reports, and rejects unexpected axioms and forbidden source tokens. The script's declaration matcher covers the simple one-namespace declaration style used in every current source file. The audit was also checked against the actual imports, declarations, and proof bodies. The script result supplies evidence about coverage and source hygiene. The semantic PASS decisions come from reviewing hypotheses and proofs and checking witnesses in Lean.

The optional export uses Lean `#print` and `#check @identifier` with `pp.all` enabled and proof rendering disabled. It includes the definition bodies and elaborated types while the source exports retain every proof body. Git provides the original snapshot from the specified commit. The current snapshot comes directly from the sources used by Lake. Neither reporting script is a Lean proof oracle.
