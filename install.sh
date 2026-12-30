#!/usr/bin/env bash
# Installe le lanceur et l'entrée de menu. Désinstaller : ./install.sh --uninstall
set -euo pipefail
dir=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
bin="$HOME/.local/bin/debussy"
desktop="$HOME/.local/share/applications/io.github.debussy.desktop"
icons="$HOME/.local/share/icons/hicolor"
if [ "${1:-}" = "--uninstall" ]; then rm -f "$bin" "$desktop" "$icons"/{48x48,128x128,512x512}/apps/io.github.debussy.png; echo "Debussy désinstallé"; exit; fi
/usr/bin/python3 -c 'import gi; gi.require_version("Gtk","3.0"); gi.require_version("Vte","2.91"); gi.require_foreign("cairo")' ||
  { echo "Manque : sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-3.0 gir1.2-vte-2.91"; exit 1; }
if [ -e "$bin" ] && [ "$(readlink -f "$bin")" != "$dir/app.py" ]; then echo "$bin existe déjà"; exit 1; fi
old="$HOME/.local/bin/cc-home"  # ancien nom de l'application
if [ "$(readlink -f "$old")" = "$dir/app.py" ]; then
  rm -f "$old" "$HOME/.local/share/applications/io.github.cc_home.desktop" "$icons"/{48x48,128x128,512x512}/apps/io.github.cc_home.png
fi
mkdir -p "$(dirname "$bin")" "$(dirname "$desktop")"
chmod +x "$dir/app.py"
ln -sfn "$dir/app.py" "$bin"
for n in 48 128 512; do install -Dm644 "$dir/icons/$n.png" "$icons/${n}x$n/apps/io.github.debussy.png"; done
touch "$icons"  # GNOME relit le dossier
cat > "$desktop" <<D
[Desktop Entry]
Type=Application
Name=Debussy
Comment=Terminal pour les sessions Claude Code
Exec=/usr/bin/python3 "$dir/app.py"
Icon=io.github.debussy
Categories=Development;TerminalEmulator;
StartupWMClass=io.github.debussy
D
echo "Installé : $bin"
