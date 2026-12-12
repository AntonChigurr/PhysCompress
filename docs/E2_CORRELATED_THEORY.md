# E2.0 correlated angular theory

Let \(z_i=(x_i,y_i)\). Orient a tree away from its root, with exact residual \(d_e=z_c-z_p\) on the edge from parent \(p\) to child \(c\). If the root and edge errors are \(\eta_0\) and \(\eta_e\), the angular error at vertex \(i\) is \(\eta_0+\sum_{e\in P(0,i)}\eta_e\). Subtracting the errors at \(i,j\) cancels the root and all edges in the common prefix, leaving the signed sum along the unique path.

For the first axis, each signed summand ranges over the same interval \([-a_e,a_e]\) as the unsigned one. Their sums fill \([-A_{ij},A_{ij}]\) for \(A_{ij}=\sum_{e\in P(i,j)}a_e\). For any prescribed \(u\) in this interval, choose the signed edge values \(u a_e/A_{ij}\) when \(A_{ij}>0\), or all zero when \(A_{ij}=0\). The second axis independently fills \([-B_{ij},B_{ij}]\). Thus both angular extrema are attained:
\[
L=\max(0,d_x-A_{ij})^2+\max(0,d_y-B_{ij})^2,\qquad
U=(d_x+A_{ij})^2+(d_y+B_{ij})^2,
\]
where \(d_x=|x_i-x_j|\), \(d_y=|y_i-y_j|\), and \(D=d_x^2+d_y^2\). The minimum cancels each signed nominal difference when possible and otherwise chooses its closest endpoint. The maximum chooses the outward endpoint on each axis.

The massless pair identity gives the physical extrema \(q_iq_j e^{-R}L\) and \(q_iq_j e^R U\), where \(R=r_i+r_j\). Independent log-energy endpoints attain their factors simultaneously with the angular extremizers. The one-axis square inequality summed over axes yields \(U+L\ge 2D\). Since \(U\ge L\ge0\), exponential weighting adds \((e^R-1)(U-L)+(e^R+e^{-R}-2)L\ge0\). The upward error dominates the downward error. The exact ideal pair guarantee is therefore equivalent to
\[
e^{r_i+r_j}[(d_x+A_{ij})^2+(d_y+B_{ij})^2]\le(1+\epsilon)D .
\]
Necessity uses attainment on a single selected pair, with remaining variables set to zero when irrelevant. Sufficiency applies every pair bound to the same global perturbation. The accepted massless equivalence transfers these bounds to every subset. Simultaneous attainment of different pairs is unnecessary.

With positive log radii, each squared axis term expands as a finite nonnegative exponential sum with affine exponents. Summing the axes and taking the logarithm gives the convex log-sum-exp term; the energy radii add two convex exponentials. For \(D>0\) the right threshold is constant and positive. The absolute angular constraints sum the root radius and all radii along the root-to-vertex path, separately for each axis. They are convex sums of exponentials and their bounds are attainable per coordinate by aligning signs. Energy caps are imposed directly. Zero-width error intervals can be treated as fixed zero-radius terms. If the angular upper sum is identically zero, its log is unnecessary.

Exactly coincident directions share one vertex. This makes their reconstructed difference identically zero, while each particle retains its own energy and ordinal identity. All distinct vertices use the separated-direction analysis. These derivations concern exact residuals and addition. The software forms dyadic residuals and accumulates dyadic reconstruction values using rational arithmetic, then rounds each vertex once to binary64. The unchanged exact verifier checks this final binary64 output, including the binary64 log-energy transform. The optimizer and its residuals are numerical diagnostics.
