@echo off
rem Udela vsechno: dabing (Edge TTS) -> kontrola dat -> push na GitHub -> vydani. Pouziti: VSE.bat [verze]
setlocal
cd /d "%~dp0"
set VER=%1
if "%VER%"=="" set VER=2.0.0
echo == 1/4 Dabing XTTS-v2 + Edge TTS ==
python -m pip install --user -q edge-tts || exit /b 1
pushd tools\dabing
python generate_xtts.py
python generate_voices.py || (popd & exit /b 1)
popd
echo == 2/4 Kontrola dat ==
python tools\check_data.py || exit /b 1
python tools\simulate.py || exit /b 1
echo == 3/4 Push na GitHub ==
call nahraj_na_github.bat %VER% || exit /b 1
echo == 4/4 Hotovo ==
echo Build: https://github.com/krovak1/farma-zvirat/actions
