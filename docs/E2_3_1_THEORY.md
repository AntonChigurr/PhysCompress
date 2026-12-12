# E2.3.1 · Massive and mixed correlated events

## Chart and observables

Use metric signature (+,−,−,−). Each particle retains an identity, a positive light-cone coordinate q, slopes x and y, and an immutable squared mass μ ≥ 0. The new function `muMomentum` directly constructs

    E  = q(1+x²+y²)/2 + μ/(2q)
    px = qx
    py = qy
    pz = q(1−x²−y²)/2 − μ/(2q).

Its Minkowski square is μ and its energy is strictly positive. For a future causal p with E+pz > 0 the inverse uses q = E+pz, slopes px/q and py/q, and μ = p·p. Substituting m² for μ gives the unchanged `momentum` map. Zero gives the existing massless chart. The excluded future boundary consists of (E,0,0,−E), including zero. It has zero mass. Neither division by zero in a total field nor an artificial small positive q is an encoding of this boundary.

The cross invariant is Cij = 2 pi·pj. The independent full-pair observable squares the sum of two distinct four-momenta and equals μi + μj + Cij. For any indexed finite subset S, `invariantMassSq` first sums four components and then takes the Minkowski square. Partitioning the off-diagonal Gram terms by either orientation gives

    M²(S) = Σᵢ∈S μi + Σᵢ<ⱼ in S Cij.

The order chooses one orientation. The error proof needs only decidable identity equality. Duplicate momenta still contribute for every distinct identity.

## Exact pair image

A `MassiveTree` extends `TreeEvent`. Each identity owns its q and μ even when several identities map to one angular vertex. Reconstruction multiplies q by exp(u) and uses the original corrected tree coordinates. Every real error preserves the shell and future causality. Error bounds are needed for the pair guarantee.

Write dx = |xi−xj| and dy = |yi−yj|. Set K = qi qj, B = μi qj/qi, C = μj qi/qj and D = dx²+dy². Then C₀ = KD+B+C ≥ 0. The root and shared prefix cancel from each pair difference. The signed connecting path has independent coordinate radii Ax and Ay. Its attainable squared angular distance has bounds

    U = (dx+Ax)² + (dy+Ay)²
    L = max(0,dx−Ax)² + max(0,dy−Ay)².

The forward proof transports each global assignment to a proxy pair with all angular uncertainty placed on one endpoint. The backward proof uses the joint path image, sets the two distinct energy errors individually and fills unused errors with zero. This transports each local objective value to a global box assignment. Angular differences, rather than absolute endpoint coordinates, are the preserved quantities. Separate witnesses may attain different pairs' extrema.

For squared angular distance d the cross invariant is

    f(u,v,d) = K exp(u+v)d + B exp(v−u) + C exp(u−v).

It is monotone in d. The maximum is the maximum of the four sign choices f(±ri,±rj,U). Decreasing u and v together preserves their difference and reduces the first term until a lower edge is reached. The minimum is the smaller of the minima of f(−ri,v,L) and f(u,−rj,L). The inherited one-dimensional minimizer handles vanishing coefficients and clips the exponential-curve minimizer to the allowed interval. A corner search alone can miss this minimum.

## What the certificate implies

For nonnegative ε and radii and distinct identities, `MassiveTree.robust_iff` equates universal |Ĉij−C₀| ≤ ε C₀ with **both** Cmax ≤ (1+ε) C₀ and Cmin ≥ (1−ε) C₀. Attainment supplies necessity. At zero reference the reconstructed cross must always vanish. With positive q and nonnegative μ, zero occurs exactly when both masses vanish and both slopes agree. At a shared vertex the angular contribution vanishes, leaving B+C, positive whenever either particle is massive.

For every admitted reconstruction and every S within the certified universe, the triangle inequality and unchanged diagonal give

    |M̂²(S)−M²(S)| ≤ ε (M²(S)−Σᵢ∈S μi) ≤ ε M²(S).

This includes empty and singleton subsets. The sufficient cross condition can be stronger than the relative full-subset requirement. Setting all μ to zero recovers the accepted massless equivalence. The full-pair tests alone fail in general, as demonstrated by `MassiveExamples.pair_not_subset`.

## Convex sufficient model

Fix topology, vertex assignments, nominal coordinates, masses and a mask. Use direct positive energy radii and exponentials of log angular radii at enabled slots. Disabled slots have physical radius zero. A signed corner energy is affine in this parameter space. For either axis the nonnegative distance plus path radius is a finite weighted sum of exponentials of affine functions. With at least one positive weight, the logarithm of this sum is convex by `finite_log_sum_exp_convex`. Doubling it, adding the signed energy sum and exponentiating proves convexity of the tilted angular square. If all weights vanish, that term is identically zero. Nonnegative scaling and addition give each exact upper corner constraint without dividing by a potentially zero reference.

Use the sufficient lower loss

    H = 2K(dx Ax + dy Ay) + (KD + |B−C|)(ri+rj).

The clipped square estimate bounds angular loss. The inherited energy estimate uses u+v ≥ −(ri+rj) and |v−u| ≤ ri+rj. At the attaining lower-edge arguments this gives Cmin ≥ C₀−H. Thus H ≤ ε C₀ suffices. The first term is a nonnegative weighted sum of exponentials and the second is affine. Intersect these constraints with the four upper sublevels, energy caps, active energy positivity and root-to-vertex coordinate caps. The result is convex and sound for the entire admitted box. No equivalence for the lower surrogate or joint convexity over different trees follows.

[Elaborated statements](E2_3_1_THEOREM_STATEMENTS.txt) · [Semantic audit](E2_3_1_SEMANTIC_AUDIT.md) · [Proof dependencies](E2_3_1_PROOF_DEPENDENCIES.md) · [External semantics](EXTERNAL_DATA_SEMANTICS.md)
