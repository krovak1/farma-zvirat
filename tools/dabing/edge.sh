#!/usr/bin/env bash
# Přirozený dabing přes Edge TTS (potřebuje internet). Spusť z kořene projektu: tools/dabing/edge.sh
set -e
cd "$(dirname "$0")"
pip install --user edge-tts
python3 generate_voices.py
echo "Hotovo. Hra teď používá audio/voice/*.mp3 přednostně před starými .ogg."
