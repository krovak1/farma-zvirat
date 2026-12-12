#!/usr/bin/env bash
# DEB: VERSION=2.0.0 ./packaging/build_deb.sh  ->  build/farma-zvirat_<verze>_amd64.deb
source "$(dirname "$0")/common.sh"
PKG=build/deb/farma-zvirat_${VERSION}_amd64
rm -rf "$PKG"
install -Dm755 "$BIN" "$PKG/usr/lib/farma-zvirat/farma-zvirat"
install -d "$PKG/usr/bin"
ln -s /usr/lib/farma-zvirat/farma-zvirat "$PKG/usr/bin/farma-zvirat"
install -Dm644 packaging/farma-zvirat.desktop "$PKG/usr/share/applications/farma-zvirat.desktop"
install -Dm644 packaging/farma-zvirat-256.png "$PKG/usr/share/icons/hicolor/256x256/apps/farma-zvirat.png"
install -Dm644 packaging/farma-zvirat-128.png "$PKG/usr/share/icons/hicolor/128x128/apps/farma-zvirat.png"
install -Dm644 LICENSE "$PKG/usr/share/doc/farma-zvirat/copyright"
SIZE=$(du -sk "$PKG/usr" | cut -f1)
install -d "$PKG/DEBIAN"
cat > "$PKG/DEBIAN/control" <<CTL
Package: farma-zvirat
Version: ${VERSION}
Section: games
Priority: optional
Architecture: amd64
Installed-Size: ${SIZE}
Depends: libc6, libgl1, libx11-6, libxcursor1, libxi6, libxinerama1, libxrandr2, libfontconfig1, libasound2t64 | libasound2 | libpulse0
Recommends: speech-dispatcher
Maintainer: Marek Chromý <marek.chromy@hornbach.com>
Description: Farma zvířat - point-and-click adventura
 Detektivní adventura na farmě Zlatý Klas, volně inspirovaná knihou
 Farma zvířat. Kompletní hra s českým dabingem a třemi konci.
CTL
dpkg-deb --root-owner-group --build "$PKG" "build/farma-zvirat_${VERSION}_amd64.deb"
echo "Hotovo: build/farma-zvirat_${VERSION}_amd64.deb"
