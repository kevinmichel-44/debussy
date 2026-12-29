#!/usr/bin/env bash
# Installe le lanceur et l'entrée de menu. Désinstaller : ./install.sh --uninstall
set -euo pipefail
dir=$(cd "$(dirname "$(readlink -f "$0")")" && pwd)
bin="$HOME/.local/bin/cc-home"
desktop="$HOME/.local/share/applications/io.github.cc_home.desktop"
if [ "${1:-}" = "--uninstall" ]; then rm -f "$bin" "$desktop"; echo "cc-home désinstallé"; exit; fi
/usr/bin/python3 -c 'import gi; gi.require_version("Gtk","3.0"); gi.require_version("Vte","2.91")' ||
  { echo "Manque : sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-vte-2.91"; exit 1; }
if [ -e "$bin" ] && [ "$(readlink -f "$bin")" != "$dir/app.py" ]; then echo "$bin existe déjà"; exit 1; fi
mkdir -p "$(dirname "$bin")" "$(dirname "$desktop")"
chmod +x "$dir/app.py"
ln -sfn "$dir/app.py" "$bin"
cat > "$desktop" <<D
[Desktop Entry]
Type=Application
Name=cc-home
Comment=Terminal pour les sessions Claude Code
Exec=/usr/bin/python3 "$dir/app.py"
Icon=utilities-terminal
Categories=Development;TerminalEmulator;
StartupWMClass=io.github.cc_home
D
echo "Installé : $bin"
