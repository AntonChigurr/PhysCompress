# Reproducing E2.3.3

Start from the results commit in a separate checkout. Use the project root, Windows x64, Python 3.14.10, the pinned Lean toolchain and the [frozen environment](../results/e2_3_3/manifests/freeze.json). The manifest lists the entire local environment. The project requirements cover the runtime imports. The [protocol commit](https://github.com/AntonChigurr/PhysCompress/commit/ffe1f3453b2603fb92d1a4d824f390dfff73fc20) predates sampling and contains the generator. The results commit adds the runners. Each stage checks frozen source hashes normalized to LF. Use a quiet host and run these commands one at a time. Re-execution overwrites measurement CSVs and figures in this checkout.

```powershell
py -3.14 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-e1.txt
$env:PYTHONPATH = "python"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
.venv/Scripts/python benchmarks/massive/isolated.py stress
.venv/Scripts/python benchmarks/massive/shared.py stress
.venv/Scripts/python benchmarks/massive/isolated.py generalization
.venv/Scripts/python benchmarks/massive/shared.py generalization
.venv/Scripts/python benchmarks/massive/validation_report.py
.venv/Scripts/python -m pytest python/tests -q
wsl.exe bash -lc 'export LEAN_NUM_THREADS=3; bash scripts/verify.sh tmp/e233/lean.log'
```

To rebuild tables and figures only, run validation_report.py against the committed CSVs. The isolated stage starts each clock and writes compact JSON to tmp/e233 under the corpus name. Compare its SHA-256 with the corresponding [manifest](../results/e2_3_3/manifests/). Transcendental rounding, optimizer libraries and frame versions can vary across platforms. Compare input hashes first. Never pool reruns with this sample.

## Reading the artifacts

Each [stress](../results/e2_3_3/stress/) and [generalization](../results/e2_3_3/generalization/) directory contains the following files.

- isolated.csv records in-memory wrapped production calls. runs.csv records real files by scope, percent, method, wrapper and repetition. The final disk files remain under tmp/e233. Each write is read back and decoded before reuse. Rep 0 is warm-up. The runners require identical SHA-256 digests across all four passes and equality with the isolated files. The SM controls use their own headers.
- summary.csv contains sizes, digests, exact verdict counts, medians and sections for each file configuration. Section lengths describe the inner file. Wrapper delta includes all frame effects. Assembly for SM controls includes encoding and float32 fallback checks. Seconds exclude disk readback for decoding. Verification includes ordinal and bit checks plus collecting event fields. Error maxima are displayed in binary64 after exact decisions.
- events.csv describes inner records once per method. Each wrapped file expands to the same inner bytes. Missing section entries contribute zero. paired.csv joins scalar and default by original event ordinal. comparisons.csv includes wrapper endpoints and bare record statistics. strata.csv groups bare records, excluding the common header. selection.csv lists positive mode counts. Omitted modes have frequency zero.
- passes.csv records shared elapsed time, direct subset checks and peak working sets in bytes. search.csv records fixed candidate diagnostics. event_search_s repeats across methods on a given event. charges.csv sums fixed search times within each pass before taking medians. profile.csv holds supplemental instrumented seconds. capacity.csv and throughput.csv distinguish estimated search rates from measured production rates.
- [Figures](../results/e2_3_3/figures/) share stems with their data tables. Separation bins zero, tiny, close and wide follow the [protocol](E2_3_3_VALIDATION_PROTOCOL.md). The error figure plots event maxima. Only the two isolated wrapped encoders have directly comparable production rates.

The worker pool is closed before switching corpora. The two-hour budget starts before input preparation. Monitor elapsed seconds, stop at the deadline, preserve checkpoints and label missing configurations INCOMPLETE. An interrupted run cannot be summarized as a completed experiment.
