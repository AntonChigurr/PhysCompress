# PhysCompress theorem registry

## E2.3.4 sensitivity and affine coding

The 391 accepted results plus eight additions give 399 named theorems. All new names are in PhysCompress. See the [proof mapping](E2_3_4_SEMANTIC_AUDIT.md).

| Module | Count | Theorems |
|---|---:|---|
| [AffineSensitivity](../PhysCompress/AffineSensitivity.lean) | 8 | `log_left_sensitivity`, `log_right_sensitivity`, `slope_sensitivity`, `affine_difference`, `within_cluster_error`, `across_cluster_error`, `independent_difference_image`, `portfolio_bound` |

## E2.3.1 massive and mixed correlated events

The 331 baseline theorems and 60 additions give 391 named results. Names below are relative to `PhysCompress` for the chart, `PhysCompress.RationalModel` for rationals, `PhysCompress.MassiveExamples` for witnesses and `PhysCompress.MassiveTree` otherwise.

[Theory](E2_3_1_THEORY.md) · [Elaborated statements](E2_3_1_THEOREM_STATEMENTS.txt) · [Semantic audit](E2_3_1_SEMANTIC_AUDIT.md) · [Dependencies](E2_3_1_PROOF_DEPENDENCIES.md) · [Build](E2_3_1_BUILD.log)

| Module | Count | Theorems |
|---|---:|---|
| [MassSquaredGeometry](../PhysCompress/MassSquaredGeometry.lean) | 8 | `mu_agrees`, `mu_null`, `mu_shell`, `mu_energy`, `mu_future`, `mu_inverse`, `mu_boundary`, `mu_cross` |
| [MassiveTreeGeometry](../PhysCompress/MassiveTreeGeometry.lean) | 8 | `mass_eq`, `source_shell`, `cross_nonneg`, `pair_total`, `restored_shell`, `pair_simulation`, `forward_simulation`, `backward_simulation` |
| [MassiveTreeExtrema](../PhysCompress/MassiveTreeExtrema.lean) | 6 | `reference`, `upper_formula`, `lower_formula`, `extrema`, `robust_iff`, `zero_iff` |
| [MassiveTreeCertificate](../PhysCompress/MassiveTreeCertificate.lean) | 3 | `unordered_expansion`, `subset_bound`, `massless_recovery` |
| [MassiveTreeLoss](../PhysCompress/MassiveTreeLoss.lean) | 5 | `signs`, `loss_sufficient`, `universal_lower`, `corners_exact`, `sufficient` |
| [MassiveTreeConvexity](../PhysCompress/MassiveTreeConvexity.lean) | 9 | `tilted_square`, `energy_affine`, `angular_convex`, `corner_convex`, `path_convex`, `loss_convex`, `feasible_convex`, `feasible_sound`, `exact_coordinate` |
| [MassiveSharedDirections](../PhysCompress/MassiveSharedDirections.lean) | 5 | `equal_angles`, `zero_cross`, `shared_positive`, `shared_group`, `shared_null` |
| [MassiveRationalSemantics](../PhysCompress/MassiveRationalSemantics.lean) | 4 | `cartesian_exact`, `cross_exact`, `compare_exact`, `subset_exact` |
| [MassiveTreeWitnesses](../PhysCompress/MassiveTreeWitnesses.lean) | 12 | `physical_mixed`, `nontrivial_shell`, `cancellation`, `shared_masses`, `one_percent`, `every_subset`, `attained`, `excessive`, `independent_rejected`, `noncorner`, `spread_coordinates`, `pair_not_subset` |

## E2.1 correlated geometry

The 60 named declarations are verified in the pinned build. The main physical statement is `PhysCompress.TreeEvent.event_robust_iff`, the exact coordinate image is `PhysCompress.RootedTree.coordinate_image`, and the fixed-tree convexity result is `PhysCompress.TreeEvent.fixedTreeFeasible_convex`. [Complete statements and axioms](E2_1_THEOREM_STATEMENTS.txt) · [Semantic audit](E2_1_SEMANTIC_AUDIT.md) · [Direct dependencies](E2_1_PROOF_DEPENDENCIES.txt)

## M7.4 global optimality and sparse certificates

The [elaborated export](M7_4_THEOREM_STATEMENTS.txt), [semantic audit](M7_4_SEMANTIC_AUDIT.md), [dependency inventory](M7_4_PROOF_DEPENDENCIES.md), and [build log](M7_4_BUILD.log) give exact statements and results. Identifiers below are in `PhysCompress`.

| Verified identifiers | Result |
| --- | --- |
| `finite_log_sum_exp_strict_convex`, `pairF_directional_strict` | Affine exponent differences among positive terms give strict convexity. A physical pair is strict when a local coordinate changes. |
| `exists_unique_log_maximizer`, `exists_unique_physical_maximizer`, `exists_unique_model_bit_allocation` | A unique optimizer exists under positive tolerance and separation, with physical equivalence for positive nominal energies and unique model bits for positive scales. |
| `pair_directional_derivative`, `pair_gradient_local`, `pair_gradient_unrelated`, `pair_supporting` | The analytical gradient gives the derivative on every affine line and the supporting inequality. |
| `kkt_necessary`, `kkt_sufficient`, `strong_duality` | Slater multiplier existence, global optimality from KKT, and an attained extended-real dual minimum equal to the primal value. |
| `certified_objective_gap`, `certified_model_gap`, `certified_rounding_gap` | The coordinate box and arbitrary nonnegative pair multipliers certify objective and model-bit gaps, including the rounded integer cost. |
| `conic_caratheodory_finite`, `sparse_kkt_certificate` | At most `3 * card ι` positive weights across active pair and cap rows. The same unique optimizer and value solve the supported problem. |
| `geometric_screen`, `geometric_distance_threshold`, `screened_feasible_eq`, `worst_case_pair_irredundancy` | Sound cap screening and equivalent sufficient distance threshold, together with adversarial allocations for any selected pair. |

## M7.3 exact convex reformulation

The declarations below are in `PhysCompress` unless otherwise specified. The [elaborated export](M7_3_THEOREM_STATEMENTS.txt) gives the exact assumptions and conclusions. The [semantic audit](M7_3_SEMANTIC_AUDIT.md), [dependency inventory](M7_3_PROOF_DEPENDENCIES.md), and [build and kernel log](M7_3_BUILD.log) record verification.

| Verified identifiers | Statement summary and domain |
| --- | --- |
| `logRadiusEquiv`, `finite_log_sum_exp_convex` | Coordinatewise exponential is a bijection onto strictly positive radii. A finite affine exponential sum with nonnegative weights and at least one positive weight has a convex logarithm. |
| `pairQ_pos`, `angular_exp_sum`, `pairF_convex`, `pairF_criterion`, `pairF_robust` | Exact positive angular expansion and convex pair constraint. Positive separation and threshold justify the log equivalence. Positive nominal energies justify the physical equivalence. |
| `log_feasible_convex`, `log_feasible_physical` | Convex cap-and-pair feasible set. For finite separated events with positive nominal energies and positive log thresholds, membership is equivalent to the caps and universal physical robustness. |
| `log_strict_feasible`, `log_superlevel_compact`, `log_global_maximizer` | Strict feasibility at positive tolerance and finite caps, and attainment of the sum optimum on a compact restricted superlevel. |
| `modelBudget_formula`, `continuous_optimum_iff`, `rounding_preserves`, `rounding_vs_integer_optimum` | Fixed positive scales, caps at most their logarithms, and exact continuous model-cost equivalence. Rounding preserves the physical guarantee and is within strictly (3n) model bits of integer optimality when (n>0). |
| `mixed_corner_log_convex`, `mixed_upper_physical_iff`, `mixed_lower_guarantee`, `mixed_improved_convex`, `mixed_objective_concave` | Mixed positive energy radii and logarithmic angular radii. Exact convex upper criterion for positive nominal energies and reference threshold, with a convex sufficient lower criterion and concave objective. |
| `mixed_old_implies_improved`, `ConvexityWitnesses.massive_strict_inclusion` | Old-model inclusion and a strict example at tolerance (1/20). |

## M7.2 exact extrema and universal robustness

The central declarations are in the `PhysCompress` namespace. The [elaborated export](M7_2_THEOREM_STATEMENTS.txt) gives their exact statements and assumptions. The [dependency inventory](M7_2_PROOF_DEPENDENCIES.md) includes the supporting and witness theorems. The [semantic audit](M7_2_SEMANTIC_AUDIT.md) and [kernel reports](M7_2_BUILD.log) record independent admissibility, proof structure, and verification status.

| Verified identifiers | Result |
| --- | --- |
| `square_interval_bounds`, `square_interval_min`, `square_interval_max`, `interval_difference` | Exact scalar endpoints and full difference interval with attainment. |
| `angular_bounds`, `angular_attainment`, `angular_dominance`, `angular_order` | Exact angular endpoints at any admissible energy coordinates, with order and dominance. |
| `null_bounds`, `null_attainment`, `null_error_dominance` | Both exact physical massless pair endpoints and upward-error dominance. |
| `null_robust_iff`, `null_zero_reference_iff` | Exact relative robustness criterion and zero-reference characterization. |
| `extend_pair_perturbation`, `event_robust_iff` | Local-to-global extension and universal massless subset certificate. |
| `clipped_stationary_minimum`, `exp_argmin_spec` | Exact closed-interval energy minimum including zero coefficients. |
| `massive_corner_maximum`, `massive_boundary_minimum`, `massive_physical_extrema` | Exact massive energy and physical extrema, including actual attainments. |

M7.1-A semantically re-audited all 21 baseline declarations. [Semantic decisions](SEMANTIC_AUDIT.md), [elaborated Lean statements](THEOREM_STATEMENTS.txt), [proof dependencies and witness statuses](PROOF_DEPENDENCIES.md), and the [fresh build log](M7_1_A_BUILD.log) record the audit.

## M7.1-A addition

`PhysCompress.massless_pair_constraints_iff` is verified. It states that, given zero individual Gram diagonals for both events, the distinct-pair relative Gram criterion is equivalent to the relative squared-invariant-mass guarantee over every finite subset of the event. The statement below is the new certificate declaration.

```lean
theorem massless_pair_constraints_iff [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε : ℝ)
    (hp : ∀ i ∈ u, minkowski (p i) (p i) = 0)
    (hp' : ∀ i ∈ u, minkowski (p' i) (p' i) = 0) :
    (∀ i ∈ u, ∀ j ∈ u, i ≠ j →
      |minkowski (p' i) (p' j) - minkowski (p i) (p j)| ≤ ε * minkowski (p i) (p j)) ↔
    (∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p)
```

The proof uses `relative_error_all_subsets` and `massless_pair_constraints_necessary`. Kernel dependencies are `propext`, `Classical.choice` and `Quot.sound`. The 36 new witness theorems are part of the default build and individually listed in the linked witness status table.

## Baseline declarations

The statements below reproduce the Lean declarations. Each identifier is qualified by `PhysCompress`. In the certificate module, `ι` and `κ` are implicit universe-polymorphic index types. The binders and premises give the assumptions. Proof dependencies describe the direct proof ingredients. Kernel axiom lists are transitive and come from the build audit.

## `PhysCompress.minkowski_signature`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem minkowski_signature (p : FourMomentum) :
    minkowski p p = p.e ^ 2 - p.px ^ 2 - p.py ^ 2 - p.pz ^ 2
```

**Proof dependencies** Definition of `minkowski` and ring normalization.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.lightCone_coordinates`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem lightCone_coordinates (q x y m : ℝ) :
    (momentum q x y m).e + (momentum q x y m).pz = q ∧
    (momentum q x y m).e - (momentum q x y m).pz =
      q * (x ^ 2 + y ^ 2) + m ^ 2 / q ∧
    (momentum q x y m).px = q * x ∧ (momentum q x y m).py = q * y
```

**Proof dependencies** Definition of `momentum` and ring normalization.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.mass_shell`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem mass_shell (q x y m : ℝ) (hq : q ≠ 0) :
    minkowski (momentum q x y m) (momentum q x y m) = m ^ 2
```

**Proof dependencies** Definitions of `minkowski` and `momentum`, denominator clearing and ring normalization.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.massless_shell`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem massless_shell (q x y : ℝ) : minkowski (massless q x y) (massless q x y) = 0
```

**Proof dependencies** `mass_shell` and direct simplification at `q = 0`.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.exact_mass_preservation`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem exact_mass_preservation (q x y q' x' y' m : ℝ) (hq : q ≠ 0) (hq' : q' ≠ 0) :
    minkowski (momentum q' x' y' m) (momentum q' x' y' m) =
      minkowski (momentum q x y m) (momentum q x y m)
```

**Proof dependencies** `mass_shell` for both sets of chart coordinates.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.momentum_futureCausal`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem momentum_futureCausal (q x y m : ℝ) (hq : 0 < q) :
    FutureCausal (momentum q x y m)
```

**Proof dependencies** `mass_shell` and nonnegativity of squares, products and quotients.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.lightCone_inverse`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem lightCone_inverse (p : FourMomentum) (m : ℝ)
    (hq : p.e + p.pz ≠ 0) (hs : minkowski p p = m ^ 2) :
    momentum (p.e + p.pz) (p.px / (p.e + p.pz)) (p.py / (p.e + p.pz)) m = p
```

**Proof dependencies** `minkowski_signature`, `div_eq_iff`, denominator clearing and coordinate equality.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.future_shell_parametrization`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem future_shell_parametrization (p : FourMomentum) (m : ℝ)
    (he : 0 ≤ p.e) (hs : minkowski p p = m ^ 2) :
    (0 < p.e + p.pz ∧
      p = momentum (p.e + p.pz) (p.px / (p.e + p.pz)) (p.py / (p.e + p.pz)) m) ∨
    (m = 0 ∧ p = boundaryRay p.e)
```

**Proof dependencies** `minkowski_signature`, `lightCone_inverse` and nonnegativity of squares.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.boundaryRay_future_massless`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem boundaryRay_future_massless (e : ℝ) (he : 0 ≤ e) :
    FutureCausal (boundaryRay e) ∧ minkowski (boundaryRay e) (boundaryRay e) = 0
```

**Proof dependencies** Definitions of `boundaryRay`, `FutureCausal` and `minkowski`, with ring normalization.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.minkowski_nonneg`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem minkowski_nonneg (p r : FourMomentum) (hp : FutureCausal p) (hr : FutureCausal r) :
    0 ≤ minkowski p r
```

**Proof dependencies** `minkowski_signature`, the three squared spatial minors for Cauchy–Schwarz, and `mul_le_mul`.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.massive_pair_identity`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem massive_pair_identity (qi qj xi xj yi yj mi mj : ℝ)
    (hi : qi ≠ 0) (hj : qj ≠ 0) :
    2 * minkowski (momentum qi xi yi mi) (momentum qj xj yj mj) =
      qi * qj * ((xi - xj) ^ 2 + (yi - yj) ^ 2) +
        (qj / qi) * mi ^ 2 + (qi / qj) * mj ^ 2
```

**Proof dependencies** Definitions of `minkowski` and `momentum`, denominator clearing and ring normalization.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.massless_pair_identity`

**Status** Verified by Lake.

**Source** [`Geometry.lean`](../PhysCompress/Geometry.lean).

```lean
theorem massless_pair_identity (qi qj xi xj yi yj : ℝ) :
    2 * minkowski (massless qi xi yi) (massless qj xj yj) =
      qi * qj * ((xi - xj) ^ 2 + (yi - yj) ^ 2)
```

**Proof dependencies** Definitions of `massless`, `momentum` and `minkowski`, with ring normalization.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.invariantMassSq_gram`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem invariantMassSq_gram (s : Finset ι) (p : ι → FourMomentum) :
    invariantMassSq s p = ∑ ij ∈ s ×ˢ s, gram p ij
```

**Proof dependencies** `Finset.sum_product`, `Finset.sum_sub_distrib`, `Finset.mul_sum` and commutativity of multiplication.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.gram_nonneg`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem gram_nonneg (u : Finset ι) (p : ι → FourMomentum)
    (hp : ∀ i ∈ u, FutureCausal (p i)) (ij : ι × ι) (hij : ij ∈ u ×ˢ u) :
    0 ≤ gram p ij
```

**Proof dependencies** `minkowski_nonneg` and `Finset.mem_product`.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.invariantMassSq_expansion`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem invariantMassSq_expansion [DecidableEq ι] (s : Finset ι) (p : ι → FourMomentum) :
    invariantMassSq s p =
      (∑ i ∈ s, minkowski (p i) (p i)) + ∑ ij ∈ crossPairs s, gram p ij
```

**Proof dependencies** `invariantMassSq_gram`, `Finset.sum_filter`, `Finset.sum_product`, `Finset.sum_eq_single` and `Finset.sum_filter_add_sum_filter_not`.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.invariantMassSq_pair`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem invariantMassSq_pair [DecidableEq ι] (p : ι → FourMomentum)
    (i j : ι) (hij : i ≠ j) :
    invariantMassSq {i, j} p =
      minkowski (p i) (p i) + minkowski (p j) (p j) + 2 * minkowski (p i) (p j)
```

**Proof dependencies** `invariantMassSq_gram`, `Finset.sum_product`, `Finset.sum_insert` and ring normalization.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.finite_sum_mixed`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem finite_sum_mixed (t : Finset κ) (g g' a : κ → ℝ) (ε : ℝ)
    (h : ∀ k ∈ t, |g' k - g k| ≤ ε * g k + a k) :
    |(∑ k ∈ t, g' k) - ∑ k ∈ t, g k| ≤ ε * (∑ k ∈ t, g k) + ∑ k ∈ t, a k
```

**Proof dependencies** `Finset.abs_sum_le_sum_abs`, `Finset.sum_le_sum` and finite-sum distributivity.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.relative_error_all_subsets`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem relative_error_all_subsets (u : Finset ι) (p p' : ι → FourMomentum) (ε : ℝ)
    (h : ∀ i ∈ u, ∀ j ∈ u,
      |minkowski (p' i) (p' j) - minkowski (p i) (p j)| ≤ ε * minkowski (p i) (p j)) :
    ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p
```

**Proof dependencies** `invariantMassSq_gram`, `finite_sum_mixed` and `Finset.mem_product`.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.massless_pair_constraints_necessary`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem massless_pair_constraints_necessary [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε : ℝ)
    (hp : ∀ i ∈ u, minkowski (p i) (p i) = 0)
    (hp' : ∀ i ∈ u, minkowski (p' i) (p' i) = 0)
    (h : ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p) :
    ∀ i ∈ u, ∀ j ∈ u, i ≠ j →
      |minkowski (p' i) (p' j) - minkowski (p i) (p j)| ≤ ε * minkowski (p i) (p j)
```

**Proof dependencies** `invariantMassSq_pair` and `abs_mul`, with cancellation of the common factor two.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.mixed_error_certificate`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem mixed_error_certificate [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε B : ℝ) (a : ι × ι → ℝ)
    (hε : 0 ≤ ε)
    (hp : ∀ i ∈ u, FutureCausal (p i))
    (hshell : ∀ i ∈ u, minkowski (p' i) (p' i) = minkowski (p i) (p i))
    (ha : ∀ ij ∈ crossPairs u, 0 ≤ a ij)
    (hbudget : (∑ ij ∈ crossPairs u, a ij) ≤ B)
    (hcross : ∀ ij ∈ crossPairs u, |gram p' ij - gram p ij| ≤ ε * gram p ij + a ij) :
    ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p + B
```

**Proof dependencies** `invariantMassSq_expansion`, `finite_sum_mixed`, `Finset.sum_congr`, `Finset.sum_nonneg` and `Finset.sum_le_sum_of_subset_of_nonneg`.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## `PhysCompress.massive_cross_constraints_sufficient`

**Status** Verified by Lake.

**Source** [`Certificates.lean`](../PhysCompress/Certificates.lean).

```lean
theorem massive_cross_constraints_sufficient [DecidableEq ι] (u : Finset ι)
    (p p' : ι → FourMomentum) (ε : ℝ) (hε : 0 ≤ ε)
    (hp : ∀ i ∈ u, FutureCausal (p i))
    (hshell : ∀ i ∈ u, minkowski (p' i) (p' i) = minkowski (p i) (p i))
    (hcross : ∀ ij ∈ crossPairs u, |gram p' ij - gram p ij| ≤ ε * gram p ij) :
    ∀ s ⊆ u, |invariantMassSq s p' - invariantMassSq s p| ≤ ε * invariantMassSq s p
```

**Proof dependencies** `mixed_error_certificate` with zero allowances and global budget.

**Kernel axioms** `propext`, `Classical.choice`, `Quot.sound`.

## E3.2-B | PhysCompress.Signed

The [21 exact signatures](E3_2_B_THEOREM_STATEMENTS.txt) and [proof guide](E3_2_B_SIGNED_THEORY.md) cover expansion, shell, inverse, cross, delta, absolute, bounded, uniform, lower_le, relative, zero, zeroBudget, causal, fixed, fixedBound and reserve in SignedGeometry. SignedWitnesses adds two_mass, witness, cancellation, amplification and nontrivialMixed. All are included in the kernel and direct dependency audits. Total 425 named statements and 797 kernel reports.
