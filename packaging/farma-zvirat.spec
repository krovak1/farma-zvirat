Name:           farma-zvirat
Version:        @VERSION@
Release:        1
Summary:        Farma zvířat - point-and-click adventura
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
install -Dm755 %{_sourcedir}/farma-zvirat %{buildroot}%{_libdir}/farma-zvirat/farma-zvirat
install -d %{buildroot}%{_bindir}
ln -s %{_libdir}/farma-zvirat/farma-zvirat %{buildroot}%{_bindir}/farma-zvirat
install -Dm644 %{_sourcedir}/farma-zvirat.desktop %{buildroot}%{_datadir}/applications/farma-zvirat.desktop
install -Dm644 %{_sourcedir}/farma-zvirat-256.png %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/farma-zvirat.png
install -Dm644 %{_sourcedir}/farma-zvirat-128.png %{buildroot}%{_datadir}/icons/hicolor/128x128/apps/farma-zvirat.png

%files
%{_libdir}/farma-zvirat/
%{_bindir}/farma-zvirat
%{_datadir}/applications/farma-zvirat.desktop
%{_datadir}/icons/hicolor/*/apps/farma-zvirat.png

%post
gtk-update-icon-cache -q %{_datadir}/icons/hicolor 2>/dev/null || :
update-desktop-database -q %{_datadir}/applications 2>/dev/null || :

%postun
gtk-update-icon-cache -q %{_datadir}/icons/hicolor 2>/dev/null || :
update-desktop-database -q %{_datadir}/applications 2>/dev/null || :
