#!/bin/bash
# Test only a locally built image in a clean environment. Never supply an untrusted DMG.
set -euo pipefail
if [[ $# != 1 || ! -f "$1" || -L "$1" ]]; then
  echo "Expected one local test image" >&2
  exit 1
fi
root="$(cd "$(dirname "$0")/.." && pwd -P)"
image="$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")"
expected="$(shasum -a 256 "$image" | cut -d' ' -f1)"
printf '%s  %s\n' "$expected" "$(basename "$image")" | cmp - "$image.sha256"
hdiutil verify "$image"
mountpoint="$(mktemp -d)"
trap 'rmdir "$mountpoint"' EXIT
hdiutil attach -readonly -nobrowse -mountpoint "$mountpoint" "$image"
trap 'hdiutil detach "$mountpoint" && rmdir "$mountpoint"' EXIT
app="$mountpoint/Organizador IAs.app"
[[ -d "$app" && ! -L "$app" && -f "$mountpoint/Start Here.txt" ]]
[[ "$(readlink "$mountpoint/Applications")" == /Applications ]]
codesign --verify --deep --strict "$app"
for binary in "$app"/Contents/{MacOS,Frameworks}/*; do
  archs="$(lipo -archs "$binary")"
  [[ " $archs " == *" arm64 "* && " $archs " == *" x86_64 "* ]]
done
cd "$root"
for file in app/{organizar,manage}.py scripts/toolset.py packaging/desktop.py LICENSE NOTICE; do
  cmp "$file" "$app/Contents/Resources/$(basename "$file")"
done
for item in {en,pt-BR,de}.lproj/{Localizable,InfoPlist}.strings; do
  cmp "packaging/$item" "$app/Contents/Resources/$item"
  plutil -lint "$app/Contents/Resources/$item"
done
/usr/bin/python3 -IB tests/check_interface.py "$app/Contents/Resources"
/usr/bin/python3 -IB packaging/smoke.py "$app"
for test in tests/test_{classificacao,recuperacao,conflitos}.py; do
  /usr/bin/python3 -IB "$test" "$app"
done
[[ "$(shasum -a 256 "$image" | cut -d' ' -f1)" == "$expected" ]]
echo "Verified Universal 2 image and packaged behavior ($expected)"
