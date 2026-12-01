#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

modinfo=""
while IFS= read -r candidate; do
  modinfo="$candidate"
  break
done < <(find "$repo_dir" -maxdepth 1 -type f -name '*.modinfo' -print | sort)

if [ -z "$modinfo" ]; then
  echo "error: no .modinfo file found in $repo_dir" >&2
  exit 1
fi

mod_id="$(sed -n 's/.*<Mod[[:space:]][^>]*id="\([^"]*\)".*/\1/p' "$modinfo" | head -n 1)"
version="$(sed -n 's/.*<Mod[[:space:]][^>]*version="\([^"]*\)".*/\1/p' "$modinfo" | head -n 1)"

if [ -z "$mod_id" ]; then
  echo "error: could not read the mod id from $(basename "$modinfo")" >&2
  exit 1
fi

case "$version" in
  ''|*[!0-9]*)
    echo "error: mod version must be a whole number, got '$version'" >&2
    exit 1
    ;;
esac

missing=0
while IFS= read -r item; do
  [ -n "$item" ] || continue
  if [ ! -e "$repo_dir/$item" ]; then
    echo "error: $(basename "$modinfo") references a missing file: $item" >&2
    missing=1
  fi
done < <(grep -o '<Item>[^<]*</Item>' "$modinfo" | sed -e 's|^<Item>||' -e 's|</Item>$||')

if [ "$missing" -ne 0 ]; then
  exit 1
fi

out_dir="${1:-$repo_dir/dist/$mod_id}"

mkdir -p "$out_dir"
rsync -a --delete \
  --exclude='.git' \
  --exclude='.gitignore' \
  --exclude='dist' \
  --exclude='install.sh' \
  --exclude='package.sh' \
  --exclude='README.md' \
  --exclude='LICENSE' \
  --exclude='workshop' \
  --exclude='tools' \
  "$repo_dir/" "$out_dir/"

echo "Packaged $mod_id version $version for upload:"
echo "  $out_dir"
echo
echo "Files:"
(cd "$out_dir" && find . -type f | sort | sed 's|^\./|  |')
