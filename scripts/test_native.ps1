param([string]$Preset='windows-release')
& "$PSScriptRoot/build_native.ps1" $Preset
if ($LASTEXITCODE) {exit $LASTEXITCODE}
ctest --test-dir "build/$Preset" --output-on-failure
exit $LASTEXITCODE
