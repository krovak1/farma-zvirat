#!/usr/bin/env bash
# Export hry z Godotu: build/farma-zvirat.x86_64 (Linux) a build/farma-zvirat.exe (Windows, jeden soubor s daty).
# Vyžaduje Godot 4.3+ a export šablony (Editor > Manage Export Templates).
#   GODOT=/cesta/k/godot ./packaging/export.sh [linux|windows|all]
set -euo pipefail
cd "$(dirname "$0")/.."
GODOT="${GODOT:-godot}"
WHAT="${1:-all}"
mkdir -p build
"$GODOT" --headless --path . --import || true
[ "$WHAT" = windows ] || "$GODOT" --headless --path . --export-release "Linux" build/farma-zvirat.x86_64
[ "$WHAT" = linux ] || "$GODOT" --headless --path . --export-release "Windows" build/farma-zvirat.exe
ls -la build
