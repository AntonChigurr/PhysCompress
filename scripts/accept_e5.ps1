$ErrorActionPreference="Stop"
Set-Location $PSScriptRoot
if (Test-Path qa) {throw 'Use a fresh directory'}
if (Test-Path .git) {throw 'Unexpected checkout'}
$manifest=Get-Content artifacts.json -Raw|ConvertFrom-Json
foreach($file in $manifest[1..2]){
    if ((Get-FileHash $file.name).Hash -ne $file.sha256){throw 'Artifact mismatch'}
}
$env:PATH="$env:SystemRoot\System32;$env:SystemRoot"
$env:QT_QPA_PLATFORM="offscreen"
$env:QT_QPA_FONTDIR="$env:SystemRoot\Fonts"
foreach($k in 'PYTHONHOME','PYTHONPATH','QT_PLUGIN_PATH','QML2_IMPORT_PATH','PHYSCOMPRESS_NATIVE'){
    Remove-Item -LiteralPath "Env:$k" -ErrorAction SilentlyContinue
}
$root=(New-Item -ItemType Directory qa).FullName
Set-Content -Encoding ascii -Path "$root\offline.json" -Value '{}'
function Invoke-StudioSmoke($binary,$label) {
    if ((Get-FileHash $binary).Hash -ne $manifest[0].sha256){throw 'Application digest'}
    $env:PHYS_STUDIO_HOME="$root\$label"
    $run=Start-Process $binary -ArgumentList "--acceptance `"$root\offline.json`"" -Wait -PassThru -WorkingDirectory $root -WindowStyle Hidden
    $d="$env:PHYS_STUDIO_HOME\acceptance"
    if($run.ExitCode -or (Get-Content "$d\passed") -ne '14'){throw "Smoke failed $label"}
    $jobs=Get-Content "$d\results.json" -Raw|ConvertFrom-Json
    if ($jobs[1].measurement.physical -ne 96 -or $jobs[3].state -ne "Completed") {throw 'Audit scope'}
    foreach($item in "report.json","report.html","report.csv","export.root","export.json","plot.svg","screens/10.png"){
        if(!(Get-Item "$d\$item").Length){throw "Missing $item"}
    }
    Write-Host "$label passed 14 expected outcomes, including negative tests"
}
Expand-Archive $manifest[1].name "$root\portable"
$tree="$root\portable\PhysCompressStudio"
Invoke-StudioSmoke "$tree\PhysCompressStudio.exe" "portable-profile"
$target="$root\installed"
$install=Start-Process (Resolve-Path $manifest[2].name) -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NOICONS /NORESTART /DIR=`"$target`"" -WindowStyle Hidden -PassThru -Wait
if ($install.ExitCode) {throw 'Installation failure'}
$files=Get-ChildItem $tree -Recurse -File
foreach($f in $files){
    $rel=[IO.Path]::GetRelativePath($tree,$f.FullName)
    if((Get-FileHash $f.FullName).Hash -ne (Get-FileHash (Join-Path $target $rel)).Hash){throw "Payload mismatch $rel"}
}
Invoke-StudioSmoke "$target\PhysCompressStudio.exe" 'installed-profile'
$remove=Start-Process "$target\unins000.exe" -ArgumentList "/VERYSILENT /SUPPRESSMSGBOXES /NORESTART" -WindowStyle Hidden -Wait -PassThru
Start-Sleep -Seconds 4
if ($remove.ExitCode -or (Test-Path "$target\PhysCompressStudio.exe") -or (Test-Path HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\PhysCompressStudio1_is1)){throw 'Uninstall failure'}
@{sha=$env:GITHUB_SHA;run=$env:GITHUB_RUN_ID;image=$env:ImageVersion;files=$files.Count;portable=14;installed=14;uninstall=$remove.ExitCode;artifacts=$manifest}|ConvertTo-Json -Depth 5|Set-Content acceptance.json
Get-Content acceptance.json

