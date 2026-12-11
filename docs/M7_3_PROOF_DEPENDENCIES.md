# M7.3 proof dependencies

The [Lean export](M7_3_THEOREM_STATEMENTS.txt) gives the complete elaborated statements and relevant definition bodies. The [fresh Lake log](M7_3_BUILD.log) gives the transitive kernel dependencies for every project theorem, including generated auxiliaries. The environment audit accepts only `propext`, `Classical.choice`, and `Quot.sound`.

| Lean identifiers in `PhysCompress` | Direct proof dependencies |
| --- | --- |
| `blend_const`, `PreservesBlend.add`, `PreservesBlend.mul_const`, `PreservesBlend.exp_convex` | Affine combinations and Mathlib `convexOn_exp`. |
| `exp_sum_pos`, `finite_log_sum_exp_convex` | Positive weighted term, nonnegative sum, exact normalization, convexity of exp, strict exponential monotonicity. |
| `allocate_valid`, `allocate_reference`, `pairQ_eq_angularUpper`, `blend_coordinate` | Exponential positivity, baseline `reference_angular_formula`, direct angular expansion and coordinate evaluation. |
| `axis_exp_sum`, `axis_square_exp_sum`, `angular_exp_sum` | Explicit three factors, product sum distributivity, exponential addition and two-axis enumeration. |
| `angular_weight_nonneg`, `angular_weight_positive`, `angular_rate_affine`, `pairQ_pos` | Nonnegative absolute differences, unit coefficients, finite index cases and positive exponential summands. |
| `pairQ_log_convex`, `pairF_convex` | Exact finite angular exponential sum, finite log-sum-exp convexity, projected exp and constant shift. |
| `pairF_criterion`, `pairF_robust` | Positive reference and angular factors, `Real.log_mul`, `Real.log_exp`, monotonicity, baseline `null_robust_iff`. |
| `separation_pos_iff`, `log_feasible_convex`, `log_feasible_closed` | Squares, pair convexity and continuity, affine coordinate caps. |
| `log_feasible_physical` | `pairF_criterion`, allocated chart validity and baseline `event_robust_iff`. |
| `allocated_criterion_mono`, `log_feasible_downward`, `pairF_continuous` | Monotonicity of nonnegative angle factors and exp, criterion equivalence and continuity of log away from zero. |
| `uniform_pair_limit`, `uniform_pair_eventually_strict`, `log_strict_feasible` | `Real.tendsto_exp_atBot`, polynomial continuity at zero, strict reference slack and finite eventual intersections. |
| `log_objective_continuous`, `log_superlevel_compact`, `log_global_maximizer` | Finite sum continuity, sum with one coordinate erased, closed subsets of compact order intervals and the extreme-value theorem. |
| `log_two_positive`, `modelBit_formula`, `modelBudget_formula`, `budget_order_iff`, `continuous_optimum_iff` | Positive log 2, log division and exp identities, finite sum distributivity and strict positive-denominator scaling. |
| `modelBit_nonneg`, `roundedBits_interval`, `integerLogs_modelBit`, `rounded_logs_le` | Log scale caps, the integer-ceiling bounds, nonnegative ceiling conversion, exact inverse cost equation. |
| `rounding_preserves`, `integer_budget_eq`, `rounding_strict_error` | Downward closure and physical equivalence, natural-sum coercion, strict finite sum of per-coordinate errors. |
| `integer_optimum_exists`, `rounding_vs_integer_optimum` | Least attainable natural cost via `Nat.find`, feasible ceiling vector, objective equivalence and total rounding error. |
| `massive_coeff_signs`, `mixed_upper_angular`, `mixed_reference_physical`, `mixed_corner_positive` | Positive nominal energies, nonnegative squared masses, `pairQ_eq_angularUpper`, baseline `massive_pair_formula`, and positive exponential angular term. |
| `mixed_log_iff_corner`, `mixed_corner_log_convex`, `mixed_corners_exact` | Positive values, log monotonicity, finite log-sum-exp with two appended ratio terms, and the exact four-value maximum definition. |
| `mixed_lower_convex`, `mixed_domain_convex`, `mixed_improved_convex`, `mixed_objective_concave` | Nonnegative combinations of projected exponentials, affine energy term, convex intersections, concavity of log. |
| `square_angular_loss`, `mixed_angular_loss_bound`, `lower_massive_energy_estimate`, `mixed_lower_guarantee` | Nearest displacement bound, actual angular extrema, exponential tangent inequalities and absolute energy-difference bound. |
| `mixed_old_implies_improved` | Each corner exponential bounded by `exp R`, positive angular quadratic remainder, `exp R ≥ 1+R`, and the mass-coefficient triangle bound. |
| `mixed_upper_physical_iff`, `mixed_improved_physical` | Exact corner test and both directions of baseline massive maximum attainment, combined with the sufficient lower guarantee. |

Theorems in `PhysCompress.ConvexityWitnesses` instantiate the same definitions and theorems. The three-particle acceptance, rejection, and midpoint use the exact pair and event certificates and convexity. The zero-distance witness uses the baseline zero-reference characterization. The rounding witness uses the production ceiling and physical rounding theorem. The massive witness evaluates the four corner expressions and old bound using exact `exp(log rational)` identities, then proves strict inclusion using `mixed_old_implies_improved`.
