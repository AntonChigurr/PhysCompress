# E2.3.4 | Reproduction

Use a separate checkout of the results commit with Python 3.14.10 on Windows x64, the pinned requirements and Lean environment. From the root run sequentially in PowerShell. Rerunning replaces timing artifacts. The isolated result files are regenerated under tmp/e234. The project requirements pin NumPy, SciPy, matplotlib and zstandard.

```powershell
py -3.14 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-e1.txt
$env:PYTHONPATH = "python"
$env:OPENBLAS_NUM_THREADS = "1"
$env:OMP_NUM_THREADS = "1"
.venv/Scripts/python benchmarks/massive/dev234.py
.venv/Scripts/python benchmarks/massive/screen234.py
.venv/Scripts/python benchmarks/massive/final234.py
.venv/Scripts/python benchmarks/massive/extra234.py
.venv/Scripts/python benchmarks/massive/guard234.py
.venv/Scripts/python benchmarks/massive/diagnose234.py
.venv/Scripts/python benchmarks/massive/report234.py
.venv/Scripts/python -m pytest python/tests -q
wsl.exe bash -lc 'export LEAN_NUM_THREADS=3; bash scripts/verify.sh tmp/e234/lean.log'
```

## Inputs

Python Random.uniform draws in [dev234.py](../benchmarks/massive/dev234.py) define exact order and arithmetic. L(a,b) denotes 2 raised to an independent uniform exponent in [a,b]. Hash compact numeric JSON arrays without labels or newline. [Canonical files](../results/e2_3_4/manifests/) are included.

| Corpus | Seed | Events | Particles | SHA-256 |
|---|---:|---:|---:|---|
| Ordinary | 78234 | 256 | 1920 | 8de231a04f7295256542a6416c49e09553303d671a27808de8cca299f0cc0e88 |
| Stress | 78235 | 9 | 512 | cfb36ff436bd5fafed8922c60860f686b0b31cb8355fa1afe33c794c1212516a |
| Factorial | 78236 | 36 | 672 | 39ddf7933d53bd2a28804165839ada13793fd6685cebf8c4f8db11ff5b171708 |

Ordinary crosses n=2,4,8,16 with independent slopes uniform ±1 or a shared uniform center ±.65 plus uniform offsets ±.25, q=L(−1,7) and four μ classes (zero, .019, L(−12,2), alternating zero/.019). Eight repetitions per cell. Stress uses the same broad q and slopes with μ zero every third particle and .019 otherwise. Broad n=32,64,128. Wide n=32 uses q=L(−80,80). Shared n=64 cycles four x values at eighths with y=0. Near n=32,64 uses (.6,−.3) plus uniform offsets ±10⁻⁶ and μ scaled by 10⁻¹⁶. Islands n=64,32 cycles three x centers spaced .4 with uniform offsets ±.002 on each axis. Excluded keeps all seven non-near stress events in order. The factorial sample uses n=8,16,32 with one draw of ordinary broad energies and slopes per n, translates scaled slopes by (.5,−.25) and crosses scale 1,.01,10⁻⁶ with μ 0,10⁻¹⁸,.019,10000.

## Measurement conventions

The 32-step v4 policies use the original Guarantees and exact Fraction tolerances 1/100, 1/10000, 1/1000, 1/200 and 1/20. Each reported PX5 file is independently read from the returned bytes. Stored bytes are subsequently checked by SHA-256 and length. Report generation needs those local binary files. CSV rep 0 is warm-up for four-call arms and the sole observation for screening arms. Medians exclude warm-up. Timings use perf_counter and include in-memory serialization. Positions and order identify particles. Peak working sets are bytes. A comparison of 1% screening alternatives uses one CPU worker, with no other benchmark in parallel.

Use [summary](../results/e2_3_4/summary.csv) for complete streams and [events](../results/e2_3_4/events.csv) for primary diagnostics. Event charges omit file headers and assign block headers to the first event. Wrapper sizes cannot be attributed additively to events. The separate diagnostic probe uses the same fast bounded output for both cache arms. All [figures](../results/e2_3_4/figures/) have matching source CSVs.
