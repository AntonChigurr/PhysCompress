# Reproduce E1.0

Use Python 3.14.10. On Windows and PowerShell, from the repository root:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements-e1.txt
$env:PYTHONPATH = "python"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
.venv/Scripts/python -m pytest python/tests -q
.venv/Scripts/python benchmarks/e1/run.py --smoke --out results/e1/work/smoke
.venv/Scripts/python benchmarks/e1/run.py
.venv/Scripts/python benchmarks/e1/plots.py
.venv/Scripts/python benchmarks/e1/run.py --split validation --profiles results/e1/profiles.json --smoke --out results/e1/validation
.venv/Scripts/python benchmarks/e1/report.py
```

On Linux use `.venv/bin/python` and set the environment variables with `export`. The Linux workflow runs pytest and the smoke benchmark. The existing Lean workflow builds the unchanged proofs independently.

The recorded benchmark ran on Windows 11 build 26300, on the AMD Ryzen 7 7840HS with 16 GB installed memory. The Windows Python environment already supplied NumPy, SciPy and Matplotlib. A local virtual environment added the pinned pytest and Zstandard packages. WSL exposed Python 3.14.4 without pip. The benchmark used CPU execution.

A minimal JSON input file contains arrays of events, for example `[[[1.0,0.0,0.0],[1.0,1.0,0.0]],[]]`.

```powershell
.venv/Scripts/python -m physcompress compress event.json event.pc --method phys+zstd --epsilon 1/100
.venv/Scripts/python -m physcompress decompress event.pc restored.json
.venv/Scripts/python -m physcompress verify event.json event.pc --epsilon 1/100
```

The actual temporary binary files live under an ignored `work` directory. Their aggregate and per-event records, fitted profiles, and figure data are the reproducibility artifacts. Preserve the thread settings for timing comparisons. Small run-to-run timing changes are expected. The profiles are frozen before validation, and the held-out split is inaccessible through the E1 benchmark.
