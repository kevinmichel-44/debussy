#!/usr/bin/env bash
# Construit dist/debussy_VERSION_arm64.dmg sur un Mac : ./mac/build.sh 1.1.0
# Demande : brew install gtk+3 vte3 pygobject3 adwaita-icon-theme
set -euo pipefail
cd "$(dirname "$0")/.."
export VERSION=${1:?"usage : ./mac/build.sh VERSION"}
work=build/mac
rm -rf "$work" dist/debussy dist/Debussy.app
mkdir -p "$work/debussy.iconset" "$work/dmg" dist
for n in 16 32 128 256; do
  sips -z $n $n icons/512.png --out "$work/debussy.iconset/icon_${n}x$n.png" >/dev/null
  sips -z $((n * 2)) $((n * 2)) icons/512.png --out "$work/debussy.iconset/icon_${n}x$n@2x.png" >/dev/null
done
iconutil -c icns "$work/debussy.iconset" -o mac/debussy.icns
"$(brew --prefix)/bin/python3" -m venv --system-site-packages "$work/venv"
"$work/venv/bin/pip" install --quiet pyinstaller==6.22.3
"$work/venv/bin/pyinstaller" --noconfirm --log-level WARN --workpath "$work/pyi" --distpath dist mac/debussy.spec
codesign --verify --deep --strict dist/Debussy.app
cp -R dist/Debussy.app "$work/dmg/"
ln -s /Applications "$work/dmg/Applications"
hdiutil create -quiet -ov -volname Debussy -srcfolder "$work/dmg" -format UDZO "dist/debussy_${VERSION}_arm64.dmg"
du -sh dist/Debussy.app dist/*.dmg
