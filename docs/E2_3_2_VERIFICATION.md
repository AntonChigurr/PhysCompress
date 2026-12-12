# Independent verification of PHYC v4

[verify_massive.py](../python/physcompress/verify_massive.py) depends on the standard library and the existing exact guarantee type. It has no dependency on the allocator, encoder or its acceptance decisions. Input and actual decoded arrays are validated separately. Position is identity. Compare counts before positional iteration and reject any change of event boundaries or length. Every legal μ has a unique binary64 representation in this profile, so exact equality implies identical mass bits. The decoder supplies the locations of literal fields for an additional bitwise comparison with the source, including signed slope zeros. The physical checks apply regardless of those masks.

Use exact fractions of the supplied binary64 values for q, slopes and μ. For each unordered pair form

    Cij = qi qj ((xi−xj)²+(yi−yj)²) + μi qj/qi + μj qi/qj.

Require |Ĉij−Cij| ≤ ε Cij. When Cij=0 a nonzero reconstruction fails and also increments a separate zero counter. The relative maximum covers positive references. The absolute maximum covers every pair. Check max(q̂/q,q/q̂) ≤ 101/100 and each absolute slope error ≤ 1/1000, unless the caller requests tighter caps. No binary64 tolerance comparisons determine acceptance. The JSON report encodes exact fractions as strings. Structural failures reject the file before any all-subset claim.

## From pair checks to every subset

By the expansion in [E2.3.1](E2_3_1_THEORY.md), the square of the total four-momentum is the sum of the individual μ values plus the sum of cross terms over distinct unordered pairs. Exact equality of μ cancels the diagonal. Applying the triangle inequality and summing the checked cross bounds yields

    |M̂²(S)−M²(S)| ≤ ε (M²(S)−Σᵢ∈S μi) ≤ ε M²(S).

This is the finite-sum argument in `MassiveTree.subset_bound` applied to the observed reconstruction. The output verifier makes no claim that every point in the optimizer's proposed box passes. The accepted Lean results prove the mathematics. They do not machine-verify the Python parser, search or arithmetic implementation.

For n≤8 the benchmark's retained bare files also enumerate all subsets, including the empty subset. The independent calculation constructs E, px, py and pz as four rational numbers for each particle, sums each component first and takes the Minkowski square. It checks the expansion separately on both sides and evaluates both subset inequalities. Wrapped files must unwrap to the corresponding exact inner bytes. The test suite includes the three-unit-shell example with reconstructed slopes (0,0), (1/5,0), (1/10,17/100). Every pair passes the full-pair 1% test but the total square changes by 0.1178, above 0.09.

## Numerical boundaries and evidence

Tree residuals use exact differences of binary64 inputs. The decoder uses rational midpoints and dyadic ancestor sums up to the final conversion. The energy logarithm, exponential and final conversions can round. The exact comparison operates after decoding. Forced literal energies cover values outside the log domain, including tiny subnormals. Local slopes outside the scale range use literal absolute resets. Invalid nonfinite fields and nonpositive q are rejected. Solver infeasibility or a search limit can still leave valid uniform or raw alternatives.

Tests include independent hand-built bytes, malformed lengths, invalid parent links and dictionaries, unused padding bits, valid-CRC coordinate and mass tampering, extreme ratios, positive separations below binary64 squared-distance range, branch resets and legacy files. Both box directions are tested with independently varied endpoint arguments. No physical example establishing upper-pass/lower-fail was found or assumed. The noncorner example tests that a corner minimum is insufficient.

For the smoke audit see [retained stream checks](../results/e2_3_2/manifests/checked.csv), [exact summary](../results/e2_3_2/summary.csv) and [CLI verification](../results/e2_3_2/manifests/cli-verify.json).
