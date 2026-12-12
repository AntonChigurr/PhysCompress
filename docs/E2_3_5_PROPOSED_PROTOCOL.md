# Proposed E2.3.5 independent validation

**Proposal only. No independent sample has been generated.** Publish the implementation of the generator, complete dependency manifest, codec hashes and final signed-off protocol in a dedicated commit before drawing any event. Do not inspect partial samples to adjust any threshold, algorithm or distribution. Any defect and repair require a separate protocol.

## Frozen development choice

Use experimental.py SHA-256 b135157609bb0de71040c572a592e1c917690c8f35aece3cbe971f5e77696be9 after LF normalization. Run encode with style fast, strategy discrete, pred 0, shared False, layout 2, size 64 and portfolio False. Matched PX5 scalar changes only style to scalar. Also run unchanged v4 scalar-hybrid and hybrid from d6aecdf65b0d43ed8f29daccf27e94c57915bc54 with 32 steps. No oracle selection, precomputed file guard or adaptive wrapper choice in primary timings. Compare complete bare and Zstandard level-3 files with checksum and content size. Require stable hashes.

## Future inputs

Use separate Python Random instances. L(a,b) is a power of two with uniform exponent. Default q=L(−2,8). Each default event uses independent slopes uniform ±1.2 or a common center uniform ±.75 per component and independent uniform offsets ±.18, alternating by repetition. No rejection based on separation. All coordinates are binary64. Preserve generated order.

- Ordinary seed 88251. Cross n=2,4,8,16 with 80 repetitions, 320 events. Alternate repeated .019 and individual L(−15,3) positive μ in successive pairs of repetitions.
- Mixed seed 88252. Cross the same n with 24 repetitions for each of all zero, all massive and alternating zero/positive μ, 288 events. Use the ordinary positive μ rule.
- High multiplicity seed 88253. Cross n=32,64,128 with eight repetitions, 24 events. Use the same positive mass rule with every third ordinal zero. Even repetitions have broad slopes and odd repetitions use two independent local centers with alternating membership.
- Near sensitivity seed 88254. Add two fresh n=32 events per combination of slope offset radius 10⁻⁶ or 10⁻⁵ and μ 0,10⁻¹⁸,.019,10000 to a copy of the high-multiplicity sample. Centers uniform ±.75. Measure near-only, augmented and original streams by actual re-encoding. Do not include near cases in the primary comparison.

## Decisions and resources

The primary endpoint at 1% requires at least 10% wrapped savings against frozen v4 scalar on ordinary events, using 10(S−H)≥S. Runtime separately requires at least 2× median standalone encoding speed versus frozen geometric there. At .01% and .1% require no increase versus frozen scalar on ordinary events as separate secondary endpoints. Also report 10% size and 2× runtime tests separately on mixed and high-multiplicity samples at 1%. Report the incremental geometric effect versus matched PX5 scalar separately at every tolerance. Run .5% and 5% descriptively. No pooling. Report PASS, FAIL or INCOMPLETE independently. No change to these thresholds after exposure.

Decode each stream and independently apply the unchanged Fraction verifier to all unordered pairs, exact zeros, ordinal boundaries, every μ word and every escape. Require q ratio in [100/101,101/100], both slope errors ≤.001 and absolute cross error ≤ ε times reference. Reconcile sections and wrapper bytes. Audit all subsets through n=8 by Cartesian summation. Verify larger cases through the massive subset result. Any violation invalidates the affected configuration. Report distinct input counts separately from repetitions.

Local Ryzen 7 7840HS, 16 GB, CPU only, one BLAS thread, at most four workers. One warm-up plus three measured calls per method, sequential standalone timings without competing work. Include encoder self-check and exclude subsequent independent audit. Cap wall time at two hours per corpus. Preserve finished rows and mark timeouts INCOMPLETE. Stop before any external integration.
