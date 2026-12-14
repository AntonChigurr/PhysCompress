param([Parameter(Mandatory=$true)][string]$Compiler)
$root=Split-Path -Parent $PSScriptRoot
Set-Location $root
& "$root/.venv/Scripts/python.exe" "$PSScriptRoot/package_e4.py" $Compiler
exit $LASTEXITCODE
