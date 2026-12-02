Name:           chalupa
Version:        @VERSION@
Release:        1
Summary:        Léto na chalupě - point-and-click adventura
License:        MIT
BuildArch:      x86_64
Recommends:     speech-dispatcher

# Exportovaná binárka Godotu má vložená data, strip nebo úprava by ji poškodily.
%global debug_package %{nil}
%global __strip /bin/true
%global __os_install_post %{nil}
%global _build_id_links none
AutoReqProv:    no
Requires:       libX11, libXcursor, libXi, libXinerama, libXrandr, mesa-libGL, fontconfig, alsa-lib

%description
Detektivní adventura na farmě Zlatý Klas, volně inspirovaná knihou Farma zvířat.
Kompletní hra s českým dabingem a třemi konci.

%prep

%build

%install
install -Dm755 %{_sourcedir}/chalupa %{buildroot}%{_libdir}/chalupa/chalupa
install -d %{buildroot}%{_bindir}
ln -s %{_libdir}/chalupa/chalupa %{buildroot}%{_bindir}/chalupa
install -Dm644 %{_sourcedir}/chalupa.desktop %{buildroot}%{_datadir}/applications/chalupa.desktop
install -Dm644 %{_sourcedir}/chalupa-256.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/chalupa.png
install -Dm644 %{_sourcedir}/chalupa-128.png %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/chalupa.png

%files
%{_libdir}/chalupa/
%{_bindir}/chalupa
%{_datadir}/applications/chalupa.desktop
%{_datadir}/icons/hicolor/*/apps/chalupa.png

%post
gtk-update-icon-cache -q %{_datadir}/icons/hicolor 2>/dev/null || :
update-desktop-database -q %{_datadir}/applications 2>/dev/null || :

%postun
gtk-update-icon-cache -q %{_datadir}/icons/hicolor 2>/dev/null || :
update-desktop-database -q %{_datadir}/applications 2>/dev/null || :
