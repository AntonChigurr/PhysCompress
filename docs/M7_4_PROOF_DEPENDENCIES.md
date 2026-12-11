# M7.4 proof dependencies

The [elaborated declaration export](M7_4_THEOREM_STATEMENTS.txt) contains the exact types and definitions. The [build log](M7_4_BUILD.log) reports dependencies for each theorem constant individually, including generated declarations.

| Principal declaration in `PhysCompress` | Proof dependencies |
| --- | --- |
| `finite_log_sum_exp_strict`, `finite_log_sum_exp_strict_convex` | Positive finite sums, exponential normalization, strict convexity of exp, one strict weighted summand. |
| `pairQ_log_directional_strict`, `pairF_directional_strict` | M7.3 angular expansion, constant exponent at positive separation, squared angular-radius terms and convex exponential energy terms. |
| `pairF_comm`, `feasible_iff_constraints` | Absolute subtraction symmetry, finite ordered pair convention and cap inequalities. |
| `log_maximizer_unique`, `exists_unique_log_maximizer`, `exists_unique_model_minimizer` | Midpoint slack, finite continuity, coordinate bump, baseline existence and exact cost order. |
| `pair_directional_derivative`, `pair_gradient_local`, `pair_gradient_unrelated` | Derivatives of scalar affine lines, exp, squares and log at positive angular sum. Coordinate basis evaluation. |
| `pair_supporting`, `constraint_supporting` | Line convexity and the convex secant bound by the actual derivative. |
| `slater_multipliers` | Convex upper image, Mathlib point–open-set Hahn–Banach separation, basis decomposition, positive rays and strict feasibility. |
| `kkt_necessary` | Slater multipliers, derivative at a local maximum, feasibility and individual complementary products. |
| `kkt_sufficient`, `kkt_lagrangian_max` | Lagrangian supporting inequality, stationarity and complementary slackness. |
| `weak_duality`, `strong_duality` | Extended-real supremum bounds, KKT necessity and Lagrangian maximum equality. |
| `optimizer_box`, `certified_objective_gap` | Finite sum with one coordinate erased, cap bounds, Lagrangian support, interval maximization by coefficient sign. |
| `certified_model_gap`, `certified_rounding_gap` | Exact model-cost difference, preserved rounding feasibility, attained integer optimum and strict ceiling overhead. |
| `conic_caratheodory_finite` | Least natural support size, dimension bound on linear independence, nonzero linear dependence, minimum positive coefficient ratio and support reduction. |
| `sparse_kkt_certificate`, `supported_optimum_unique` | Conic support reduction of stationary gradient sum, complementary slackness, midpoint strictness on a supported row and Lagrangian bound. |
| `geometric_upper_bound`, `geometric_screen`, `geometric_distance_threshold` | Squared Cauchy–Schwarz in two coordinates, square-root identities, monotonicity and positive denominators. |
| `cap_pair_redundant`, `screened_feasible_eq` | Baseline `NullCriterion` monotonicity and exact pair equivalence. |
| `worst_case_pair_irredundancy` | Strict nominal energy margins, continuity, finite eventual intersection and positive logarithmic parametrization. |

The `PhysCompress.OptimalityWitnesses` namespace instantiates the same constraints and certificates. The binding pair uses exact rational angular radii and a logarithmic energy radius, with a checked positive multiplier, nonnegative cap multipliers, stationarity and complementary slackness. The remaining witnesses use the baseline finite event, the gap theorem, exact cap screening, the general irredundancy theorem and the general certified rounding result.
