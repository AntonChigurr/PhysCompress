# Windows directory build

Use 64-bit CPython 3.14.10, PowerShell and a Windows desktop. Run from the repository root. The pinned Essentials wheel provides Qt Widgets without WebEngine.

```powershell
py -3.14 -m venv .venv
.venv/Scripts/python -m pip install -r requirements-studio.txt
.venv/Scripts/python -m pip check
.\scripts\run_studio.ps1
.\scripts\build_studio.ps1
.\dist\PhysCompressStudio\PhysCompressStudio.exe
```

Build with the application closed. PyInstaller regenerates dist/PhysCompressStudio. Keep the executable, _internal and licenses together. The unsigned directory distribution needs no repository checkout at runtime. Qt libraries are dynamically loaded. See licenses/Qt for notices and source locations. The installation used for development already included project dependencies. Binary hashes may vary across builds.

To repeat the GUI demonstration from an empty working directory with the previously cached sample and a fresh profile

```powershell
$exe=(Resolve-Path dist/PhysCompressStudio/PhysCompressStudio.exe).Path
$file=(Get-ChildItem tmp/e241/80001*.root).FullName
$work=New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))
$env:PHYS_STUDIO_HOME=Join-Path $work.FullName profile
$out=Join-Path $work.FullName demo
Push-Location $work.FullName
& $exe --demo $file $out | Out-Null
Pop-Location
Get-Content "$out/success"
```

For regression tests use a fresh shell

```powershell
$env:PYTHONPATH='python'
$env:QT_QPA_PLATFORM='offscreen'
.venv/Scripts/python -m pytest python/tests studio -q
wsl.exe bash -lc 'export LEAN_NUM_THREADS=3; bash scripts/verify.sh tmp/alpha-lean.log'
```

Qt offscreen is suitable for automated behavior checks. The screenshots use the Windows platform plugin because font rendering differs.
