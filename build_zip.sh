#!/bin/sh
# Build data-access.zip for upload to Claude (Cowork → Customize → + → Skills).
set -e
cd "$(dirname "$0")"
B=$(mktemp -d)
rm -f data-access.zip
mkdir -p "$B/data-access/scripts" "$B/data-access/references" "$B/data-access/examples"
cp SKILL.md README.md LICENSE config.example.json "$B/data-access/"
cp scripts/dakit.py scripts/keystore.sh "$B/data-access/scripts/"
cp references/*.md "$B/data-access/references/"
cp examples/* "$B/data-access/examples/"
(cd "$B" && zip -r -q "$OLDPWD/data-access.zip" data-access)
rm -rf "$B"
echo "built data-access.zip"
