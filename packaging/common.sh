#!/usr/bin/env bash
# Společné proměnné pro build_deb.sh a build_rpm.sh
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION="${VERSION:-2.0.0}"
BIN="${BIN:-build/farma-zvirat.x86_64}"
[ -f "$BIN" ] || { echo "Chybí $BIN. Nejdřív exportuj hru (./packaging/export.sh nebo v Godotu Projekt > Exportovat > Linux)."; exit 1; }
