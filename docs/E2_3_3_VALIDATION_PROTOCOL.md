# E2.3.3 independent synthetic validation | preregistration

Base 29974cb9e7484d747a0f29364f7aa333d0a788fc. The accompanying [freeze](../results/e2_3_3/manifests/freeze.json) pins sources (SHA-256 after LF normalization), environment and dependencies. The [generator](../benchmarks/massive/independent.py) defines exact draw order and arithmetic. Publish this commit before sampling. Keep every event. No development observations enter this experiment. No algorithm changes, replacements, tuning or reranking. Any fix needs a new protocol.

## Inputs

Independent Python Random streams. U denotes continuous uniform sampling via uniform(), L(a,b) denotes 2^U(a,b). GeV and GeV². Hash the canonical input arrays as compact Python JSON without terminal newline.

A (stress, 58231) crosses eight ordered categories with n=2^j for j=1..7 and c=0 massive or 1 mixed (odd zero-based ordinals massless), 112 events and 4064 particles. Default q=L(-1,7), x,y independent U(-1,1), positive mu=.019 or L(-18,4) when zero-based category index plus j plus c is odd (varying). Apply overrides before masking masses.

- Separated uses evenly spaced unit circle directions with uniform random phase.
- Clustered uses alternating centers (0,0), (.3,0) plus independent uniform offsets ±.003.
- Near uses (.75,-.5) with independent uniform offsets ±1e-6 and mu=1e-18 times either one or varying U(1,3).
- Shared cycles blocks of four over x=0,.25,.5 with y=0.
- Energy uses q=L(-300,300).
- Unequal uses mu=L(-400,400).
- Outside replaces the first triple by (1e-80,1e80,-9).
- High uses mass 100 or varying U(40,200), squared for mu.

B (generalization, 68231) crosses n=2,4,8,16 with massless, massive and mixed (same masking) and six draws j=0..5 each, 72 events and 540 particles. Same default q. Even j uses independent broad U(-1,1) slopes. Odd j uses a common random center with independent U(-.7,.7) components plus independent per-particle U(-.2,.2) offsets. Positive mu=.019 for j<3 and L(-12,2) otherwise. No separation conditioning. Neither corpus models a measured collision population.

## Methods and decisions

Run epsilon in order 1%, .01%, .1%, .5%, 5%. At each of the first three separately for each corpus PASS iff 10*(S-H)>=S where S and H are complete wrapped scalar-hybrid and hybrid bytes. Report 100*(S-H)/S. Otherwise FAIL for completed valid comparisons. Missing evidence is INCOMPLETE. Last two descriptive only. No pooling. Engineering requires zero violations and complete reconciliation. Invalidate any affected configuration and report defects.

Use E2.3.2 SM64, SM32 with verified whole-event fallback and exact dense masses, and v4 scalar-global/local/shared, scalar-hybrid, tree-uniform/greedy/convex, hybrid and hybrid-convex. Measure each bare and Zstandard level 3 single frame with content size and checksum. V4 uses identical mass coding and escapes, compact Context.uniform_plans (profile energy and angular widths 10,13,16,20,25,32), joint 24 and 32, unchanged solver rounding and +1, up to three repairs, 32 solver steps, tree limit 256 and SLSQP limit 16. Use stable shortest verified event record, scalar order above then uniform and greedy for default, convex added only for diagnostics, raw last. No wrapper-aware selection.

Read back and independently decode every file, check metadata, CRC, sections against inner length and wrapped bytes by actual length and exact unwrapping. Strict ordinal alignment, counts, binary64 mu words and escape checks. Unchanged Fraction verifier on every unordered pair requires absolute cross error <= epsilon times reference including zero, q ratio in [100/101,101/100], both slope errors <=1/1000. Audit all subsets via Cartesian sums for n<=8 once per distinct input/output and tolerance (reuse identical reconstructions), MassiveTree.subset_bound for larger events. Separate input pairs, configuration checks and repeats.

Report paired bare record differences S-H, signs, median, sums and selection frequencies. Group by n, category, composition, largest/smallest positive mu (none, 1, (1,1000], >1000), minimum Euclidean slope distance (0, (0,1e-5), [1e-5,.01), >=.01). Exclude only A near for secondary sensitivity at every tolerance, freshly search retained events and assemble and wrap both whole files.

## Timing

Local Ryzen 7 7840HS, 16 GB class, CPU only, single-thread BLAS, at most four simultaneous workers. Limit 7200 wall seconds per corpus including isolated timing and shared runs. Preserve completed measurements on timeout and label unfinished configurations INCOMPLETE. One warm-up then three measured passes, median perf_counter seconds, require stable bytes. First time production encode including final verification in memory at 1% wrapped sequentially (scalar-only then default) without competing workers. Compare hashes to shared runs. Then share candidate generation per event across policies with unchanged verification cache and parallelize independent jobs. Charge summed fixed-method diagnostic seconds separately from shared elapsed, assembly, wrapping, file decoding and exact verification. Report solver times, rates and process peak working sets with sum of worker peaks as aggregate upper bound. Supplemental 1% cProfile sample of first event per n through 32 for component attribution, outside timed repetitions. Capacity estimates use measured search seconds by n. No extrapolation to external data.
