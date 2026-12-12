$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
& "$root/.venv/Scripts/python.exe" "$PSScriptRoot/build_studio.py"
exit $LASTEXITCODE
