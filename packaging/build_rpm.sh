#!/usr/bin/env bash
# RPM: VERSION=2.0.0 ./packaging/build_rpm.sh  ->  build/chalupa-<verze>-1.x86_64.rpm
# Potřebuje rpmbuild (Fedora: sudo dnf install rpm-build).
source "$(dirname "$0")/common.sh"
TOP="$PWD/build/rpm"
rm -rf "$TOP"; mkdir -p "$TOP"/{BUILD,RPMS,SOURCES,SPECS,SRPMS}
cp "$BIN" "$TOP/SOURCES/chalupa"
cp packaging/chalupa.desktop packaging/chalupa-256.png packaging/chalupa-128.png LICENSE "$TOP/SOURCES/"
sed "s/@VERSION@/${VERSION}/" packaging/chalupa.spec > "$TOP/SPECS/chalupa.spec"
rpmbuild -bb --define "_topdir $TOP" "$TOP/SPECS/chalupa.spec"
cp "$TOP"/RPMS/*/chalupa-*.rpm build/
ls -la build/chalupa-*.rpm
