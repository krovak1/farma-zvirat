#!/usr/bin/env bash
# Přegeneruje celou grafiku: surové obrázky (art_raw/) a pak dokončovací vrstvu (art/).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../../art_raw
for s in dvorek sprites sprites2 sprites3 sprites4 stodola kancelar sklep chlev snem hospoda sypka; do
  if [ "$s" = dvorek ]; then python3 dvorek.py sky clouds bg fg; else python3 "$s.py"; fi
done
python3 polish_all.py
