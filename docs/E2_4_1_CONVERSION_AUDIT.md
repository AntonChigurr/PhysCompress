# Conversion and exception audit

Use t = pt/1000, z = t sinh η, μ = (m/1000)², E = √(t² + z² + μ) in GeV conventions. For z < 0 compute q = (t² + μ)/(E − z), otherwise E + z. Divide t cos φ and t sin φ by q for x and y. These formulas use pseudorapidity even for massive jets. Export with r = q(x² + y²) + μ/q, pz = (q − r)/2, transverse components qx,qy, η = asinh(pz/pT) and atan2 for φ.

All 6,709 rows had finite fields, positive pt and in-range azimuths. [Exceptions](../results/e2_4_1/research_pilot/issues.csv) cover 459 negative jet mass words in 347 events and 80 muons without m or E in 77 events. Their intersection contains 32 events. A negative stored mass is unsupported regardless of its possible signed convention. Squaring it would erase information. No other conversion exceptions occurred. All 392 affected events retained their 3,275 objects in 52,080 native kinematic bytes plus shared metadata. Eligible shares were 60.8% of events, 51.18% of objects and 51.34% of native kinematic bytes.

Arb at 160 bits encloses evaluations from the exact source and output words. Rounded canonical coordinates approximate the source. [External measurements](../results/e2_4_1/research_pilot/external.csv) give maxima of absolute error estimates, relative for q and positive pair references. These diagnostic floats are distinct from the interval decisions.

PX5 fast at 1% | μ GeV² | q relative | slope absolute | pair relative
---|---:|---:|---:|---:
Source to canonical | 5.22e-14 | 1.09e-16 | 7.04e-15 | 5.27e-15
Canonical compression | 0 | .005427 | .0009763 | .00999482
Export | 5.22e-14 | 5.40e-16 | 4.10e-14 | 5.35e-15
End to end | 0 | .005427 | .0009763 | .00999482

For every eligible event require exact original binary32 mass recovery, both directed q ratios ≤1.01, each slope difference ≤.001 and |ΔC| ≤ εC on each original and exported pair. An indeterminate ball comparison or failure triggers lossless whole-event rerouting. All 41 audited configurations had zero failures and zero unresolved events. No new Lean certification of the implementation is implied.
