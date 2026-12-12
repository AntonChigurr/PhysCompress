# Reproducing the v4 engineering run

Run from the repository root. Use the project's Python 3.14.10 environment with the pins in `requirements-e1.txt`. The local run used Windows 11 on AMD64 Family 25 Model 116 with 16 logical CPUs. For byte comparisons use the same environment. CPU timing and solver output can vary. The tracked [manifest](../results/e2_3_2/manifests/smoke.json) records source hashes, host, seed, effective generator plan and limits. Source byte hashes are sensitive to checkout line endings.

## Tests and corpus

```powershell
$env:PYTHONPATH = 'python'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
.venv/Scripts/python.exe -m pytest python/tests -q
.venv/Scripts/python.exe benchmarks/massive/smoke.py --steps 32 --workers 5 --reps 3
.venv/Scripts/python.exe benchmarks/massive/audit.py
.venv/Scripts/python.exe benchmarks/massive/figures.py
wsl.exe bash -lc 'LEAN_NUM_THREADS=3 bash scripts/verify.sh tmp/e232/lean.log'
```

The smoke script replaces the three result tables and smoke manifest. To preserve the published copy, give all three scripts the same alternate `--out` and use the same alternate `--work` on smoke and audit. Run without Python optimization so audit assertions remain enabled. The Lean package link in this workspace resolves in WSL. Run the verification shell script directly on a Linux checkout with the pinned Lean dependencies.

The deterministic [generator](../benchmarks/massive/generate.py) uses Python Random seed 48231. There are 14 events, 343 particles, multiplicities 0, 1, 2, 4, 8, 16, 32, 64 and 128, and ten nontrivial categories. The SM64 canonical binary SHA-256 including framing and CRC is `223d5940fbc3ddf38adab00fd7863570e8817931335e955d33d767340d86eb63`. No evaluation seed is used. The experiment writes only the last repetition's complete files to ignored `tmp/e232/<tolerance>/`. It compares each hash against the first pass. The retained-file audit recomputes the reference hash, counts, section sums, individual mass tags, wrapper bytes and exact verdicts outside the timing loop.

## Standalone commands

To reproduce the CLI example in PowerShell, create the synthetic JSON input after the smoke directory exists.

```powershell
$env:PYTHONPATH = 'python;benchmarks/massive'
.venv/Scripts/python.exe -c "from generate import generate; import json,pathlib; pathlib.Path('tmp/e232/source.json').write_text(json.dumps(dict(unit='GeV',events=generate())))"
.venv/Scripts/python.exe -m physcompress.massive compress tmp/e232/source.json tmp/e232/standalone.pc --epsilon 1/100 --policy hybrid --steps 32 --zstd
.venv/Scripts/python.exe -m physcompress.massive inspect tmp/e232/standalone.pc
.venv/Scripts/python.exe -m physcompress.massive account tmp/e232/standalone.pc
.venv/Scripts/python.exe -m physcompress.massive decompress tmp/e232/standalone.pc tmp/e232/decoded.json
.venv/Scripts/python.exe -m physcompress.massive verify tmp/e232/source.json tmp/e232/standalone.pc --epsilon 1/100
.venv/Scripts/python.exe -m physcompress.massive smoke tmp/e232/source.json --policy scalar-hybrid --steps 32 --zstd
```

On Linux use a colon in PYTHONPATH in place of the Windows path separator. Policies include scalar-global, scalar-local, scalar-shared, scalar-hybrid, tree-uniform, tree-greedy, tree-convex, hybrid and hybrid-convex. The default CLI step limit is 64. Explicitly use 32 to match the tables. Omit `--zstd` for bare output. Pass the same `--epsilon`, `--factor`, `--x-cap` and `--y-cap` at encoding and verification. The verifier returns status 0 for acceptance, 1 for a failed physical/data comparison and 2 for invalid input or structural errors. The CLI smoke command is a single end-to-end check. Use the benchmark script for repeated timing.
