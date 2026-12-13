# Reproduction on the exposed prefix

Start with the [E3.2-A pinned build](E3_2_A_REPRODUCIBILITY.md), requirements-atlas.txt, psutil 7.2.2 and the existing Windows Studio environment. Cleanly rebuild both main and core in Windows release. Keep only the bound development ROOT file under tmp/e241 matching 800*.root. No network event fetch is needed. Run in a disposable working copy with empty tmp/scale. The [pre-change hashes](../results/e2_4_2_a/manifests/baseline.json) refer to commit 137c72cad9394bc01012849066c3929c99a2f548.

For ledger regeneration only, place CERN API JSON for records [80000](https://opendata.cern.ch/api/records/80000) and [80001](https://opendata.cern.ch/api/records/80001) at tmp/scale/80000.json and tmp/b/record.json. Observed SHA-256 b3d7a657d9c971d2a2c2a14c8a7c23a6d6316cb9a3babb92871cca0acbf72494 and ff5daaf77e3776798e832bc6df69697062771af69379825ea657b28370e8658d. Updated API metadata may differ. Run metadata then fixtures to recreate the registry. The committed ledger suffices for normal use.

```powershell
$env:PYTHONPATH='.;python;benchmarks/massive'
$py='.venv/Scripts/python.exe'
$root=(Get-ChildItem tmp/e241/800*.root).FullName
$m='results/e2_4_2_a/manifests'
$source="62ff0bb26a2190924c8f26dd8b9b0081d12ae399dc535bbc241354bb71ff85e9=$root"
& $py -m benchmarks.scale.runner "$m/split.json"
& $py -m benchmarks.scale.fixtures $root tmp/scale
& $py -m benchmarks.scale.trace_job
& $py -m benchmarks.scale.trials accepted cache incremental exact signed combined1 combined2 combined4 combined8
& $py -m benchmarks.scale.runner "$m/pilot.json" --out tmp/scale/pilot --source $source
& $py -m benchmarks.scale.runner "$m/split.json" --out tmp/scale/serial --source $source
& $py -m benchmarks.scale.runner "$m/split.json" --out tmp/scale/parallel --source $source --jobs 2
Copy-Item tmp/scale/parallel tmp/scale/par -Recurse -Exclude '*.log'
& $py -m benchmarks.scale.runner "$m/split.json" --out tmp/scale/par --source $source --jobs 2
& $py -m benchmarks.scale.runner "$m/fixtures.json" --out tmp/scale/multi --jobs 2 --source 938913aace178349b33f84814932e94ff5f204eeedee32ae606ce5307ccc2dbe=tmp/scale/fixture-0.root --source 185ebd54d9fc50a53fccbb717a1ed78f7156fae1beaf765f19a9e16b3b380e03=tmp/scale/fixture-1.root
$env:QT_QPA_PLATFORM='offscreen'
& $py -m pytest python/tests studio -q
& $py cpp/tests/worker32.py build/windows-release/physcompress.exe
ctest --test-dir build/windows-release --output-on-failure
wsl.exe bash -lc 'export LEAN_NUM_THREADS=3; bash scripts/verify.sh tmp/lean42.log'
wsl.exe bash -lc 'cmake --build build/linux-release && ctest --test-dir build/linux-release && cmake --build build/linux-sanitize && ctest --test-dir build/linux-sanitize'
Remove-Item Env:QT_QPA_PLATFORM
& $py scripts/build_studio.py
$env:PHYS_DEMO_MXB='1'
$env:PHYS_DEMO_HYBRID='1'
$env:PHYS_DEMO_STREAM='1'
$env:PHYS_STUDIO_HOME="$PWD/tmp/pkgprofile42"
Start-Process dist/native/PhysCompressStudio/PhysCompressStudio.exe -ArgumentList @('--demo',$root,"$PWD/tmp/pkg42") -WindowStyle Hidden -Wait
& $py -m benchmarks.scale.collect
```

Omitting --out is the metadata-only dry run. Reusing the same output path performs integrity checks and fresh audits. Place a file named cancel there to request cancellation. Evidence uses par for the resumed run. Timing logs contain total method elapsed and included readback seconds in that order. Deterministic records are separate. Use Python 3.14 and the same pinned native libraries for bitwise comparisons. Retain the reported baseline measurements when interpreting any new run.
