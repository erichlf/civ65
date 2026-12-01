#!/usr/bin/env bash
set -euo pipefail

repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
script_rel="Base/modules/base-standard/scripts/age-transition-post-load.js"
dest="$repo_dir/scripts/age-transition-post-load.js"

game_dir="${CIV7_GAME_DIR:-${1:-}}"

if [ -z "$game_dir" ]; then
  candidates=(
    "$HOME/snap/steam/common/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII"
    "$HOME/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII"
    "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII"
    "$HOME/Library/Application Support/Steam/steamapps/common/Sid Meier's Civilization VII"
  )
  for candidate in "${candidates[@]}"; do
    if [ -f "$candidate/$script_rel" ]; then
      game_dir="$candidate"
      break
    fi
  done
fi

if [ -z "$game_dir" ] || [ ! -f "$game_dir/$script_rel" ]; then
  echo "error: cannot find $script_rel" >&2
  echo "Pass the game install folder (the one containing Base/) or set CIV7_GAME_DIR." >&2
  exit 1
fi

src="$game_dir/$script_rel"
tmp="$(mktemp)"
trap 'rm -f "$tmp"' EXIT

require_once() {
  local pattern="$1" label="$2" count
  count="$(grep -cF "$pattern" "$src" || true)"
  if [ "$count" -ne 1 ]; then
    echo "error: expected one $label in $(basename "$src"), found $count" >&2
    echo "The base script changed; update tools/refresh-age-transition.sh." >&2
    exit 1
  fi
}

require_once 'if (!settlement.isCapital && !settlement.isTown) {' 'town-regression guard'
require_once 'function capGold(iPlayer) {' 'capGold() definition'
require_once 'function capInfluence(iPlayer) {' 'capInfluence() definition'

{
  cat <<'EOF'
// VENDORED BASE-GAME SCRIPT - three changes from the original.
//
// Source: Base/modules/base-standard/scripts/age-transition-post-load.js
// Refresh after a game patch with: ./tools/refresh-age-transition.sh
//
// Intended changes, all in this file:
//   1. regressCitiesToTowns(): cities are not reverted to towns at age
//      transitions.
//   2. capGold(): the treasury is not clamped at age transitions, so gold
//      carries over like a continuous campaign.
//   3. capInfluence(): influence is not clamped at age transitions.
//
// Everything else, including the Earth-map resource placement, is unchanged
// vanilla code.

EOF
  sed \
    -e 's/if (!settlement.isCapital && !settlement.isTown) {/if (false \&\& !settlement.isCapital \&\& !settlement.isTown) {/' \
    -e 's|function capGold(iPlayer) {|function capGold(iPlayer) {\n  return; // Civ 6.5: keep the treasury instead of clamping it at age transitions.|' \
    -e 's|function capInfluence(iPlayer) {|function capInfluence(iPlayer) {\n  return; // Civ 6.5: keep influence instead of clamping it at age transitions.|' \
    "$src"
} > "$tmp"

mv "$tmp" "$dest"
trap - EXIT

echo "Refreshed scripts/age-transition-post-load.js from:"
echo "  $src"
