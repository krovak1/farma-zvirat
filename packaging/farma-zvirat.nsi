; Instalátor pro Windows (NSIS, sestaví se i na Linuxu):
;   makensis -DVERSION=2.0.0 packaging/farma-zvirat.nsi   ->  build/farma-zvirat_<verze>_setup.exe
Unicode true
!ifndef VERSION
  !define VERSION "2.0.0"
!endif
!include "MUI2.nsh"

Name "Farma zvířat"
OutFile "..\build\farma-zvirat_${VERSION}_setup.exe"
InstallDir "$PROGRAMFILES64\FarmaZvirat"
InstallDirRegKey HKLM "Software\FarmaZvirat" "Dir"
RequestExecutionLevel admin
SetCompressor /SOLID lzma

!define MUI_ABORTWARNING
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "..\LICENSE"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!define MUI_FINISHPAGE_RUN "$INSTDIR\farma-zvirat.exe"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "Czech"

Section "Hra"
  SetOutPath "$INSTDIR"
  File "..\build\farma-zvirat.exe"
  File "..\LICENSE"
  WriteUninstaller "$INSTDIR\uninstall.exe"
  CreateDirectory "$SMPROGRAMS\Farma zvířat"
  CreateShortcut "$SMPROGRAMS\Farma zvířat\Farma zvířat.lnk" "$INSTDIR\farma-zvirat.exe"
  CreateShortcut "$DESKTOP\Farma zvířat.lnk" "$INSTDIR\farma-zvirat.exe"
  WriteRegStr HKLM "Software\FarmaZvirat" "Dir" "$INSTDIR"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FarmaZvirat" "DisplayName" "Farma zvířat"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FarmaZvirat" "DisplayVersion" "${VERSION}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FarmaZvirat" "Publisher" "Marek Chromý"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FarmaZvirat" "UninstallString" "$\"$INSTDIR\uninstall.exe$\""
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\farma-zvirat.exe"
  Delete "$INSTDIR\LICENSE"
  Delete "$INSTDIR\uninstall.exe"
  RMDir "$INSTDIR"
  Delete "$DESKTOP\Farma zvířat.lnk"
  RMDir /r "$SMPROGRAMS\Farma zvířat"
  DeleteRegKey HKLM "Software\FarmaZvirat"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\FarmaZvirat"
SectionEnd
