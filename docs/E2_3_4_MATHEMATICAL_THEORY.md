# E2.3.4 | Sensitivity and correlated reconstruction

Write K=qᵢqⱼ, X=xᵢ−xⱼ, Y=yᵢ−yⱼ, D=X²+Y², B=μᵢqⱼ/qᵢ, C=μⱼqᵢ/qⱼ and R=KD+B+C. Increments u,v in log energy change the existing massiveEnergy expression to

    R(u,v) = KD exp(u+v) + B exp(v−u) + C exp(u−v).

At zero its derivatives are KD−B+C and KD+B−C. For R>0 their normalized forms are 1−2β and 1−2γ. The bound on their absolute values is one. At β=1/2 the left derivative vanishes, while the pure second derivative equals R. Indeed R(u,0)/R=cosh u+(1−2β)sinh u. The mixed second derivative normalized by R is 2α−1. With both masses zero, positive references have unit energy elasticities. A stationary energy can admit a wider local step, subject to other incident pairs and |u|≤log(1.01).

Slope derivatives at i are 2KX and 2KY. At j the signs reverse. The relative gradient magnitude is 2α/√D for D>0. At coincident directions the linear angular term vanishes but K(δX²+δY²) remains. At R=0 both masses vanish and directions coincide, so exact equality of decoded slopes is essential. No division by R enters acceptance. Small α can permit larger angular intervals until the absolute .001 coordinate cap binds. In the bounded lattice the half step at k=9 is 1/1024, just inside this cap.

## Affine centers

For one axis use x=o+s r. A common origin cancels, giving s(rᵢ−rⱼ). If the realized errors are center errors c,d and additive residual errors a,b, the difference error is a−b within one center and (c−d)+(a−b) across centers. Rounding can be absorbed in the residual errors. A literal escape resets the corresponding field and cannot inherit its former correlation.

For independent symmetric radii r,s the attainable difference interval is exactly [−r−s,r+s]. Apply this once to the residuals, separately to independent centers and once more to the resulting intervals (negation preserves symmetric intervals). With shared centers use only the residual interval. These exact images require independently attainable errors. A fixed codebook, tied direction or common rounding constraint can make a smaller image. The rectangular enclosure may then be conservative. Existing massiveEnergy angular monotonicity and the massive extrema results apply with the resulting bounds on D. No tree path theorem is assumed for clusters.

The code uses nearest binary lattices, explicit binary64 centers, log base two and floating reconstruction. Multiply log-base-two errors by ln 2 for the formulas above. Sensitivities only propose widths. Floating feasibility can discard a candidate, never authorize it. The exact rational check of actual output remains mandatory. Unchanged μ gives the existing rational shell identity and diagonal cancellation. Summing exact pair inequalities gives the accepted subset certificate for any fixed subset by the same massive subset argument.

The eight proofs in [AffineSensitivity](../PhysCompress/AffineSensitivity.lean) are mapped to the codec in the [semantic audit](E2_3_4_SEMANTIC_AUDIT.md). The portfolio proof applies to a finite set of fully serialized lengths containing the baseline. Its minimum is at most the baseline, including when all other alternatives lose. A heuristic shortlist without that baseline has no such guarantee.
