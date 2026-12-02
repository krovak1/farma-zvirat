#!/usr/bin/env bash
# Nahraje projekt na GitHub (krovak1/chalupa) a spustí vydání EXE/DEB/RPM.
# Použití:  ./nahraj_na_github.sh [složka_hry] [verze]   (bez argumentů se použije složka, kde skript leží)
#   např.   ./nahraj_na_github.sh ~/chalupa 1.0.0
set -euo pipefail
DIR="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"   # výchozí: složka, kde leží tento skript
VER="${2:-1.0.0}"
USER_GH="krovak1"
REPO="chalupa"
cd "$DIR"
[ -f project.godot ] || { echo "Tohle není složka hry (chybí project.godot): $DIR"; exit 1; }

[ -d .git ] || { git init -q -b main; git add -A; git commit -qm "Léto na chalupě $VER"; }
git config user.name  >/dev/null || git config user.name "Marek Chromý"
git config user.email >/dev/null || git config user.email "marekchromy@seznam.cz"
git add -A; git diff --cached --quiet || git commit -qm "Aktualizace před vydáním $VER"

if command -v gh >/dev/null; then
  gh auth status >/dev/null 2>&1 || gh auth login
  if git remote get-url origin >/dev/null 2>&1; then
    git push -u origin main
  else
    gh repo create "$USER_GH/$REPO" --public --source . --remote origin --push \
      --description "Léto na chalupě – open-source detektivní point-and-click adventura (Godot)"
  fi
else
  echo "gh není nainstalované; vytvoř prázdné repo https://github.com/$USER_GH/$REPO a pushuju přes git."
  git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$USER_GH/$REPO.git"
  git push -u origin main
fi

git tag -f "v$VER" && git push -f origin "v$VER"
echo "Hotovo. Sestavení běží na: https://github.com/$USER_GH/$REPO/actions"
echo "Balíčky budou na:          https://github.com/$USER_GH/$REPO/releases"
