# Reproducing E2.0

Run from the repository root with Python 3.14.10. The measured machine used Windows and an AMD Ryzen 7 7840HS. NumPy 2.5.4, SciPy 1.18.1, Matplotlib 3.11.2 and Zstandard 0.26.0 are pinned with the remaining packages in [requirements-e1.txt](../requirements-e1.txt).

```powershell
py -3.14 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-e1.txt
$env:PYTHONPATH = 'python'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python -m pytest python/tests -q
.venv/Scripts/python benchmarks/e1/e2_run.py --smoke --out results/e2/work/smoke
.venv/Scripts/python benchmarks/e1/e2_run.py --out results/e2/work/reproduction
.venv/Scripts/python benchmarks/e1/e2_report.py --out results/e2/work/reproduction
```

The benchmark uses seed 1701, the original seven event categories and multiplicities 2, 4, 8, 16, 32 and 64. The five physical tolerances are 0.01%, 0.1%, 0.5%, 1% and 5%. The multiplicative energy-coordinate bound is 101/100 in either orientation, and the absolute angular caps are 1/1000 on both axes. For a JSON corpus in the same chart, the CLI accepts these options through the shared E1 argument parser.

```powershell
.venv/Scripts/python -m physcompress.e2 compress --help
.venv/Scripts/python -m physcompress.e2 decompress input.pc decoded.json
.venv/Scripts/python -m physcompress.e2 verify --help
```

The runner emits actual `.pc` files by tolerance under the output's `work` directory, reads them from disk and verifies the decoded events. Timings use one pass without warmup. The benchmark checks its 600 process-CPU-second budget between method/tolerance blocks. Each adaptive tree fit checks a 0.5 process-CPU-second allowance at iteration boundaries, with a 100-iteration SLSQP limit or 256 greedy increments. Published totals came from the main pass and an additional same-configuration `--control` pass for the matched noescape case. The unified command above runs all methods and verifies prior control sizes. Timing-dependent solver exits can change some E2 widths and file sizes across runs. Timer details are recorded in [run.json](../results/e2/run.json).

## Packed v3 format

The PHYC header carries version 3, counts, binary64 centers and scales, reserved zero fields and a file CRC. Each event starts with its mode and particle count. Raw records contain ordered binary64 triples. Scalar and tree records add one flag byte indicating local scales and a shared-direction mapping. A shared mapping stores its vertex count and one packed vertex index per particle. Tree records store one packed parent index per nonroot vertex. Root index zero and the validated parent chains determine traversal order. Identity is the original particle position.

Fields follow in log-energy, x, y order. A field stores its width tag, the signed one-byte local angular exponent per quantized coordinate when local scales are enabled, the packed coordinate bits, then the binary64 escapes in field order. Width tags represent one uniform width, a uniform width plus a bitmap, all escapes, or packed six-bit per-field widths. Zero-bit quantization yields a bin midpoint at the center. Exponent −128 selects the corresponding global scale, and other exponents select centered power-of-two ranges. An angular escape stores an absolute vertex coordinate, including on nonroot tree vertices. Energy escapes store the original positive energy coordinate. One standard Zstandard frame can wrap the complete inner file.

The tree is rooted at the first unique direction and Prim ties resolve by parent index then vertex index. Exact dyadic differences of the binary64 inputs are quantized by rational bin arithmetic. Exact dyadic reconstruction accumulates absolute vertex values along the chosen parent order, then converts each vertex coordinate once to binary64. A single decoded direction is copied to every particle mapped to it. The decoder validates the checksum, counts, flags, tags, padding, tree and finite coordinates. Acceptance compares the original and actual decoded data using the unchanged Fraction-based verifier.
