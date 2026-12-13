# E3.1 reproduction

Use the repository root, the [Studio environment](E3_0_BUILD_GUIDE.md), CMake ≥3.22, Ninja, C++20 and Boost headers. cpp/deps.py fetches the two hash-pinned source dependencies into build/deps. For Windows use Visual Studio Desktop development with C++, and a Boost 1.90.0 tree containing boost/multiprecision. The Windows CI workflow shows archive extraction and SHA-256. The local host used BOOST_ROOT=C:\Research\PhysCompress\tmp\n31. Use an x64 developer shell or the PowerShell helpers.

```powershell
$env:BOOST_ROOT='C:\Research\PhysCompress\tmp\n31'
$env:PYTHONPATH='.;python;benchmarks/massive'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
.\scripts\test_native.ps1 windows-release
.\scripts\test_native.ps1 windows-debug
$exe='build/windows-release/physcompress.exe'
& $exe capabilities
.venv/Scripts/python cpp/tests/interop.py $exe
.venv/Scripts/python cpp/tests/audit.py $exe
$env:QT_QPA_PLATFORM='offscreen'
.venv/Scripts/python -m pytest python/tests studio -q
wsl.exe bash -lc 'export LEAN_NUM_THREADS=3; bash scripts/verify.sh tmp/lean31.log'
```

If script execution is disabled, run python cpp/deps.py, cmake --preset windows-release, cmake --build build/windows-release --parallel 2 and ctest --test-dir build/windows-release --output-on-failure in a Visual Studio x64 command prompt.

```bash
sudo apt-get install cmake ninja-build g++ libboost-dev
bash scripts/test_native.sh linux-release
bash scripts/test_native.sh linux-debug
bash scripts/test_native.sh linux-sanitize
PYTHONPATH=python python3 cpp/tests/interop.py build/linux-release/physcompress
```

Regenerate golden inputs only in a disposable checkout of 6707c96 with the generator and results/e3_1/manifests/reference.json copied into matching locations and the empty results/e3_1/golden directory created. Run python cpp/tests/golden.py with the documented environment. Golden PCS1 references point to the committed Alpha demo. The audit command requires Git history including the release commit.

For measurements keep the verified existing file under tmp/e241/80001*.root. Run sequentially in the PowerShell environment above.

```powershell
.venv/Scripts/python cpp/benchmarks/parity.py $exe
.venv/Scripts/python cpp/benchmarks/studio_jobs.py
.venv/Scripts/python cpp/benchmarks/figures.py
Remove-Item Env:QT_QPA_PLATFORM
.venv/Scripts/python scripts/build_studio.py
$env:PHYS_DEMO_HYBRID='1'
$env:PHYS_STUDIO_HOME="$PWD/tmp/new-profile"
$file=(Get-ChildItem tmp/e241/80001*.root).FullName
& .\dist\native\PhysCompressStudio\PhysCompressStudio.exe --demo $file "$PWD/tmp/new-demo" | Out-Null
```

Use fresh output and profile paths. The Python and native worker job harnesses include process startup and filesystem operations, while the kernel harness times computation separately. Machine timings vary. The tests never require fresh collision samples.
