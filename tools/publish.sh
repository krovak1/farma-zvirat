#!/usr/bin/env bash
# Založí repozitář krovak1/farma-zvirat na GitHubu, nahraje kód a spustí vydání v1.0.0 (EXE, DEB, RPM).
# Potřebuje: gh auth login
set -euo pipefail
cd "$(dirname "$0")/.."
gh repo create krovak1/farma-zvirat --public --source . --remote origin --push --description "Farma zvířat – open-source detektivní point-and-click adventura (Godot)"
git tag v1.0.0 && git push origin v1.0.0
echo "Hotovo, průběh: https://github.com/krovak1/farma-zvirat/actions"
