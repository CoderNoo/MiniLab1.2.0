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
Name: "assocm"; Description: "Associer les fichiers .m à MiniLab (double-clic, icône dédiée, Ouvrir avec)"; GroupDescription: "Fichiers .m :"

[Files]
Source: "..\dist\MiniLab\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\MiniLab"; Filename: "{app}\MiniLab.exe"
Name: "{autodesktop}\MiniLab"; Filename: "{app}\MiniLab.exe"; Tasks: desktopicon

[Registry]
Root: HKA; Subkey: "Software\Classes\MiniLab.m"; ValueType: string; ValueData: "Fichier MiniLab (.m)"; Flags: uninsdeletekey; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\MiniLab.m\DefaultIcon"; ValueType: string; ValueData: "{app}\fichier_m.ico,0"; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\MiniLab.m\shell\open"; ValueType: string; ValueData: "Ouvrir avec MiniLab"; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\MiniLab.m\shell\open\command"; ValueType: string; ValueData: """{app}\MiniLab.exe"" ""%1"""; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\.m\OpenWithProgids"; ValueType: string; ValueName: "MiniLab.m"; ValueData: ""; Flags: uninsdeletevalue; Tasks: assocm
; .m devient « MiniLab » seulement si aucun autre programme (MATLAB…) ne le possède déjà
Root: HKA; Subkey: "Software\Classes\.m"; ValueType: string; ValueData: "MiniLab.m"; Flags: createvalueifdoesntexist uninsdeletevalue; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\.m"; ValueType: string; ValueName: "Content Type"; ValueData: "text/plain"; Flags: createvalueifdoesntexist uninsdeletevalue; Tasks: assocm
; liste « Ouvrir avec »
Root: HKA; Subkey: "Software\Classes\Applications\MiniLab.exe"; ValueType: string; ValueName: "FriendlyAppName"; ValueData: "MiniLab"; Flags: uninsdeletekey; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\Applications\MiniLab.exe\shell\open\command"; ValueType: string; ValueData: """{app}\MiniLab.exe"" ""%1"""; Tasks: assocm
Root: HKA; Subkey: "Software\Classes\Applications\MiniLab.exe\SupportedTypes"; ValueType: string; ValueName: ".m"; ValueData: ""; Tasks: assocm

[Files]
Source: "..\ui\fichier_m.ico"; DestDir: "{app}"; Flags: ignoreversion

[Run]
; relance après une mise à jour de l'installation demandée depuis MiniLab (/RELANCE=1)
Filename: "{app}\MiniLab.exe"; Flags: nowait; Check: Relance
Filename: "{app}\MiniLab.exe"; Description: "{cm:LaunchProgram,MiniLab}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
; arrête le moteur s'il tourne encore ; les données et les fichiers .m sont conservés
Filename: "{sys}\taskkill.exe"; Parameters: "/F /IM MiniLab.exe"; Flags: runhidden; RunOnceId: "stop"

[Code]
function Relance: Boolean;
begin
  Result := ExpandConstant('{param:relance|0}') = '1';
end;
