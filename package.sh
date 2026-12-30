#!/usr/bin/env bash
# Construit le paquet Debian : ./package.sh 1.0.0 crée dist/debussy_1.0.0_all.deb
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
version=${1:?"usage : ./package.sh VERSION"}
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
chmod 755 "$root"
app="$root/usr/share/debussy"
for f in *.py; do [[ $f == test_* ]] || [[ $f == main.py ]] || install -Dm644 "$f" "$app/$f"; done
install -Dm644 icons/logo.png "$app/icons/logo.png"
install -Dm644 README.md "$root/usr/share/doc/debussy/README.md"
install -Dm644 LICENSE "$root/usr/share/doc/debussy/copyright"
install -Dm644 icons/LICENSE-lucide.txt "$root/usr/share/doc/debussy/LICENSE-lucide.txt"
for n in 48 128 512; do install -Dm644 "icons/$n.png" "$root/usr/share/icons/hicolor/${n}x$n/apps/io.github.debussy.png"; done
install -d "$root/usr/bin" "$root/usr/share/applications" "$root/DEBIAN"
printf '#!/bin/sh\nexec /usr/bin/python3 /usr/share/debussy/app.py "$@"\n' > "$root/usr/bin/debussy"
chmod 755 "$root/usr/bin/debussy"
cat > "$root/usr/share/applications/io.github.debussy.desktop" <<D
[Desktop Entry]
Type=Application
Name=Debussy
Comment=Terminal pour les sessions Claude Code
Exec=/usr/bin/debussy
Icon=io.github.debussy
Categories=Development;TerminalEmulator;
StartupWMClass=io.github.debussy
D
cat > "$root/DEBIAN/control" <<D
Package: debussy
Version: $version
Architecture: all
Maintainer: kevinmichel-44 <kevinmichel-44@users.noreply.github.com>
Depends: python3 (>= 3.10), python3-gi, python3-gi-cairo, gir1.2-gtk-3.0, gir1.2-vte-2.91, librsvg2-common, adwaita-icon-theme, gsettings-desktop-schemas, git
Recommends: gh
Conflicts: cc-home
Replaces: cc-home
Section: devel
Priority: optional
Homepage: https://github.com/kevinmichel-44/debussy
Description: Terminal léger pour les sessions Claude Code
 Sessions, budget, worktrees, état des PR, plugins et serveurs MCP dans une seule fenêtre.
 La commande claude doit être installée à part.
D
chmod 644 "$root/usr/share/applications/"*.desktop "$root/DEBIAN/control"
mkdir -p dist
dpkg-deb --root-owner-group --build "$root" "dist/debussy_${version}_all.deb"
