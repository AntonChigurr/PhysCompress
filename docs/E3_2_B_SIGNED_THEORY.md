# Signed geometry and certificates

[Lean declarations](E3_2_B_THEOREM_STATEMENTS.txt) · [SignedGeometry](../PhysCompress/SignedGeometry.lean) · [SignedWitnesses](../PhysCompress/SignedWitnesses.lean)

The actual FourMomentum metric is (+,−,−,−). With μᵢ = ⟨pᵢ,pᵢ⟩ and Cᵢⱼ = 2⟨pᵢ,pⱼ⟩, expansion splits the old ordered crossPairs into two equal sums by swapping indices. For any finite linearly ordered index set and arbitrary real four-vectors,

    M²(S) = Σᵢ μᵢ + Σᵢ<ⱼ Cᵢⱼ.

An ordering only chooses representatives. Positive, zero and negative μ distinguish timelike, null and spacelike vectors, with energy sign separate. Undefined source data need not define a vector. For q ≠ 0 the existing muMomentum gives E = (q(1+x²+y²)+μ/q)/2, pz = (q(1−x²−y²)−μ/q)/2 and transverse components qx,qy. Direct substitution gives μ. With q=E+pz ≠ 0 inversion divides px and py by q. For qr ≠ 0 the pair equals qr[(x−u)²+(y−v)²]+μr/q+νq/r. No sign restriction occurs in these identities. For example (1,0,0,−2) has q=−1. PX5 still accepts only q>0 and μ≥0. No extension of its causal extrema or lossy chart domain is assumed.

Subtract the expansions to get ΔM² = ΣΔμ + ΣΔC. Taking absolute values and applying finite triangle inequalities gives |ΔM²| ≤ Σ|Δμ|+Σ|ΔC| ≤ B(S) = Σdᵢ+Σbᵢⱼ. For nonnegative budgets, B(S) ≤ B(U) for every S⊆U. For A=M² in [L,U], D=max(0,L,−U) ≤ |A|. The lower and upper endpoint supply the positive and negative cases respectively. Thus B(S) ≤ εD suffices when ε≥0. An interval touching zero yields D=0. Zero error is then sufficient, and at an exact reference zero it is necessary. Refine an uncertain comparison or fall back. A small numerical residual carries no equality claim.

With fixed r, ΔC = 2⟨p′−p,r⟩. Triangle inequality gives |ΔC| ≤ 2Σₖ|rₖ| |p′ₖ−pₖ|. The implementation directly encloses the two signed products. When both endpoints are unchanged and defined, identical source words and policy prove zero difference. The causal theorem specializes the existing massive_cross_constraints_sufficient with unchanged diagonals.

## A sufficient universal test above the enumeration budget

Let T be the sum of magnitudes of negative diagonals over the entire event. Demand nonnegative unchanged pair references. For every pair with at least one moving endpoint require |ΔC| ≤ ε(C−T). Singletons are exact. For any larger subset containing a moving endpoint, choose one incident pair. Charge it −εT and allow zero additive adjustment for other pairs in Signed.reserve. The sum of adjustments is ≤ εΣμ in that subset. All other pairs satisfy the ordinary bound since T≥0. Thus |ΔM²| ≤ ε M² ≤ ε|M²|. Entirely escaped subsets are exact independently of sign. This is conservative. A negative pair can defeat the sufficient test. The actual finite reserve lemma is formal. Constructing its hypotheses from source enclosures and selecting the witness edge are implementation and mathematical review obligations.

## Concrete failure of a signed pair-only rule

Take p=(1,0,0,0), p′=(1000001/999999,2000/999999,0,0), r(z)=(1,2,z,0). This is the rational boost with t=1/1000. Both first vectors have μ=1. The fixed vector has μ=−3−z². The original cross term is 2 and its perturbation −7996/999999 fits 1%. The original pair square is −z². At z=0 the change violates exact zero preservation. For any K,δ>0 choose z²=min(δ/2,(7996/999999)/(2K)). The nonzero original magnitude is below δ and amplification exceeds K. At z=1 the same nontrivial movement meets the 1% mixed-subset criterion. All statements use the repository metric and two-element invariantMassSq.

The environment audit adds 21 named theorems to the 404 preserved declarations. Its 797 kernel reports include generated helpers. No claim is made that the code, ROOT, libm, Arb or compiled native implementation was formally verified.
