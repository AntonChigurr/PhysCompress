# Reproducing E2.2

Use a fresh checkout of the E2.2 results commit on the declared Windows host. Keep a copy of the published CSVs before rerunning. These commands overwrite benchmark outputs. The benchmark compares the production files against `ae23503e5c89b3d1d37b869a7f63d02c59a14a2e`, checks every applicable pin in `requirements-e1.txt` and writes local input hashes before calling the generator. A later checkout records a different local HEAD.

Use Python 3.14.10 in the pinned Windows virtual environment. From the repository root in PowerShell, set up the environment and check the Python implementation.

```powershell
$env:PYTHONPATH = 'python'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python.exe -m pytest python/tests -q
```

Run the held-out comparison in one terminal.

```powershell
.venv/Scripts/python.exe benchmarks/e1/e22_run.py heldout
```

Once its canonical input exists, run the two supplemental held-out commands in separate terminals with the same environment. These independent replays supply direct production timings and solver status detail. They do not enter the endpoint comparison.

```powershell
.venv/Scripts/python.exe benchmarks/e1/e22_standalone.py heldout
.venv/Scripts/python.exe benchmarks/e1/e22_diagnostics.py
```

Run the large comparison after the held-out benchmark completes.

```powershell
.venv/Scripts/python.exe benchmarks/e1/e22_run.py large
```

After the first large tolerance completes, run the additional direct 1% timing in another terminal.

```powershell
.venv/Scripts/python.exe benchmarks/e1/e22_standalone.py large
```

Enforce a one-hour wall limit from each corpus launch, including supplemental jobs. The original launcher used a 3,600-second process wait. The large process pool also stops dispatching at a 3,590-second deadline. Allow only completed tolerance blocks into the report. Never combine files from separate runs. The Windows multiprocessing pool needs 16 worker slots. All workers inherit single-thread BLAS settings. Solver budgets use process CPU time, so marginal optimizer outcomes and exact timings can vary across machines.

After the runs, check the retained files, rebuild the tables and figures, and run the Lean audit. The local Lean package link resolves inside WSL.

```powershell
.venv/Scripts/python.exe benchmarks/e1/e22_check.py heldout large
.venv/Scripts/python.exe benchmarks/e1/e22_report.py
wsl.exe bash -lc 'bash scripts/verify.sh tmp/e2_2/build.log'
```

Use ordinary Python with assertions enabled. The complete streams under `tmp/e2_2/<corpus>/<tolerance>/` retain the last repetition. The tracked summary stores SHA-256 for warm-up and all measured files in chronological order. The check script compares the retained bytes, verifies wrapper equivalence, reads escape masks, checks binary64 restoration, checks candidate choices, and labels the event-v2 modes from the actual tags. Independent Fraction checks run inside the benchmark on every file read back from disk.

## Reading the tables

- The manifests give the original configuration and the effective seed list and multiplicities separately. Each group uses the archived validation split with its seed replaced by the authorized seed. Ordinals and corpus event indices are zero-based. The raw hash covers the complete PCRW file including framing and checksum.
- Each summary row describes one file. Byte components describe its inner stream. Adding the signed Zstandard delta gives the complete size. Raw ratios divide the indicated reference size by actual bytes. Savings use control minus candidate, divided by control for percentages. Scalar and event-v2 comparisons match wrapping.
- Each event row covers one unwrapped record. Paired deltas use method minus control, so negative values favor the method. Counts in modes and paired tables refer to events. Escape counts are serialized binary64 fields. Shared directions can serve several particles. The checks table includes raw record framing. The raw column in the summary counts only the lossless payload.
- Timing columns use seconds. Candidate time sums measured fixed-method generation passes used by the policy. Cached encoding covers selection, serialization, wrapping when applicable and file write. For event-v2 the generation pass already includes serialization. Encode time is the median of per-run totals. Separate column medians need not add. Decode includes the read. Verification covers the unchanged Fraction checks. Optimizer time sums solver CPU seconds. Peak RSS is the median process high-water mark, summed over the parent and workers for large. This sum is an upper bound on concurrent resident memory. Supplemental standalone rows time production encoding, wrapping and writing directly.
- Solver JSON lines contain tolerance, repetition (zero is warm-up), compact flag, fixed method, event index, solver status, solver CPU seconds, chosen record bytes and kind (0 raw, 1 scalar, 2 tree). Held-out replay adds the complete bare digest. Solver summaries group these rows by repetition and status. Large verified JSON lines contain tolerance, repetition, method, bytes, SHA-256, encode, decode, verification and elapsed seconds.
- Every numbered figure has a matching CSV of plotted series and coordinates. Figures 4 and 5 use aggregate record bits divided by total particles in each stratum. Figure 7 plots one maximum per event normalized by its allowed tolerance. Figure 10 takes the development reference from the archived E2.1 summary.
