# M7.4 semantic audit

## Physical model and domain

M7.4 retains the M7.3 nominal charts, allocation map, objective, model cost, admissibility, and exact massless event equivalence. The space is the real coordinate product indexed by particles and three radius types. The intended physical instance has finitely many particles, positive nominal light-cone coordinates, separated angular directions, finite real caps, and `0 < ε < 1`. The optimization lemmas separate their necessary mathematical assumptions from those of the physical interpretation. In particular, the existence and multiplier theorems need positive tolerance and separation, while positive nominal energies enter when invoking the physical event equivalence. All radii in the logarithmic chart are strictly positive.

A pair index is an **ordered pair of distinct indices**. `pairF_comm` proves equality of the reversed constraints. The Lagrangian sums one term per ordered row, and omitting both orientations is necessary to remove a physical constraint. The multiplier convention does not divide either orientation by two. If an unordered multiplier is desired, the two ordered weights add because the functions are equal. The positive-multiplier witness assigns weight to one orientation only. The sparsity bound counts nonzero ordered rows and cap rows together.

## Strictness and uniqueness

The weighted log-sum-exp proof compares affine exponent differences between endpoints. Two positively weighted differences that are unequal ensure that at least one normalized exponent changes. Strict convexity of exp gives a strict term, and all remaining terms satisfy weak Jensen inequalities. Zero coefficients cause no difficulty because normalization uses positive totals.

For angular separation, at least one of the two constant square terms has positive weight. Its exponent is zero, and each of the four squared angular radii supplies a positive-weight exponent that changes when the corresponding angular coordinate changes. This proves angular log strictness in those directions. The two exponential energy-radius terms provide strictness when an energy coordinate changes. The theorem imposes no strictness on directions that change only unrelated particle coordinates.

If two maximizers differ in some coordinate, their midpoint has the same objective, with strict slack for that coordinate's cap and for every pair incident to it. Constraints independent of the coordinate are unchanged by a bump. Continuity and finiteness give a single positive bump preserving every constraint. Its objective strictly increases. This covers the one-particle case, where only the cap step is needed. Positive fixed scales then transfer uniqueness to the model-cost minimization through the exact order equivalence.

## Derivatives, multipliers, and duality

`pair_directional_derivative` differentiates the actual function obtained by moving along an arbitrary affine line through the allocation. Each coordinate term is computed by the chain rule for exp and log and the derivative of the angular square. The local gradient identities evaluate that derivative in each coordinate direction; the unrelated-coordinate formula gives zero. The convex secant inequality on the same line proves the supporting inequality.

For multiplier existence, use the open upper image of the objective shortfall and all constraint values. Its convexity follows from the original objective and constraints. Optimality excludes the origin. The point–open-set Hahn–Banach separation theorem supplies a continuous linear separator, and the positive coordinate rays give nonnegative coefficients. At a Slater point the constraint coordinates can all be chosen negative, so the coefficient of the objective shortfall must be strictly positive. Normalizing it produces a global upper bound for the Lagrangian. Feasibility forces equality at the optimizer and zero on every complementary product. The actual directional derivative of the Lagrangian vanishes at this unconstrained maximum. Coordinate directions yield stationarity.

Sufficiency uses the supporting inequality and dual nonnegativity to maximize the Lagrangian at a stationary point. Feasibility and complementary slackness then compare the actual objective. The dual function uses an extended-real supremum, allowing a value of positive infinity for arbitrary multipliers. Weak duality follows from the Lagrangian upper bound on all feasible objectives. The KKT multiplier makes the supremum finite and equal to the optimum, giving strong duality and attainment.

## Computable gap and sparse support

For a feasible candidate, summing the optimizer's other coordinate caps gives its coordinate lower bounds. The proof supports the pair-only Lagrangian at the candidate with its actual gradient and bounds the resulting linear term by maximizing each coordinate over its interval. The resulting expression uses only the candidate, caps, and supplied nonnegative multipliers. It gives an upper bound on the optimum without any optimality requirement on those multipliers. The exact model-cost identity and upward rounding give the stated certified integer-budget gap.

Conic Carathéodory is proved using a representation with least support. A linear dependence on that support permits subtracting a scalar multiple of the dependence coefficients while preserving the vector, keeping every coefficient nonnegative, and making at least one positive coefficient zero. This contradicts minimality unless the support has at most the dimension of the coordinate space. Applying the theorem to active gradients gives at most `3 * card ι` positive multipliers. Feasibility of just the supported rows suffices for the same optimal value. If a reduced optimum differs at a coordinate, stationarity gives a supported cap or incident pair at that coordinate. Its midpoint constraint is strict and the other supported constraints stay feasible, contradicting the Lagrangian bound. Thus the same unique optimizer remains.

The sparse theorem is an existence result for certificates. It neither constructs a practical optimizer nor bounds the work of checking omitted rows. Gap and certificate proofs concern exact real arithmetic.

## Screening and adversarial examples

The exact cap test applies coordinatewise monotonicity of the baseline physical criterion. The geometric test bounds the expanded angular norm by the norm of the nominal difference plus the norm of the angular-radius vector, using the squared two-dimensional Cauchy–Schwarz identity. When the energy term has strictly positive log slack, the equivalent sufficient distance threshold divides by a strictly positive denominator. Screening leaves the full feasible set unchanged.

For an arbitrary chosen distinct pair, the energy radii `3L/4` at its endpoints and `L/10` elsewhere give strict margins at zero angular radius for all distinct pairs. The selected two orientations violate their constraints. Every different unordered pair satisfies its constraint. Continuity and finite intersection give a common strictly positive angular radius maintaining all of these margins, after which the logarithmic allocation and permissive caps are defined.

The witness module tests active caps, a physically binding pair with positive radii at tolerance `1/20`, a KKT certificate with positive pair multiplier, a positive gap at a nonoptimizer, an exact zero gap at an optimizer, safe elimination, irredundancy, and the certified rounded cost. No feasibility, stationarity, or target inequality is built into the physical definitions.

## Verification record

The environment audit loads every local proof module with private access and checks all project theorem constants. The repository verifier compares the accepted M7.3 proof sources and theorem names against Git. Exact elaborated statements, dependency notes, and the kernel reports are linked below.

The fresh WSL build used Lean 4.36.0-rc2 and Lake 5.0.0-src+b35cb10 with the unchanged Mathlib lock. All 6,632 jobs completed with zero warnings. The audit preserved 198 baseline named theorems and checked 73 new named theorems, with 474 individual kernel reports including generated declarations. The reports contain only the permitted Lean dependencies `propext`, `Classical.choice`, and `Quot.sound`. No M7.4 proof obligations remain.

[Elaborated statements](M7_4_THEOREM_STATEMENTS.txt) · [Proof dependencies](M7_4_PROOF_DEPENDENCIES.md) · [Fresh build and kernel audit](M7_4_BUILD.log)
