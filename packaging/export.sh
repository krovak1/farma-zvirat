#!/usr/bin/env bash
# Export hry z Godotu: build/chalupa.x86_64 (Linux) a build/chalupa.exe (Windows, jeden soubor s daty).
# Vyžaduje Godot 4.3+ a export šablony (Editor > Manage Export Templates).
#   GODOT=/cesta/k/godot ./packaging/export.sh [linux|windows|all]
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
WHAT="${1:-all}"
mkdir -p build
"$GODOT" --headless --path . --import || true
[ "$WHAT" = windows ] || "$GODOT" --headless --path . --export-release "Linux" build/chalupa.x86_64
[ "$WHAT" = linux ] || "$GODOT" --headless --path . --export-release "Windows" build/chalupa.exe
ls -la build
