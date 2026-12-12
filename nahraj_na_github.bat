@echo off
rem Nahraje projekt na GitHub (krovak1/farma-zvirat) a spusti vydani. Pouziti: nahraj_na_github.bat [verze]
setlocal
set VER=%1
if "%VER%"=="" set VER=2.0.0
cd /d "%~dp0"
if not exist project.godot (echo Tohle neni slozka hry & exit /b 1)
if not exist .git (git init -b main & git add -A & git commit -m "Farma Zlaty Klas %VER%")
git add -A
git commit -m "Verze %VER%: Akt IV, menu, intro, outro"
git remote get-url origin >nul 2>&1 || git remote add origin https://github.com/krovak1/farma-zvirat.git
git push -u origin main || exit /b 1
git tag -f v%VER%
git push -f origin v%VER%
echo Hotovo: https://github.com/krovak1/farma-zvirat/actions
