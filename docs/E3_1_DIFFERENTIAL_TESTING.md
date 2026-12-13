# E3.1 differential verification

The oracle is the E3.0 release at 6707c9681a861bc3d0da1e0f1e2ba116fb2c7f95. [Source manifest](../results/e3_1/manifests/reference.json) and [comparisons](../results/e3_1/golden/comparison.csv) separate reference identity from test outcomes. The audit matched 39 source hashes and 34 frozen files.

- The 24 canonical cases exercise v4 and PX5 decoding, including the five v4 mass tags, raw escapes, global, local, shared and tree representations and PX5 origins, predictors and layouts. Acceptance and exact maxima matched. The independent oracle uses Fraction on the actual decoded words.
- Eight AT1 cases and two PCS1 files cover the container boundary. Blank canonical verdicts on containers indicate a different check. Compare identities, auxiliary fields, ordering and canonical words at the applicable layer. Python retains container orchestration.
- The interoperability run includes 128 seeded eight-point events plus four boundary events, 1,029 points overall. Both scalar and fast writers produced the same 6,523 bytes as their Python counterparts. Lossless row, column and shuffled AT1 output matched. Cancellation interrupted the native child without publishing output.
- Windows Release exercised 4,092 finite random arithmetic iterations, 128 Cartesian subsets, 500 cache comparisons and five adversarial checks. Ten deterministic malformed cases and 4,096 mutation attempts include repaired checksums to reach deeper parsing. No sanitizer findings occurred within the tested scope.

See [test logs](../results/e3_1/logs/) for platform runs and [reproduction](E3_1_REPRODUCIBILITY.md) for commands. Every timed encoding was independently checked, including warm-ups. Comparisons cover the measured input words and execution environments. They do not prove universal equality of platform math libraries.
