#!/usr/bin/env bash
# Construit le paquet Debian : ./package.sh 1.0.0 crée dist/cc-home_1.0.0_all.deb
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
version=${1:?"usage : ./package.sh VERSION"}
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
chmod 755 "$root"
app="$root/usr/share/cc-home"
for f in *.py; do [[ $f == test_* ]] || [[ $f == main.py ]] || install -Dm644 "$f" "$app/$f"; done
install -Dm644 icons/logo.png "$app/icons/logo.png"
install -Dm644 README.md "$root/usr/share/doc/cc-home/README.md"
for n in 48 128 512; do install -Dm644 "icons/$n.png" "$root/usr/share/icons/hicolor/${n}x$n/apps/io.github.cc_home.png"; done
install -d "$root/usr/bin" "$root/usr/share/applications" "$root/DEBIAN"
printf '#!/bin/sh\nexec /usr/bin/python3 /usr/share/cc-home/app.py "$@"\n' > "$root/usr/bin/cc-home"
chmod 755 "$root/usr/bin/cc-home"
cat > "$root/usr/share/applications/io.github.cc_home.desktop" <<D
[Desktop Entry]
Type=Application
Name=cc-home
Comment=Terminal pour les sessions Claude Code
Exec=/usr/bin/cc-home
Icon=io.github.cc_home
Categories=Development;TerminalEmulator;
StartupWMClass=io.github.cc_home
D
cat > "$root/DEBIAN/control" <<D
Package: cc-home
Version: $version
Architecture: all
Maintainer: kevinmichel-44 <kevinmichel-44@users.noreply.github.com>
Depends: python3 (>= 3.10), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, gir1.2-vte-2.91, librsvg2-common, adwaita-icon-theme, git
Recommends: gh
Section: devel
Priority: optional
Homepage: https://github.com/kevinmichel-44/cc-home
Description: Terminal léger pour les sessions Claude Code
 Sessions, budget, worktrees, état des PR, plugins et serveurs MCP dans une seule fenêtre.
 La commande claude doit être installée à part.
D
chmod 644 "$root/usr/share/applications/"*.desktop "$root/DEBIAN/control"
mkdir -p dist
dpkg-deb --root-owner-group --build "$root" "dist/cc-home_${version}_all.deb"
