# Reproducing MXB1

Begin from the E3.2-B commit in a disposable checkout. Follow the [E3.2-A environment](E3_2_A_REPRODUCIBILITY.md) for pinned packages, native builds, WSL and the Windows virtual environment. Place the already accepted file under tmp/e241. No new collision samples are needed. The source fetch step downloads public release code and record metadata only. WSL requires g++ and the pinned Lean toolchain. Commands rewrite the new development tables.

```powershell
$env:PYTHONPATH='.;python;benchmarks/massive'
$py='.venv/Scripts/python.exe'
& $py benchmarks/mixed/provenance.py
& $py benchmarks/mixed/fixtures.py
& $py benchmarks/mixed/smoke.py
& $py benchmarks/mixed/run.py
& $py benchmarks/mixed/check.py
& $py benchmarks/mixed/diagnostics.py
& $py benchmarks/mixed/parity.py
& $py benchmarks/mixed/timing.py
& $py benchmarks/mixed/jobs.py px_fast shuffle mxb1 sweep
& $py benchmarks/mixed/figures.py
$env:QT_QPA_PLATFORM='offscreen'
& $py -m pytest python/tests studio -q
ctest --test-dir build/windows-release --output-on-failure
wsl.exe bash -lc 'export LEAN_NUM_THREADS=3; bash scripts/verify.sh tmp/leanb.log && python3 benchmarks/mixed/statements.py'
wsl.exe bash -lc 'ctest --test-dir build/linux-release --output-on-failure && ctest --test-dir build/linux-sanitize --output-on-failure'
Remove-Item Env:QT_QPA_PLATFORM
& $py scripts/build_studio.py
$env:PHYS_DEMO_MXB='1'
$env:PHYS_DEMO_STREAM='1'
$env:PHYS_DEMO_HYBRID='1'
$env:PHYS_STUDIO_HOME="$PWD/tmp/new-mxb-profile"
$source=(Get-ChildItem tmp/e241/800*.root).FullName
& .\dist\native\PhysCompressStudio\PhysCompressStudio.exe --demo $source "$PWD/tmp/new-mxb-demo" | Out-Null
```

Use fresh demo and profile directories. The full Python parity test checks complete bytes against the locally generated native-supported strict candidate. Compiled executables, downloaded headers, source data and experimental binary files stay outside Git. See [Studio screen](../results/e3_2_b/screenshots/05.png) and [structured jobs](../results/e3_2_b/logs/jobs.json).
