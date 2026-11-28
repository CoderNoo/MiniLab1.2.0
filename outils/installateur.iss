; Installateur Windows de MiniLab (Inno Setup 6.3 ou plus récent)
; ISCC.exe /DVersion=1.2.1 outils\installateur.iss
#ifndef Version
  #define Version "0.0.0"
#endif

[Setup]
AppId={{7E0C7B52-2B7C-4F3A-9D41-5A1C6E9B2F10}
AppName=MiniLab
AppVersion={#Version}
AppVerName=MiniLab {#Version}
AppPublisher=CoderNoo
AppPublisherURL=https://github.com/CoderNoo/MiniLab1.2.0
VersionInfoVersion={#Version}
; installation pour l'utilisateur courant, sans droits administrateur
PrivilegesRequired=lowest
DefaultDirName={autopf}\MiniLab-App
DisableProgramGroupPage=yes
DisableDirPage=auto
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=..\build\app\ui\icone.ico
UninstallDisplayIcon={app}\MiniLab.exe
UninstallDisplayName=MiniLab
OutputDir=..\dist
OutputBaseFilename=MiniLab-Setup-{#Version}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=force
ChangesAssociations=yes

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "assocm"; Description: "Proposer MiniLab pour ouvrir les fichiers .m"; Flags: unchecked

[Files]
Source: "..\dist\MiniLab\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\MiniLab"; Filename: "{app}\MiniLab.exe"
Name: "{autodesktop}\MiniLab"; Filename: "{app}\MiniLab.exe"; Tasks: desktopicon

[Registry]
Root: HKA; Subkey: "Software\Classes\MiniLab.m"; ValueType: string; ValueData: "Fichier MiniLab"; Flags: uninsdeletekey; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\MiniLab.m\DefaultIcon"; ValueType: string; ValueData: "{app}\MiniLab.exe,0"; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\MiniLab.m\shell\open\command"; ValueType: string; ValueData: """{app}\MiniLab.exe"" ""%1"""; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\.m\OpenWithProgids"; ValueType: string; ValueName: "MiniLab.m"; ValueData: ""; Flags: uninsdeletevalue; Tasks: assocm

[Run]
Filename: "{app}\MiniLab.exe"; Description: "{cm:LaunchProgram,MiniLab}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
; arrête le moteur s'il tourne encore ; les données et les fichiers .m sont conservés
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM MiniLab.exe"; Flags: runhidden; RunOnceId: "stop"
