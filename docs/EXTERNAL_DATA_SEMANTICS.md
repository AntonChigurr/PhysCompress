# External data and canonical semantics

This is a future ingestion policy. No external sample was opened. Freeze the object definition, units, source fields, calibration, precision, selection and conversion rules before evaluating any dataset.

## A. Canonical rational records

The reference is an ordered list of events containing particles (q,x,y,μ). Each component is a finite binary64 bit pattern. Require q > 0 and μ ≥ 0. Fix a common energy unit for q and its square for μ. The two slopes are dimensionless. Preserve identities by event and particle ordinal, retaining any external identifiers separately and accounting for them.

`RationalModel.Finite64` uses sign s, exponent field E between 0 and 2046, and fraction F between 0 and 2⁵²−1. Its rational value is

    (−1)^s F / 2^1074                         when E = 0
    (−1)^s (2^52 + F) 2^E / 2^1075           otherwise.

This includes subnormals. The two zeros have the same rational value. Bitwise preservation is a separate serialization rule. All-ones exponents are outside the type. A future reader must validate bit fields before constructing this representation.

`fromBits` requires the two sign-domain proofs. Cartesian components, cross terms and subset squares use rational operations. No square root, logarithm or exponential is required in the final comparison. The real exponential in the uncertainty model describes allowed perturbations. A decoder's rounded outputs must be checked as the actual resulting binary64 values.

For every distinct pair calculate C and Ĉ independently from canonical data using the formula in [the theory](E2_3_1_THEORY.md). Use arbitrary precision integers or reduced fractions. If C=a/b, Ĉ=c/d and ε=h/k with positive denominators and h ≥ 0, accept exactly when k|cb−ad| ≤ had. At a=0 this requires c=0. Reject negative reference values as inconsistent. Check every individual μ separately and compare coordinate errors against the declared exact rational caps. An unchanged individual shell alone is insufficient.

## B. Cartesian export

Exact rational construction yields the proved four-vector. Rounding four separate outputs to binary64 can change the shell, energy sum and even the sign of a near-null square. Provide a distinct export status, round once under a declared rounding rule and measure export errors from the actual bit patterns. Reject overflow. A downstream guarantee for rounded Cartesian records needs its own checks and budget. The canonical certificate does not transfer automatically.

## C. Experimental conversion

1. Preserve source bytes, identifiers, order, units, provenance and missing-value flags. Distinguish reconstructed objects, tracks, composite jets and truth objects. Determine which fields are authoritative before computing derived quantities.
2. For finite Cartesian inputs interpreted exactly, evaluate E, q = E+pz and μ = E²−px²−py²−pz² before chart division. Require future causality and q > 0. For cylindrical coordinates explicitly distinguish rapidity from pseudorapidity. Transcendental conversion and rounding to a canonical tuple are separate error sources. Record algorithms, precision and rounding, then measure conversion error independently.
3. Reject or quarantine nonfinite, negative-energy, spacelike and inconsistent inputs. Keep an auditable reason and original bytes. An exact null boundary ray needs a separate lossless Cartesian representation outside this chart. Do not clamp negative μ, silently drop objects, replace q by a floor or infer a missing physical mass. Where redundant fields disagree, record the discrepancy against a prespecified uncertainty policy.
4. A decimal tabulated mass is a model assumption. Squaring it does not reproduce a measured object's invariant square in general. A declared alternate mass assignment creates a new reference sample. Keep its provenance and account separately for that transformation.
5. Report counts, rejected records, boundary bytes, conversion errors and coverage against the entire source. Keep any opaque fallback distinct from certified canonical events. A certificate relative to the original experimental records would require proving or measuring the combined effects of conversion, compression and export.
