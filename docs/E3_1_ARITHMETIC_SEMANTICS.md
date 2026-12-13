# Exact verification semantics

For each binary64 finite value recover the sign, biased exponent and 52 stored bits. With exponent zero the integer significand scales by 2⁻¹⁰⁷⁴. Otherwise add the hidden bit and scale by 2^(biased exponent − 1075). Strip trailing powers of two. Arithmetic zeros coincide, but mask checks compare uint64 words including sign. Reject nonpositive q, nonfinite fields and negative μ including −0. Consequently equal μ values imply equal accepted μ words. Whole raw records mark all three coordinates literal.

Choose D = 2^s large enough for both original and restored event so Q = Dq, X = Dx, Y = Dy and M = D⁴μ are integers. Write H = QᵢQⱼ, A = (Xᵢ−Xⱼ)²+(Yᵢ−Yⱼ)². Substitution gives

    N = H² A + Mᵢ Qⱼ² + Mⱼ Qᵢ²
    C = N / (H D⁴)

Both denominators are positive. For ε = a/b the exact comparison is b |N′H − NH′| ≤ a NH′. If N vanishes this forces N′ to vanish. Coordinate constraints also use integer products. Maxima are compared by cross multiplication and converted to reduced fractions at report time. Products and shifts use unbounded integers. No square root or floating tolerance authorizes a pair.

The search cache belongs to one immutable source and tolerance. A change of scale clears scaled source references. Only an accepted complete reconstruction updates the previous endpoint state. Every pair incident on a changed endpoint is revisited. Numerical equality of ±0 is safe here because escape integrity is checked separately. The final verification uses independent fresh full comparisons after serialization and decoding. The optional interval decision remains disabled. No portable proof covering compiler contraction, subnormal handling, overflow and directed rounding was established.

For subsets, independently reconstruct exact rational Cartesian vectors, sum, square, and compare with the sum of masses and cross terms. The test checks all 128 subsets of a seven-point event and the stronger ε(M²−Σμ) bound. In production the accepted Lean pair-to-subset result applies to eligible causal points with unchanged masses. The arithmetic correspondence above and executable tests are separate from the existing Lean proofs. There is no formal verification of this C++ program.
