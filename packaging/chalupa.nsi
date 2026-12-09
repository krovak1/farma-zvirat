; Instalátor pro Windows (NSIS, sestaví se i na Linuxu):
;   makensis -DVERSION=2.0.0 packaging/chalupa.nsi   ->  build/chalupa_<verze>_setup.exe
Unicode true
!ifndef VERSION
  !define VERSION "2.0.0"
!endif
!include "MUI2.nsh"

Name "Léto na chalupě"
OutFile "..\build\chalupa_${VERSION}_setup.exe"
InstallDir "$PROGRAMFILES64\Chalupa"
InstallDirRegKey HKLM "Software\Chalupa" "Dir"
RequestExecutionLevel admin
SetCompressor /SOLID lzma

!define MUI_ABORTWARNING
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "..\LICENSE"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\chalupa.exe"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Czech"

Section "Hra"
  SetOutPath "$INSTDIR"
  File "..\build\chalupa.exe"
  File "..\LICENSE"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Léto na chalupě"
  CreateShortcut "$SMPROGRAMS\Léto na chalupě\Léto na chalupě.lnk" "$INSTDIR\chalupa.exe"
  CreateShortcut "$DESKTOP\Léto na chalupě.lnk" "$INSTDIR\chalupa.exe"
  WriteRegStr HKLM "Software\Chalupa" "Dir" "$INSTDIR"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Chalupa" "DisplayName" "Léto na chalupě"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Chalupa" "DisplayVersion" "${VERSION}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Chalupa" "Publisher" "Marek Chromý"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Chalupa" "UninstallString" "$\"$INSTDIR\uninstall.exe$\""
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\chalupa.exe"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\Léto na chalupě.lnk"
  RMDir /r "$SMPROGRAMS\Léto na chalupě"
  DeleteRegKey HKLM "Software\Chalupa"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Chalupa"
SectionEnd
