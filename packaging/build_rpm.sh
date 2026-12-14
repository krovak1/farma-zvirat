#!/usr/bin/env bash
# RPM: VERSION=2.0.0 ./packaging/build_rpm.sh  ->  build/farma-zvirat-<verze>-1.x86_64.rpm
# Potřebuje rpmbuild (Fedora: sudo dnf install rpm-build).
source "$(dirname "$0")/common.sh"
TOP="$PWD/build/rpm"
rm -rf "$TOP"; mkdir -p "$TOP"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
cp "$BIN" "$TOP/SOURCES/farma-zvirat"
cp packaging/farma-zvirat.desktop packaging/farma-zvirat-256.png packaging/farma-zvirat-128.png LICENSE "$TOP/SOURCES/"
sed "s/@VERSION@/${VERSION}/" packaging/farma-zvirat.spec > "$TOP/SPECS/farma-zvirat.spec"
rpmbuild -bb --define "_topdir $TOP" "$TOP/SPECS/farma-zvirat.spec"
cp "$TOP"/RPMS/*/farma-zvirat-*.rpm build/
ls -la build/farma-zvirat-*.rpm
