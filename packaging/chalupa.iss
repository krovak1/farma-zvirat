; Instalátor pro Windows (Inno Setup).  iscc /DAppVersion=1.0.0 packaging\chalupa.iss  -> build\chalupa_setup.exe
#ifndef AppVersion
#define AppVersion "1.0.0"
#endif
[Setup]
AppName=Léto na chalupě
AppVersion={#AppVersion}
AppPublisher=Marek Chromý
DefaultDirName={autopf}\Chalupa
DefaultGroupName=Léto na chalupě
OutputDir=..\build
OutputBaseFilename=chalupa_{#AppVersion}_setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64compatible
UninstallDisplayIcon={app}\chalupa.exe
[Languages]
Name: "czech"; MessagesFile: "compiler:Languages\Czech.isl"
[Files]
Source: "..\build\chalupa.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Léto na chalupě"; Filename: "{app}\chalupa.exe"
Name: "{autodesktop}\Léto na chalupě"; Filename: "{app}\chalupa.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Zástupce na plochu"; Flags: unchecked
[Run]
Filename: "{app}\chalupa.exe"; Description: "Spustit hru"; Flags: nowait postinstall skipifsilent
