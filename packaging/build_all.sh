#!/usr/bin/env bash
# Vše najednou: export + DEB + RPM + ZIP pro Windows.  VERSION=2.0.0 GODOT=godot ./packaging/build_all.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export VERSION="${VERSION:-2.0.0}"
bash ./packaging/export.sh all
bash ./packaging/build_deb.sh
bash ./packaging/build_rpm.sh
(cd build && zip -q "chalupa_${VERSION}_windows_x64.zip" chalupa.exe)
makensis -V1 -DVERSION="$VERSION" packaging/chalupa.nsi
echo; ls -la build/*.deb build/*.rpm build/*.zip build/*_setup.exe build/chalupa.exe
