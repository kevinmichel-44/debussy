#!/usr/bin/env bash
# Essaie l'application installée depuis le .dmg, sans Homebrew. Prévu pour une machine jetable : il renomme /opt/homebrew.
set -euo pipefail
[ "${CI:-}" = true ] || { echo "Réservé à la CI : ce script masque Homebrew."; exit 1; }
hdiutil attach -quiet -mountpoint /tmp/dmg "$1"
cp -R /tmp/dmg/Debussy.app /Applications/
hdiutil detach -quiet /tmp/dmg
sudo mv /opt/homebrew /opt/homebrew.off
trap 'sudo mv /opt/homebrew.off /opt/homebrew' EXIT
bin=/Applications/Debussy.app/Contents/MacOS/debussy
echo '{"session_id":"a","cost":{"total_cost_usd":1}}' | DEBUSSY_STATE=/tmp/st "$bin" statusline
test -s /tmp/st/usage/a.json && echo "OK relevé d'usage"
"$bin" > /tmp/direct.log 2>&1 & sleep 8
kill $! || { head -40 /tmp/direct.log; exit 1; }
echo "OK lancement direct"; head -20 /tmp/direct.log
open /Applications/Debussy.app
sleep 8
osascript -e 'tell application "System Events" to keystroke "t" using command down' || echo "frappe refusée"
sleep 3
screencapture -x "$2"
pid=$(pgrep -f "$bin" | head -1)
echo "OK ouverte par le Finder, pid $pid"
shell=$(pgrep -P "$pid" | head -1)
echo "OK shell enfant $(ps -o command= -p "$shell")"
ps eww -o command= -p "$shell" | tr ' ' '\n' | grep -E "^(PATH|LANG|GTK|GDK|GI_|XDG|DYLD|_PYI|TERM)" > /tmp/env || true
cat /tmp/env
if grep -qE "^(GTK|GDK|GI_|XDG|DYLD|_PYI)" /tmp/env; then echo "KO chemins internes transmis au shell"; exit 1; fi
osascript -e 'tell application "System Events" to keystroke "q" using command down'
sleep 3
if kill -0 "$pid" 2>/dev/null; then echo "KO Cmd+Q ne ferme pas l'application"; exit 1; fi
echo "OK Cmd+Q ferme l'application"
