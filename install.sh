#!/usr/bin/env bash
set -euo pipefail

mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
dest="${CIV7_MODS_DIR:-$HOME/snap/steam/common/My Games/Sid Meier's Civilization VII/Mods}"

mkdir -p "$dest"
rsync -a --delete \
  --exclude='.git' \
  --exclude='.gitignore' \
  --exclude='install.sh' \
  "$mod_dir/" "$dest/erichlf-all-cities/"

echo "Installed All Settlements Are Cities to:"
echo "  $dest/erichlf-all-cities"
