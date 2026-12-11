# M7.2 semantic audit

## Scope and inputs

The input is a finite event of nominal light-cone charts and independent per-particle perturbations. The M7.1-A geometry, Gram expansion, and certificate modules are unchanged. `ChartParticle.Valid` requires positive nominal `q` and nonnegative radii. `ChartParticle.Admits` checks only the three componentwise absolute-error intervals. Reconstruction uses `q * exp(δ)`, `x + ξ`, and `y + ζ` in the existing chart constructor. The mass parameter is unchanged. Positive `q * exp(δ)` gives a future-causal on-shell momentum by the baseline theorems.

`NullRobust` quantifies over two actual admissible perturbations and compares the absolute error in twice their Minkowski scalar product to `ε` times the original value. `EventRobust` quantifies over all admissible global perturbation functions and then every subset. It compares the baseline `invariantMassSq` of the two reconstructed events. Both definitions are independent of analytical extrema.

## Exact scalar, angular and massless extrema

The scalar minimum and maximum provide explicit perturbations. The minimum cancels the displacement when the interval reaches zero, and otherwise moves toward zero to the nearest endpoint. The maximum moves toward the endpoint with the original displacement's sign. The difference-range converse constructs the first error as `max(-a, e-b)` and obtains the second by subtracting the desired difference. This remains defined for zero radii. The angular attainment proof applies these independent constructions on both coordinates and allows any fixed admissible energy perturbations.

The massless identity factors the reconstructed physical value into `qi*qj`, one exponential depending on the sum of energy perturbations, and the squared angular distance. Monotonicity and nonnegativity give the bounds. The angular witnesses can be used at both energy corners, giving actual attainment.

For each coordinate the sum of the maximum and minimum squared displacements is at least twice the original squared displacement. After combining coordinates, exponential weighting can only increase this sum. The increase is
`(exp R - 1) (U - L) + (exp R + exp(-R) - 2) L`, whose terms are nonnegative. This proves that the largest upward error dominates the largest downward error.

In the forward direction of the robustness equivalence, instantiate the universal physical error at the attained maximum, then cancel the positive factor `qi*qj`. In the reverse direction use both proved bounds and dominance to bound both signed errors. The result even holds for all real tolerances. When the reference is zero, positivity of the exponential and nonnegativity of the radii force both angular radii of both particles to be zero. Positive energy radii remain permissible. The proof uses no division by the reference value.

## Global quantifiers

Given distinct indices and arbitrary admissible local perturbations, the extension theorem assigns those values at the two indices and the zero perturbation at every other index. The event-to-pair implication applies the global guarantee to this specific reconstruction and then applies the baseline massless necessity theorem. Conversely, fix an arbitrary global admissible reconstruction. Every pair inside it obeys the local analytical certificate, so the baseline massless sufficiency theorem applies to every subset of that same reconstruction. This reasoning does not require simultaneous attainment of the extrema of all pairs.

## Massive extrema

The production massive identity becomes `K exp(u+v) d + B exp(v-u) + C exp(u-v)`, with `B = mᵢ² qⱼ/qᵢ` and `C = mⱼ² qᵢ/qⱼ`. The dependence on the squared angular distance is monotone, and both angular endpoints are attained at arbitrary admissible energy coordinates. For a fixed energy coordinate, the remaining curve has the form `α exp(t) + β exp(-t)` with nonnegative coefficients. Its value at any point in the interval is bounded by one endpoint. Applying this first in one coordinate and then in the other proves the exact corner maximum.

For the minimum, subtract `min(u+rᵢ, v+rⱼ)` from both energy coordinates. The ratio terms remain constant and the angular term decreases weakly. The shifted point remains in the rectangle and lies on at least one lower boundary. On each boundary the clipped stationary point minimizes the positive-coefficient curve. The proof uses the sign of the exact curve difference on either side of the balance equation `α exp(c)^2 = β`. With zero `α`, the right endpoint is a minimizer. With positive `α` and zero `β`, the left endpoint is a minimizer. If both coefficients vanish, the curve is constant and the returned right endpoint is valid. The smaller of the two boundary minima is attained and bounds the entire rectangle. Angular attainment then gives an actual perturbed physical pair at both massive endpoints.

Massive lower and upper extrema are separate. This phase makes no massive analogue of the one-sided massless robustness claim. The loose comparison in the witness is the bound obtained by applying `exp(rᵢ+rⱼ)` to each nonnegative term individually.

## Non-vacuity and audit integrity

- The scalar examples cover negative and zero displacement, zero radius, and intervals that overlap zero.
- The pair witnesses change both energy and angular coordinates. The exact upper and lower physical values are `9/2` and `1/8`, versus original value `1`. An all-positive-radii event passes at tolerance `19` and fails at `18`, both for the pair and in the event theorem.
- Exactly collinear particles permit energy changes and retain zero invariant. Giving one of them an independent nonzero transverse radius breaks pure relative robustness at every tolerance.
- The near-collinear massive example has squared angular distance `1/10000`, individual squared masses `1`, and nonzero spatial components. Its doubled cross product is `5001/2500`.
- The massive non-corner example uses radii `log 2` and `log 4`. A minimum of `2` occurs at `(-log 2,-log 2)`, with the second coordinate strictly inside its interval. Every corner has strictly larger value. The exact corner maximum is `65/8`, below the termwise upper bound `16`.

The hypotheses are physical membership and sign conditions. No theorem uses either the desired extrema or the desired robustness bound in the definition of admissibility. Positive and negative witnesses exercise the nonempty physical domain. The proof audit enumerates theorem constants and their owner modules from the Lean environment, including private declarations and generated auxiliaries. The Python check independently compares module coverage against the repository and verifies that the M7.1-A proof sources and all baseline theorem names are preserved. Its source parser provides the statement export and a secondary named-theorem check. It is no longer the authority for audit coverage.

The [Lean statement export](M7_2_THEOREM_STATEMENTS.txt), [proof inventory](M7_2_PROOF_DEPENDENCIES.md), and [fresh build log](M7_2_BUILD.log) provide the verification record.

The fresh build used Lean 4.36.0-rc2 and Lake 5.0.0-src+b35cb10 with the unchanged locked Mathlib revision. Lake completed 6,332 jobs with no warnings. All 58 M7.1-A named theorems and 59 new named theorems were covered by the audit, which produced 202 individual kernel reports including generated declarations. No M7.2 proof obligations remain.
