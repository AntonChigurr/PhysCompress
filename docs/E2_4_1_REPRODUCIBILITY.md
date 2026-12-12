# Reproduce E2.4.1

Use a fresh Windows checkout with CPython 3.14.10, curl.exe and the repository's WSL Lean toolchain. Allow room for 267 MB of ROOT files and working outputs. Check disk first. Use a disposable checkout because reruns update timings and manifests. Compare file SHA-256 values with the committed [manifests](../results/e2_4_1/manifests/) before proceeding if the CERN index changes.

```powershell
Get-PSDrive C
py -3.14 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-atlas.txt
$env:PYTHONPATH='python'
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='1'
.venv/Scripts/python benchmarks/atlas/fetch.py
git diff -- results/e2_4_1/manifests
.venv/Scripts/python benchmarks/atlas/load.py
.venv/Scripts/python benchmarks/atlas/pilot.py
.venv/Scripts/python benchmarks/atlas/observables.py
.venv/Scripts/python benchmarks/atlas/checks.py
.venv/Scripts/python benchmarks/atlas/report.py
.venv/Scripts/python -m pytest python/tests -q
wsl.exe bash -lc 'export LEAN_NUM_THREADS=3; bash scripts/verify.sh tmp/e241/lean.log'
```

Keep tmp/e241/outputs through reporting. Cached downloads show zero transfer time. The loader verifies LF-normalized production hashes and selection hashes. The benchmark checks decoded sizes, identities, metadata, exact verification and repeat hashes. Report generation verifies all emitted wrapped hashes against the run summary and checks the observed equality of safe and canonical-only outputs. Compare summary SHA-256 columns against the committed run. Timing and memory are environment dependent. CI uses local test fixtures without CERN network access. Local regression reproduced 201 Python passes, 399 named Lean results and 746 kernel reports.
