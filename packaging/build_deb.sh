#!/usr/bin/env bash
# DEB: VERSION=2.0.0 ./packaging/build_deb.sh  ->  build/chalupa_<verze>_amd64.deb
source "$(dirname "$0")/common.sh"
PKG=build/deb/chalupa_${VERSION}_amd64
rm -rf "$PKG"
install -Dm755 "$BIN" "$PKG/usr/lib/chalupa/chalupa"
install -d "$PKG/usr/bin"
ln -s /usr/lib/chalupa/chalupa "$PKG/usr/bin/chalupa"
install -Dm644 packaging/chalupa.desktop "$PKG/usr/share/applications/chalupa.desktop"
install -Dm644 packaging/chalupa-256.png "$PKG/usr/share/icons/hicolor/256x256/apps/chalupa.png"
install -Dm644 packaging/chalupa-128.png "$PKG/usr/share/icons/hicolor/128x128/apps/chalupa.png"
install -Dm644 LICENSE "$PKG/usr/share/doc/chalupa/copyright"
SIZE=$(du -sk "$PKG/usr" | cut -f1)
install -d "$PKG/DEBIAN"
cat > "$PKG/DEBIAN/control" <<CTL
Package: chalupa
Version: ${VERSION}
Section: games
Priority: optional
Architecture: amd64
Installed-Size: ${SIZE}
Depends: libc6, libgl1, libx11-6, libxcursor1, libxi6, libxinerama1, libxrandr2, libfontconfig1, libasound2t64 | libasound2 | libpulse0
Recommends: speech-dispatcher
Maintainer: Marek Chromý <marek.chromy@hornbach.com>
Description: Léto na chalupě - point-and-click adventura
 Detektivní adventura na farmě Zlatý Klas, volně inspirovaná knihou
 Farma zvířat. Kompletní hra s českým dabingem a třemi konci.
CTL
dpkg-deb --root-owner-group --build "$PKG" "build/chalupa_${VERSION}_amd64.deb"
echo "Hotovo: build/chalupa_${VERSION}_amd64.deb"
