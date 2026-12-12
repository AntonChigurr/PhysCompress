# E2.2 protocol compliance

## Freeze and provenance

The accepted commit and initial local HEAD were both `ae23503e5c89b3d1d37b869a7f63d02c59a14a2e`. The [frozen protocol](E2_VALIDATION_PROTOCOL.md) and production inputs remained unchanged. The [freeze manifest](../results/e2_2/manifests/freeze.json) records SHA-256 values for the codecs, optimizer, verifier, generator, guarantees, profiles, Lean sources and build inputs, plus the environment and all applicable pinned dependencies. The host was JARVIS, Windows 11, AMD64 Family 25 Model 116, 16 logical CPUs, 16,309,932,032 bytes of RAM and Python 3.14.10.

The working directory already contained the untracked E2.2 runner, freeze script, manifest and a running held-out job. This validation retained that job. Its initial freeze records the accepted HEAD and the generated held-out manifest. The runner was extended for large event-level parallelism, solver logging and deadline enforcement. No production code, candidate grid, solver parameter, profile or prior result changed. The earlier unopened status relies on the frozen protocol and repository history. This session could not independently observe the first opening of seed 3701.

| Corpus | Seeds | Events | Particles | Distinct pairs per stream | Raw bytes | Raw + Zstd | Comparison seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Held-out | 3701 | 42 | 882 | 18,669 | 21,361 | 20,498 | 1657.27 |
| Large | 67021–67024 | 168 | 7056 | 302,232 | 170,041 | 163,661 | 2144.90 |

The canonical SHA-256 hashes are recorded alongside the seed groups, category, multiplicity and ordinal of every event.

- [Held-out](../results/e2_2/manifests/heldout.json) `8ed776fabd7a2c8a0ec4f4507fa4a91894f81d305c89c3456aa16ede5fdd4180`
- [Large](../results/e2_2/manifests/large.json) `8e2f506844ea6d0fe2c6452ca1ae4b926e0b462aace28d77864722312a6e0e51`

The original generator ran once with multiplicities 2 through 64 by powers of two and four times with 4 through 128. Each call supplied all seven categories in archived order. The generator received the authorized seed through the validation split. No event was excluded.

## Methods and checks

- The archived control uses the frozen axis+zstd profile for each tolerance. Each scale treatment includes global, local and shared scalar, uniform, greedy and convex tree, scalar hybrid, nonconvex hybrid and convex hybrid. Event-v2 has its original fallback behavior. Both E2.1 hybrid controls retain the same partial escape opportunities.
- Selection minimizes complete inner record size. The tie order is global, local, shared, uniform, greedy, convex, raw within the allowed set. Only the compact nonconvex hybrid entered the hypotheses. All streams used the archived wrapper at level 3 with checksum. Every endpoint compares complete on-disk lengths.
- The original energy factor 101/100 and both angular caps 1/1000 apply at 0.01%, 0.1%, 0.5%, 1% and 5%. The decoder checks finite values, positive energies, event lengths and framing. Original and reconstructed particles are paired positionally within ordered events. This format carries no independent particle identifiers.
- Each complete pass read both encodings independently from disk. The unchanged Fraction verifier checked every distinct pair, including exact handling at zero, and each coordinate. Large verification dispatched one event per task and restored corpus order. Strict length checks covered every event. Retained-file audits also checked escape masks, raw and escaped binary64 values, deterministic selection, wrapper equivalence, lengths and digests.
- All 190 configurations per corpus had four identical file hashes and zero violations. Each full pass covered 3,547,110 held-out and 57,424,080 large pair checks across files. Exact maxima appear as fractions in the summary and event CSVs. [Held-out checks](../results/e2_2/heldout/checks.csv) and [large checks](../results/e2_2/large/checks.csv) include complete raw record sizes.
- Across the 95 bare method/tolerance combinations per corpus, 157 held-out raw records consumed 78,497 bytes including framing. The large equivalents were 584 and 646,024. Partial escapes consumed 20,080 and 153,520 bytes respectively. These totals count repeated representations across methods. They are not independent event counts.

## Timing and exceptions

One warm-up and three measurements ran for every file. The benchmark used single-thread BLAS, one held-out process and 16 large workers. Largest events were scheduled first on large while output order stayed fixed. Both comparisons completed within 3,600 seconds. The largest median peak RSS values were 107,532,288 and 4,100,345,856 bytes. The latter sums worker high-water marks. Timing caveats and supplemental measurements are described in [limitations](E2_2_LIMITATIONS.md).

The 0.5 CPU-second solver check occurs at iteration boundaries. The greedy status also covers exhausting its iteration or update rules. Budget returns triggered the frozen alternatives. Across all four passes, two scale treatments and five tolerances, the corresponding chosen fixed-tree records were as follows.

| Corpus | Status | Occurrences | Record bytes | Whole raw |
|---|---|---:|---:|---:|
| Held-out replay | Greedy budget | 632 | 231376 | 0 |
| Held-out replay | Convex CPU budget | 236 | 127002 | 0 |
| Large timed | Greedy budget | 3704 | 2135736 | 0 |
| Large timed | Convex CPU budget | 2090 | 1725956 | 0 |

Held-out solver statuses came from a separate four-pass replay because the running job retained only aggregate solver times. All replayed fixed-tree files matched the original hashes. Exact timeout histories may differ. See [held-out](../results/e2_2/heldout/solver_summary.csv) and [large](../results/e2_2/large/solver_summary.csv) breakdowns. No precision failure escaped verification, no file was missing and no configuration was incomplete.

The Windows Lean build initially failed because the existing Mathlib package link targets WSL. The repository verification script succeeded inside WSL with 6,644 build jobs, 198 baseline plus 133 additional named statements and 604 kernel reports. All 331 named theorems were preserved. The pinned Python suite passed 65 tests. [Lean audit](../results/e2_2/manifests/lean-audit.log) · [Python tests](../results/e2_2/manifests/python-tests.log).
