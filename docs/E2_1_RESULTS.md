# E2.1 development experiment

At the primary 1% tolerance, the compact scalar/tree hybrid produced **5,373 bytes**, compared with **11,739 bytes** for E1.0-A and **5,387 bytes** for the compact scalar-only hybrid. The 54.23% historical improvement exceeds the original provisional 10% target. The matched gain from adding tree candidates was 14 wrapped bytes (0.26%). The hybrid chose 31 global scalar records, six local scalar records, and five uniform tree records. It had zero whole-event fallbacks, compared with one in the scalar-only hybrid.

At 0.01% and 0.1%, the hybrid produced **7,685** and **6,510** bytes, respectively. The scalar-only hybrid produced **9,561** and **7,751** bytes, yielding exploratory reductions of **19.62%** and **16.01%**. These results motivate the separate strict-tolerance hypothesis in the frozen validation protocol. At 1%, the fixed-record compact-exponent rewrite saved one byte in both hybrid policies with decoded coordinates held fixed.

The convex variant tied the default hybrid in wrapped bytes at four tolerances and cost one extra wrapped byte at 0.5%, where it saved one bare byte. It added 7.71 seconds to the median 1% encoding time. Convex allocation therefore remains optional. The benchmark independently verified all 760 complete files across warm-up and measured passes, covering 31,920 decoded event instances with zero physical or coordinate violations.

The benchmark uses the original seed 1701 development corpus of 42 events and 882 particles, with 0.01%, 0.1%, 0.5%, 1%, and 5% relative physical tolerances. The primary tolerance is 1%. The two tighter tolerances are exploratory. All selected records use the same coordinate caps, escape options, and independent Fraction verifier. The independent evaluation datasets remain unopened.

[Complete-file tables, metadata ablation, mode selections and median times](../results/e2_1/tables.md) · [Aggregate CSV](../results/e2_1/summary.csv) · [Paired event CSV](../results/e2_1/events.csv)

## Accounting and comparison

The archival event-v2 control is rerun with its archived profiles. The strongest fixed methods are selected separately per tolerance and wrapper state from the registered scalar and tree modes. The two scalar/tree hybrids and scalar-only hybrid each choose the shortest complete inner event record among their verified options. The dedicated raw fallback is present for every event. All complete files are written and then reread and independently verified. The reports expose headers and checksums, event framing, tree parents, shared vertex maps, local exponents, bit widths, packed payloads, partial escapes, raw fields and the net Zstandard frame delta. File measurements and paired unwrapped record lengths are reported separately.

Each configuration uses one warm-up and three measured passes. The published sizes and per-event choices are from the last measured pass. The reported encoding time adds the measured candidate-generation passes required by the policy and the measured selection, serialization and wrapping stage. The benchmark caches each method's candidate pass for reuse by comparison policies. Decode and exact verification times come from each actual serialized file. All reported time values are medians of the three measured passes. Solver runtime is measured in process CPU seconds. Encoding, decoding and verification are wall-clock measurements. The solver retains the E2.0 half-second process CPU limit per adaptive event.

The compact exponent ablation uses the same per-axis encoding opportunity in both scalar and tree records. The two flags occupy bits in an existing event tag byte. An axis with at least two quantized fields and a common exponent stores one signed byte, while an axis with differing exponents keeps literal bytes. Repeating the complete candidate comparison under literal scales measures the effect of the representation and any resulting change in the selected record. A wrapped-size gain can differ from the removed scale bytes because the Zstandard frame covers the whole file.

The fixed-record ablation additionally rewrites only the exponent fields and corresponding tags in the measured literal files. It preserves every mode, quantized value, escape and parent index, and compares decoded output for equality. This gives the metadata-only effect with the earlier record choices fixed. [Fixed-record metadata CSV](../results/e2_1/fixed_record_metadata.csv)

[Complete-file figure](../results/e2_1/figures/01_complete_bytes.svg) · [1% paired comparisons](../results/e2_1/figures/02_paired_events_at_1pct.svg) · [Scale costs](../results/e2_1/figures/03_scale_bytes.svg)

## Reproduction

From the repository root, use the pinned Python 3.14.10 environment and dependencies in [requirements-e1.txt](../requirements-e1.txt). The published run used Windows on AMD Ryzen 7 7840HS, with one BLAS thread. A bounded smoke test uses the two smallest multiplicities and the primary tolerance.

```powershell
$env:PYTHONPATH = 'python'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python -m pytest python/tests -q
.venv/Scripts/python benchmarks/e1/e21_run.py --out results/e2_1
.venv/Scripts/python benchmarks/e1/e21_tables.py --out results/e2_1
.venv/Scripts/python benchmarks/e1/e21_metadata.py --out results/e2_1
.venv/Scripts/python benchmarks/e1/e21_figures.py --out results/e2_1
.venv/Scripts/python -m physcompress.e21 --help
```

Run the formal build and export in WSL or Linux with the project's pinned Lean toolchain and Mathlib.

```bash
lake exe cache get
bash scripts/verify.sh docs/E2_1_BUILD.log --export-e21
```

[Semantic audit](E2_1_SEMANTIC_AUDIT.md) · [Limitations](E2_1_LIMITATIONS.md) · [Frozen validation protocol](E2_VALIDATION_PROTOCOL.md)
