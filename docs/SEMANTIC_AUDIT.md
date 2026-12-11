# M7.1-A semantic audit

## Baseline finding

At `feaeaf6bd468c40950644a48225b623587c30827`, `massless_pair_constraints_necessary` proves the reverse implication only. Its statement is correct. The requested named equivalence is missing. The forward implication follows from the existing entrywise propagation theorem by using zero diagonal entries for both events. The revision adds the equivalence without changing either baseline theorem.

## Definitions and independence checks

The authoritative bodies and implicit arguments are printed by Lean in [THEOREM_STATEMENTS.txt](THEOREM_STATEMENTS.txt). Here are the meanings checked against those bodies.

| Project declaration | Defining body |
| --- | --- |
| `FourMomentum` | Four real fields `e, px, py, pz`, with no invariant imposed by the constructor. |
| `minkowski p r` | `p.e * r.e - p.px * r.px - p.py * r.py - p.pz * r.pz`. |
| `FutureCausal p` | `0 ≤ p.e ∧ 0 ≤ minkowski p p`. This constrains the energy and self-square of one vector. |
| `momentum q x y m` | Let `k = q * (x^2 + y^2) + m^2 / q`. Return `⟨(q+k)/2, q*x, q*y, (q-k)/2⟩`. No proof or shell predicate is supplied to the constructor. |
| `massless q x y` | `momentum q x y 0`. |
| `boundaryRay e` | `⟨e, 0, 0, -e⟩`. The future-ray theorem requires `e ≥ 0`. |
| `totalMomentum s p` | Four separate finite sums over the corresponding fields of `p i` for `i ∈ s`. |
| `invariantMassSq s p` | `minkowski (totalMomentum s p) (totalMomentum s p)`. The definition contains no Gram sum or certificate. |
| `gram p ij` | `minkowski (p ij.1) (p ij.2)`. |
| `crossPairs s` | Filter `s ×ˢ s` by `ij.1 ≠ ij.2`. Each orientation has coefficient one in the sum. |

The witness module adds seven concrete definitions. `event t` is the three-vector event `[(t,t,0,0),(1,-1,0,0),(1,0,1,0)]`. `collinear t` is `[boundaryRay t,boundaryRay 2]`. `restEvent` is constant `(1,0,0,0)` on three indices. `axisEvent` gives three vectors with energy `5/4` and spatial components `3/4` along their respective coordinate axes. `allowance ij` is the maximum of zero and the absolute Gram perturbation from `event 1` to `event 2` minus one tenth of the original Gram entry. `signedBudgetEvent t` uses the first two vectors of `event t` and `(10,10,0,0)` for the third. `signedAllowance` gives `9/5` on the two orientations of `{0,1}`, `−9/5` on the two orientations of `{1,2}`, and zero elsewhere. Each witness calls the same production operations as the general theorems.

## Theorem-by-theorem assessment

All names below are fully qualified. The elaborated types in the statement export give every binder, its visibility, all universe levels, and the actual instances inserted by Lean. `ι` and `κ` below are implicit universe-polymorphic index types. `[DecidableEq ι]` is an implicit instance wherever shown. All remaining leading data arguments and named hypotheses are explicit. Premises inside quantified propositions are implications. Each row states a jointly satisfiable instance. Mathematical and kernel dependencies are recorded per theorem in [PROOF_DEPENDENCIES.md](PROOF_DEPENDENCIES.md).

| Theorem | Hypotheses, satisfiability and conclusion | Semantic assessment | Status |
| --- | --- | --- | --- |
| `PhysCompress.minkowski_signature` | Any four-momentum, e.g. `(1,1,0,0)`. Its self-square has signs `+---`. | The coordinate formula is the intended definition and the displayed square identity is derived by normalization. | PASS |
| `PhysCompress.lightCone_coordinates` | Any real `q,x,y,m`, e.g. `2,1/2,0,1`. The result gives both light-cone coordinates and both transverse components. | This verifies the constructor's linear coordinate conversion. The shell conclusion is separate. | PASS |
| `PhysCompress.mass_shell` | `q ≠ 0`, e.g. `q=2,m=1`. The Minkowski square is `m²`. | The chart does not take a shell premise. Substitution cancels transverse terms and division by nonzero `q`. | PASS |
| `PhysCompress.massless_shell` | Any real `q,x,y`, including `q=0`. The Minkowski square is zero. | The zero-chart case simplifies to the zero vector. The separate boundary ray covers nonzero future momenta outside the chart. | PASS |
| `PhysCompress.exact_mass_preservation` | Two independent nonzero chart coordinates and a shared mass parameter. The two massive coordinate witnesses use different slopes. Their self-squares agree. | Sharing the mass parameter states the preservation policy. Equality of the self-squares follows from two applications of the shell theorem. | PASS |
| `PhysCompress.momentum_futureCausal` | `q>0`, e.g. the massive rational coordinates. The constructed vector is future-causal. | Both energy and self-square nonnegativity are derived. | PASS |
| `PhysCompress.lightCone_inverse` | Nonzero `E+pz` and physical shell equation `⟨p,p⟩=m²`, e.g. `(3/2,1,0,1/2)` with `m=1`. Reconstruction equals `p`. | The shell determines the missing light-cone coordinate. It does not give coordinate reconstruction as a premise. Negative chart coordinates are permitted in this algebraic identity. | PASS |
| `PhysCompress.future_shell_parametrization` | `E≥0` and shell equation. The massive rational chart and `boundaryRay 2` satisfy the premises and exercise the two sectors. The result classifies the momentum into the positive chart or the massless ray. | The proof derives `E+pz≥0`, then derives vanishing transverse components and mass in the zero case. | PASS |
| `PhysCompress.boundaryRay_future_massless` | `e≥0`, e.g. `e=2`. The ray is future-causal and null. | The theorem includes the zero vector and permits positive-energy null vectors outside the positive chart. | PASS |
| `PhysCompress.minkowski_nonneg` | Two independently future-causal vectors, e.g. two distinct directions in `event 1`. Their cross product is nonnegative. | The assumptions constrain the diagonal only. Spatial Cauchy–Schwarz supplies the cross inequality, with equality allowed. | PASS |
| `PhysCompress.massive_pair_identity` | Both chart coordinates nonzero. The massive witnesses use `qᵢ=2,qⱼ=1,mᵢ=1,mⱼ=2`. | The doubled cross term has the transverse difference term and both correctly oriented mass ratios. The proof is algebraic and assumes no target Gram bound. | PASS |
| `PhysCompress.massless_pair_identity` | Arbitrary real chart parameters. The first two vectors of `event 1` use `q=1,x=±1,y=0`. | The formula extends algebraically to zero chart coordinates. It is a formula for chart vectors and makes no claim that the chart covers the nonzero boundary ray. | PASS |
| `PhysCompress.invariantMassSq_gram` | Implicit index type, arbitrary finite `s,p`, e.g. all of `event 1`. The physical square equals the full ordered double Gram sum. | Expansion starts from independent component sums, with distributivity and commutativity of real products. | PASS |
| `PhysCompress.gram_nonneg` | Implicit index type, causal data on `u`, and membership in `u ×ˢ u`. The three-particle event supplies distinct pairs and diagonals. | Product membership supplies each causal premise. No cross-sign premise is imported. | PASS |
| `PhysCompress.invariantMassSq_expansion` | Implicit index type and decidable equality. Any finite set and event, including all three particles. | Partitions the full Gram sum into the actual diagonals and ordered off-diagonals. | PASS |
| `PhysCompress.invariantMassSq_pair` | Implicit index type and decidable equality, with `i ≠ j`, e.g. `0,1` of `Fin 3`. | Two diagonals plus two symmetric cross terms give the claimed coefficient two. Distinctness is needed for the displayed expansion. | PASS |
| `PhysCompress.finite_sum_mixed` | Implicit index type and local scalar inequalities. For a concrete two-element set use `g=1,g'=2,ε=1/2,a=1/2`. | Sum triangle inequality and distributivity establish the aggregate bound. Termwise assumptions can coincide with the aggregate on a singleton, which is a limiting case of the theorem. | PASS |
| `PhysCompress.relative_error_all_subsets` | Implicit index type. Each ordered entry, including the diagonal, obeys a relative bound. The accepted finite event supplies these bounds by its distinct-pair check and zero diagonals. | The quantifier in the premise ranges over entries. It neither assumes an all-subset inequality nor requires an identical reconstruction. Explicit sign assumptions are unnecessary for the algebraic implication. | PASS |
| `PhysCompress.massless_pair_constraints_necessary` | Implicit index type and decidable equality. Both data sets are null on the event and all subset inequalities hold. The accepted event gives a nonidentical instance. | The all-subset bound is the legitimate premise for the reverse direction. The proof extracts a two-element subset and cancels zero diagonals and the factor two. The missing named converse was a baseline coverage issue, corrected by the equivalence below. | PASS |
| `PhysCompress.mixed_error_certificate` | Implicit index type and decidable equality. Nonnegative `ε`, causal original data, equal diagonal masses, nonnegative allowances on the event, finite sum at most `B`, and per-entry bounds. Witness G satisfies all of these with independent data. | Exact diagonals cancel, the local allowances are a sub-sum of one global budget, and the diagonal reference contribution can only enlarge the relative bound. The proof needs only nonnegative original diagonal squares from the causal premise. | PASS |
| `PhysCompress.massive_cross_constraints_sufficient` | Implicit index type and decidable equality. Nonnegative `ε`, causal original data, exact diagonals and relative bounds on all ordered cross entries. For a nonidentical massive instance, take a pair from witness E with the first particle's transverse direction changed and its other coordinates fixed. Its diagonals and cross entry are unchanged. | Zero absolute allowances specialize the mixed certificate. The theorem claims sufficiency. Witness F demonstrates why using relative error in the **total** two-particle square as the premise can miss a triple violation. | PASS |
| `PhysCompress.massless_pair_constraints_iff` | Implicit index type and decidable equality. Both data sets have zero diagonals. Witnesses B and D give nonidentical instances, including positive and zero tolerance. | Each direction uses an existing independent theorem. The forward direction fills in diagonal constraints from the physical shell values. | PASS |

## Boundary and budget findings

The original and reconstructed events are independently bound functions. The preservation hypothesis equates only their diagonal Gram entries. Positive tolerance, zero tolerance, `M²=0`, empty sets and singleton sets all have concrete Lean witnesses. No theorem requires an inhabited index type to state a general finite-set result, and the nonempty witnesses exercise types of cardinality two and three.

For a fixed subset, cross-pair membership implies membership in the event's cross-pair set. Its allowance sum is therefore at most the event allowance sum when allowances are nonnegative. The triangle inequality introduces exactly one term per ordered entry. If an allowance is specified for the doubled unordered Gram contribution, each orientation receives half of it. The global `B` is then used once. The signed-budget negative witness shows why dropping allowance nonnegativity makes the subset step invalid even if the global sum is zero.

The massive and mixed statements use future-causal reference momenta as a physically meaningful sufficient premise. At the algebraic level their proofs use only the nonnegative diagonal squares. Reconstructed causality can be checked separately and is verified for the positive examples. The general implications do not need reconstructed causality to bound the change in a real quadratic form.

The baseline audit found no circular definition, contradictory premise, forced event equality, or weakened physical identity. The only missing central statement was the explicit massless equivalence. This phase adds it and leaves all baseline propositions and proofs intact.

## Audit result

The fresh pinned-toolchain build passed with 6,318 Lake jobs and zero warnings. The kernel audit covers 21 baseline theorems, one new certificate equivalence, and 36 witness theorems. No mathematical proof obligations remain for M7.1-A. The [original proof export](LEAN_PROOFS_ORIGINAL.txt) and [updated proof export](LEAN_PROOFS_UPDATED.txt) contain the complete project-owned Lean sources for independent review.
