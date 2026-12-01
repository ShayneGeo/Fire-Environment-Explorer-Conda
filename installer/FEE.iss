#ifndef MyAppVersion
  #define MyAppVersion "1.0.0"
#endif
[Setup]
AppId=FireEnvironmentExplorer.Local
AppName=Fire Environment Explorer
AppVersion={#MyAppVersion}
DefaultDirName={localappdata}\Programs\FireEnvironmentExplorer
DefaultGroupName=Fire Environment Explorer
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=FireEnvironmentExplorer_Setup_{#MyAppVersion}
SetupIconFile=..\app\fee.ico
UninstallDisplayIcon={app}\FireEnvironmentExplorer.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
[Files]
Source: "..\dist\FireEnvironmentExplorer\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\THIRD_PARTY_NOTICES.txt"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{autodesktop}\Fire Environment Explorer"; Filename: "{app}\FireEnvironmentExplorer.exe"; WorkingDir: "{app}"
Name: "{autoprograms}\Fire Environment Explorer"; Filename: "{app}\FireEnvironmentExplorer.exe"; WorkingDir: "{app}"
[Run]
Filename: "{app}\FireEnvironmentExplorer.exe"; Description: "Launch Fire Environment Explorer"; Flags: nowait postinstall skipifsilent
