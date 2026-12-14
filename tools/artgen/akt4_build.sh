#!/usr/bin/env bash
# Přegeneruje celou grafiku Aktu IV (surové obrázky -> art_raw, pak malířský filtr -> art)
set -e
cd "$(dirname "$0")"
python3 akt4_rozcesti.py; python3 akt4_kaple.py; python3 akt4_sklipek.py; python3 akt4_mlyn.py; python3 akt4_icons.py
python3 polish_all.py
