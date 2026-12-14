# Reproducing E2.4.2-B

Registration commit 52d9276f44d7c5dd184316359e8587f37db775a2. SHA-256 of [plan.json](../results/e2_4_2_b/manifests/plan.json) is e33ea0b3b3f83ff20ae46ea3dbfc805d7477766937ec6077ac2d0babb98988d4. Use LF-normalized source hashes, exact binary hashes and pinned compiler and packages in that plan. See [the external build](E3_3_REPRODUCIBILITY.md) and [transport](E2_4_2_A3_TRANSPORT.md). No new dependency is required for core use.

## Offline results

From the repository root with Python 3.14, the recorded Matplotlib and NumPy, run in a disposable checkout to regenerate the [tables](../results/e2_4_2_b/statistics/) and [figures](../results/e2_4_2_b/figures/).

```bash
export PYTHONPATH=python:.
python -m benchmarks.b42.reconcile
python -m benchmarks.b42.report
```

Records 000 through 199 are the scientific results. Suffix t0 is warmup and t1 through t3 are timing repetitions. Join to the plan in list order. Each gzip record includes input and output digests, sizes, nested counters and diagnostics. The ledger binds all 208 records. The local check also reread all 2,080 actual outputs. No ROOT or compressed binary collection is required for offline analysis.

## Original execution trace

The manager used the existing Ubuntu WSL environment and the complete CERN client listings and cached indexes identified by sample.py. Before screening, create tmp/b42 and the results subdirectories. The original screen used the committed prior run list and the indexed frame. The commands below document the original sequence in a clean research workspace. Do not regenerate a new independent sample from these exposed runs.

```bash
source ~/e33/bin/activate
export PYTHONPATH=python:.:$HOME/e33/build/python
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -m benchmarks.b42.sample --frame
python -m benchmarks.b42.sample
python -m benchmarks.b42.worker
python -m benchmarks.b42.register
# Registration committed, pushed and verified using git ls-remote origin refs/heads/main
python -m benchmarks.b42.execute 52d9276f44d7c5dd184316359e8587f37db775a2
# Same invocation after the operational interruption
python -m benchmarks.b42.execute 52d9276f44d7c5dd184316359e8587f37db775a2
python -m benchmarks.b42.reconcile --local
```

The acquisition runner intentionally checks the original deadline and registration tracking ref. A later full replication needs a separately recorded execution budget and historical registration check. Preserve the published plan and science hashes. The committed results are the evidence for this run. Raw downloads are never required to recalculate its bootstrap.

## Regression

Local Windows offscreen pytest covered python/tests and studio. All seven release CTest groups passed, as did eight optional WSL checks via benchmarks.e33.optional. Registration CI passed [Lean](https://github.com/AntonChigurr/PhysCompress/actions/runs/49181504523), [Python](https://github.com/AntonChigurr/PhysCompress/actions/runs/49181504478) and [native](https://github.com/AntonChigurr/PhysCompress/actions/runs/49181504518). Lean reported 198 baseline and 227 additional theorem statements and 797 kernel reports.
