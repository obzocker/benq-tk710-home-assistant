#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
git clone -q --depth 1 --branch home-assistant https://github.com/obzocker/homeassistant-benqprojector "$work/integration"
git clone -q --depth 1 --branch home-assistant https://github.com/obzocker/benqprojector.py "$work/library"

target=custom_components/benqprojector
cp "$target/manifest.json" "$work/manifest.json"
rm -rf "$target"
cp -r "$work/integration/custom_components/benqprojector" "$target"
mkdir "$target/benqprojector"
cp -r "$work/library/benqprojector/"{__init__.py,benqclasses.py,benqconnection.py,configs} "$target/benqprojector/"
cp "$work/manifest.json" "$target/manifest.json"
cp LICENSE "$target/LICENSE"

# The Marketplace installs only this folder, so the library comes along instead of from PyPI
modified=$(grep -l '^from benqprojector\b' "$target"/*.py)
sed -i 's/^from benqprojector\b/from .benqprojector/' $modified
sed -i 's/"benqprojector\.configs"/f"{__package__}.configs"/' "$target/benqprojector/__init__.py"
grep -q 'f"{__package__}.configs"' "$target/benqprojector/__init__.py" ||
  { echo "The library no longer reads its model files from benqprojector.configs" >&2; exit 1; }
for file in $modified "$target/benqprojector/__init__.py"; do
  sed -i '1i # Modified by obzocker from the original by Rogier van Staveren' "$file"
done

{
  echo "homeassistant-benqprojector $(git -C "$work/integration" rev-parse HEAD)"
  echo "benqprojector.py $(git -C "$work/library" rev-parse HEAD)"
} > "$target/SOURCES"
