#!/usr/bin/env bash
# Udělá všechno: dabing (Edge TTS) -> kontrola dat -> push na GitHub -> vydání (Linux, Windows, Android).
# Použití:  ./VSE.sh [verze]      (výchozí 2.0.0)
set -e
cd "$(dirname "$0")"
VER="${1:-2.0.0}"
echo "== 1/4 Dabing: XTTS-v2 (pokud je nainstalován) + Edge TTS =="
(cd tools/dabing && python3 generate_xtts.py) || true
python3 -m pip install --user -q edge-tts 2>/dev/null || python3 -m pip install --user -q --break-system-packages edge-tts
(cd tools/dabing && python3 generate_voices.py)
echo "== 2/4 Kontrola dat =="
python3 tools/check_data.py
python3 tools/simulate.py
echo "== 3/4 Push na GitHub =="
chmod +x nahraj_na_github.sh
./nahraj_na_github.sh . "$VER"
echo "== 4/4 Hotovo =="
echo "Build: https://github.com/krovak1/farma-zvirat/actions"
echo "Balíčky: https://github.com/krovak1/farma-zvirat/releases"
