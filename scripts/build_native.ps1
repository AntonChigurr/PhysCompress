param([ValidateSet('windows-debug','windows-release')][string]$Preset='windows-release')
$ErrorActionPreference='Stop'
$vs=& "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (!$vs) {throw 'Install Visual Studio with Desktop development with C++'}
if (!(Get-Command cl.exe -ErrorAction SilentlyContinue)) {
    Import-Module "$vs\Common7\Tools\Microsoft.VisualStudio.DevShell.dll"
    Enter-VsDevShell -VsInstallPath $vs -SkipAutomaticLocation -DevCmdArguments '-arch=x64 -host_arch=x64'
}
python cpp/deps.py
if ($LASTEXITCODE) {exit $LASTEXITCODE}
cmake --preset $Preset
if ($LASTEXITCODE) {exit $LASTEXITCODE}
cmake --build "build/$Preset" --parallel 2
exit $LASTEXITCODE
