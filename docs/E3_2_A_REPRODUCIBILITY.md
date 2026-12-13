# Reproduce E3.2-A

Starting commit 9109ead70229eeea31512f0971e1a141048359d8. [Baseline hashes](../results/e3_2_a/manifests/baseline.json) use checkout bytes before edits, including local line endings. Use a separate checkout for reproduction because benchmark commands write new observations. Keep the accepted 80001 ROOT file under tmp/e241. No new sample is required. Follow [E3.1 prerequisites and CMake instructions](E3_1_REPRODUCIBILITY.md). The measurements used Windows x64, Ryzen 7 7840HS, MSVC Release, existing Studio venv and psutil 7.2.2 for parent sampling. Run workloads sequentially.

```powershell
$env:PYTHONPATH='.;python;benchmarks/massive'
$env:BOOST_ROOT="$PWD/tmp/n31"
.venv/Scripts/python -m pip install psutil==7.2.2
./scripts/test_native.ps1 windows-release
$exe='build/windows-release/physcompress.exe'
$root=(Get-ChildItem tmp/e241/800*.root).FullName
.venv/Scripts/python cpp/tests/worker32.py $exe $root
.venv/Scripts/python cpp/tests/interop.py $exe
.venv/Scripts/python cpp/benchmarks/jobs32.py python hybrid persistent binary source arithmetic combined2 combined4 combined8 combined1 overlap
.venv/Scripts/python cpp/benchmarks/confirm32.py
.venv/Scripts/python cpp/benchmarks/kernels32.py $exe
.venv/Scripts/python cpp/benchmarks/transport32.py
.venv/Scripts/python scripts/build_studio.py
$env:PHYS_DEMO_HYBRID='1'
$env:PHYS_DEMO_STREAM='1'
$env:PHYS_STUDIO_HOME="$PWD/tmp/fresh-profile"
& .\dist\native\PhysCompressStudio\PhysCompressStudio.exe --demo $root "$PWD/tmp/fresh-demo" | Out-Null
cl /std:c++20 /O2 /EHsc /Fo:tmp/shuffle.obj /Fe:tmp/shuffle.exe cpp/benchmarks/shuffle32.cpp
tmp/shuffle.exe tmp/fresh-demo/px5.pcs | Set-Content -Encoding ascii results/e3_2_a/benchmarks/shuffle.csv
.venv/Scripts/python cpp/benchmarks/figures32.py
$env:QT_QPA_PLATFORM='offscreen'
.venv/Scripts/python -m pytest python/tests studio -q
```

The x64 developer shell supplies cl. Set BOOST_ROOT to the actual headers. For exact pre-change controls, copy jobs32.py and profile32.py into the starting checkout with its own original executable and empty output directories. The harness conditionally instruments streaming functions when available. The first four-lane profiling sequence was restarted after a Python module signature changed during development. Only the complete rerun is included. Confirmation uses the final uninstrumented --worker entry point. Warm-up rows have rep 0.

```bash
bash scripts/test_native.sh linux-release
PYTHONPATH=python python3 cpp/tests/worker32.py build/linux-release/physcompress
bash scripts/test_native.sh linux-sanitize
LEAN_NUM_THREADS=3 bash scripts/verify.sh tmp/lean32.log
```
