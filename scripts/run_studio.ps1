$root=Split-Path -Parent $PSScriptRoot
$env:PYTHONPATH="$root;$root/python"
& "$root/.venv/Scripts/python.exe" -m studio.launch @args
exit $LASTEXITCODE
