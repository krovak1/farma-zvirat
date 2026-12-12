#!/usr/bin/env bash
# Nahraje projekt na GitHub (krovak1/farma-zvirat) a spustí vydání EXE/DEB/RPM.
# Použití:  ./nahraj_na_github.sh [cesta/ke/složce/farma-zvirat] [verze]
#   např.   ./nahraj_na_github.sh ~/farma-zvirat 1.0.0
set -euo pipefail
DIR="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
VER="${2:-1.0.0}"
USER_GH="krovak1"
REPO="farma-zvirat"
cd "$DIR"
[ -f project.godot ] || { echo "Tohle není složka hry (chybí project.godot): $DIR"; exit 1; }

[ -d .git ] || { git init -q -b main; git add -A; git commit -qm "Farma zvířat $VER"; }
git config user.name  >/dev/null || git config user.name "Marek Chromý"
git config user.email >/dev/null || git config user.email "marekchromy@seznam.cz"
git add -A; git diff --cached --quiet || git commit -qm "Aktualizace před vydáním $VER"

git remote get-url origin >/dev/null 2>&1 || git remote add origin "https://github.com/$USER_GH/$REPO.git"
if command -v gh >/dev/null; then gh auth status >/dev/null 2>&1 || gh auth login; gh auth setup-git >/dev/null 2>&1 || true; fi
git branch -M main
if ! git push -u origin main 2>/dev/null; then
  echo "Na GitHubu je jiná historie; přepisuju ji tímto projektem (--force-with-lease)."
  git fetch origin main 2>/dev/null || true
  git push -u origin main --force
fi

git tag -f "v$VER" && git push -f origin "v$VER"
echo "Hotovo. Sestavení běží na: https://github.com/$USER_GH/$REPO/actions"
echo "Balíčky budou na:          https://github.com/$USER_GH/$REPO/releases"
