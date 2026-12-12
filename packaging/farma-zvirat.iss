; Instalátor pro Windows (Inno Setup).  iscc /DAppVersion=1.0.0 packaging\farma-zvirat.iss  -> build\farma-zvirat_setup.exe
#ifndef AppVersion
#define AppVersion "1.0.0"
#endif
[Setup]
AppName=Farma zvířat
AppVersion={#AppVersion}
AppPublisher=Marek Chromý
DefaultDirName={autopf}\FarmaZvirat
DefaultGroupName=Farma zvířat
OutputDir=..\build
OutputBaseFilename=farma-zvirat_{#AppVersion}_setup
Compression=lzma2
SolidCompression=yes
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\farma-zvirat.exe
[Files]
Source: "..\build\farma-zvirat.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Farma zvířat"; Filename: "{app}\farma-zvirat.exe"
Name: "{autodesktop}\Farma zvířat"; Filename: "{app}\farma-zvirat.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Zástupce na plochu"; Flags: unchecked
[Run]
Filename: "{app}\farma-zvirat.exe"; Description: "Spustit hru"; Flags: nowait postinstall skipifsilent
