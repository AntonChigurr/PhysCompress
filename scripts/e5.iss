[Setup]
AppId=PhysCompressStudio1
AppName=PhysCompress Studio
AppVersion=1.0.0
DefaultDirName={localappdata}\Programs\PhysCompress Studio 1
DefaultGroupName=PhysCompress Studio
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist\v1
OutputBaseFilename=PhysCompressStudio-1.0.0-x64-Setup
SetupIconFile=..\studio\resources\studio.ico
UninstallDisplayIcon={app}\PhysCompressStudio.exe
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
DisableProgramGroupPage=yes
[Files]
Source: "..\dist\v1\PhysCompressStudio\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
[Icons]
Name: "{group}\PhysCompress Studio"; Filename: "{app}\PhysCompressStudio.exe"
[Run]
Filename: "{app}\PhysCompressStudio.exe"; Description: "Launch PhysCompress Studio"; Flags: postinstall nowait skipifsilent
