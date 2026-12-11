# M7.2 proof dependencies

The table gives the direct mathematical dependencies. The [statement export](M7_2_THEOREM_STATEMENTS.txt) contains the complete elaborated declarations and definition bodies. Each theorem has an individual kernel dependency report in the [build log](M7_2_BUILD.log). Only `propext`, `Classical.choice`, and `Quot.sound` are permitted. Generated declarations can have a strict subset of those dependencies.

| Declaration in `PhysCompress` | Direct proof ingredients |
| --- | --- |
| `square_interval_bounds` | Triangle inequalities for `d+e` and `(d+e)-e`, then monotonicity of squaring on nonnegative arguments. |
| `square_interval_min` | Cancellation when `|d|≤h`, otherwise the nearest signed endpoint. |
| `square_interval_max` | Split by sign of `d`, with `±h` as the witness. |
| `interval_difference` | Absolute triangle inequality and the explicit clipped first error. |
| `square_extrema_dominance` | Split at `h=|d|` and use square nonnegativity. |
| `unchanged_admissible` | Zero absolute values and the three radius hypotheses. |
| `reconstruct_null_unchanged` | Zero offsets and `exp 0 = 1`. |
| `reconstruct_physical` | `momentum_futureCausal`, `mass_shell`, and the positive reconstructed chart coordinate. |
| `reference_angular_formula` | Zero angular offsets and `sq_abs`. |
| `angular_bounds` | `square_interval_bounds` and the difference triangle bound independently on both axes. |
| `angular_attainment` | Both scalar attainments and the converse of `interval_difference`, at the supplied energies. |
| `angular_dominance` | The sum of two applications of `square_extrema_dominance`. |
| `angular_order` | Nonnegative squares and `angular_bounds` at the unchanged point. |
| `null_pair_formula` | Baseline `massless_pair_identity` and `Real.exp_add`. |
| `null_reference_formula` | The physical pair formula at unchanged perturbations. |
| `null_bounds` | `null_pair_formula`, monotone exponential, `angular_bounds`, and multiplication of nonnegative factors. |
| `null_attainment` | `angular_attainment` at the energy corners followed by `null_pair_formula`. |
| `exp_weighted_dominance` | `Real.add_one_le_exp`, exponential monotonicity, and a sum of nonnegative products. |
| `null_error_dominance` | `angular_dominance`, `angular_order`, `exp_weighted_dominance`, and positive chart factors. |
| `null_robust_iff` | Maximum attainment in the forward direction, and both bounds with dominance in the reverse direction. |
| `null_zero_reference_iff` | `null_robust_iff`, positive exponential, nonnegative squared summands and radii. |
| `extend_pair_perturbation` | Distinct indices and `unchanged_admissible` outside the selected pair. |
| `null_pair_bound_iff_gram` | Absolute value of a product and cancellation of the positive factor two. |
| `event_robust_iff` | Local extension, the new pair equivalence, exact zero shells and the existing `massless_pair_constraints_iff`. |
| `exp_curve_difference` | `Real.exp_neg`, positivity of exponentials and clearing denominators. |
| `exp_curve_increasing_step`, `exp_curve_decreasing_step` | Exact curve difference and the sign comparison on its factors. |
| `exp_curve_endpoint` | The sign at the left comparison determines which endpoint bounds the interior value. |
| `clipped_stationary_minimum` | `exp_log`, the balance identity, clipping bounds and the two signed comparison theorems. |
| `exp_argmin_spec` | Clipped stationary minimum and the monotone one-coefficient branches. |
| `massive_pair_formula` | Baseline `massive_pair_identity`, exponential addition and subtraction and nonzero denominator clearing. |
| `massive_angular_monotone` | Nonnegative coefficient multiplying the squared angular distance. |
| `massive_energy_curve_left`, `massive_energy_curve_bottom` | Exponential addition and ring normalization. |
| `massive_corner_dominates` | Apply `exp_curve_endpoint` successively to each coordinate. |
| `massive_corner_maximum` | Corner dominance and selection of the maximum of the four values. |
| `massive_lower_boundary_dominates` | Equal downward shift, unchanged energy differences and monotone exponential. |
| `massive_boundary_minimum` | Boundary reduction plus `exp_argmin_spec` on each boundary. |
| `massive_physical_extrema` | Physical formula, angular monotonicity and attainment, and the exact energy rectangle extrema. |

The witness theorems have prefix `PhysCompress.ExtremaWitnesses.`.

| Declaration | Direct proof ingredients |
| --- | --- |
| `witness_log_two_pos`, `witness_exp_two`, `witness_log_four_eq`, `witness_exp_four` | Real logarithm positivity, multiplication and inverse exponential identities on positive rationals. |
| `probe_valid`, `probe_shifts`, `axial_massive_valid` | Direct evaluations of the admissibility and validity predicates. |
| `probe_exact_values`, `probe_exact_attainment` | Exact massless formulas at the reference and explicit signed perturbations. |
| `probe_accepted_and_rejected`, `all_positive_radii` | Production robustness equivalence and exact rational comparison. |
| `exact_collinearity`, `collinear_positive_angular_fails` | Production zero-reference characterization. |
| `near_collinear_massive` | Production massive formula and direct chart and Minkowski evaluations. |
| `axial_massive_formula` | Production massive formula with the forced zero angular offsets. |
| `massive_noncorner_minimum` | Production physical extrema, an admissible boundary-interior perturbation, and `exp(t)+exp(-t)≥2`. |
| `massive_corners_strictly_above_minimum`, `massive_loose_strict_gap` | Exact evaluation of the four corner values. |
| `scalar_boundary_witnesses` | Scalar attainment with zero radius, overlap, and zero center. |
| `probe_event_robust` | Production event equivalence on two actual finite indices. |
