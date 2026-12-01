#!/usr/bin/env bash
set -euo pipefail

mod_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
civ7_app_id="1295660"

modinfo="$(find "$mod_dir" -maxdepth 1 -type f -name '*.modinfo' -print -quit)"
if [ -z "$modinfo" ]; then
  echo "error: no .modinfo file found in $mod_dir" >&2
  exit 1
fi

mod_id="$(sed -n 's/.*<Mod[[:space:]][^>]*id="\([^"]*\)".*/\1/p' "$modinfo" | head -n 1)"
if [ -z "$mod_id" ]; then
  echo "error: could not read the mod id from $(basename "$modinfo")" >&2
  exit 1
fi

# The game stores user data in "My Games/Sid Meier's Civilization VII" on
# native Linux Steam. Snap and Flatpak wrap Steam in their own home
# directories, so add those locations too. Proton/Wine prefixes are included
# for installs that run the Windows build.
user_dirs=()

add_user_dir() {
  local candidate="$1"
  local existing
  if [ "${#user_dirs[@]}" -gt 0 ]; then
    for existing in "${user_dirs[@]}"; do
      if [ "$existing" = "$candidate" ]; then
        return
      fi
    done
  fi
  user_dirs+=("$candidate")
}

add_user_dir "$HOME/My Games/Sid Meier's Civilization VII"
add_user_dir "$HOME/Documents/My Games/Sid Meier's Civilization VII"
add_user_dir "$HOME/snap/steam/common/My Games/Sid Meier's Civilization VII"
add_user_dir "$HOME/.var/app/com.valvesoftware.Steam/My Games/Sid Meier's Civilization VII"
add_user_dir "${XDG_DATA_HOME:-$HOME/.local/share}/Civilization VII"
add_user_dir "$HOME/Library/Application Support/Civilization VII"

steam_roots=(
  "$HOME/.local/share/Steam"
  "$HOME/.steam/steam"
  "$HOME/.steam/root"
  "$HOME/snap/steam/common/.local/share/Steam"
  "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam"
  "$HOME/.var/app/com.valvesoftware.Steam/data/Steam"
)

for steam_root in "${steam_roots[@]}"; do
  [ -d "$steam_root" ] || continue

  add_user_dir "$steam_root/steamapps/compatdata/$civ7_app_id/pfx/drive_c/users/steamuser/Documents/My Games/Sid Meier's Civilization VII"
  add_user_dir "$steam_root/steamapps/compatdata/$civ7_app_id/pfx/drive_c/users/steamuser/My Documents/My Games/Sid Meier's Civilization VII"

  library_file="$steam_root/steamapps/libraryfolders.vdf"
  if [ -f "$library_file" ]; then
    while IFS= read -r library; do
      [ -n "$library" ] || continue
      add_user_dir "$library/steamapps/compatdata/$civ7_app_id/pfx/drive_c/users/steamuser/Documents/My Games/Sid Meier's Civilization VII"
      add_user_dir "$library/steamapps/compatdata/$civ7_app_id/pfx/drive_c/users/steamuser/My Documents/My Games/Sid Meier's Civilization VII"
    done < <(
      awk -F'"' '/^[[:space:]]*"path"/ { print $4 }' "$library_file" 2>/dev/null |
        sed 's/\\\\/\//g'
    )
  fi
done

has_civ7_data() {
  local dir="$1"
  [ -d "$dir" ] || return 1
  [ -f "$dir/AppOptions.txt" ] ||
    [ -f "$dir/Mods.sqlite" ] ||
    [ -d "$dir/Logs" ] ||
    [ -d "$dir/Mods" ]
}

file_mtime() {
  stat -c %Y "$1" 2>/dev/null || stat -f %m "$1" 2>/dev/null || echo 0
}

detect_user_dir() {
  local best_dir=""
  local best_mtime=0
  local dir marker mtime

  for dir in "${user_dirs[@]}"; do
    has_civ7_data "$dir" || continue

    mtime=0
    for marker in AppOptions.txt Mods.sqlite Logs Mods; do
      [ -e "$dir/$marker" ] || continue
      marker_mtime="$(file_mtime "$dir/$marker")"
      if [ "$marker_mtime" -gt "$mtime" ]; then
        mtime="$marker_mtime"
      fi
    done

    if [ "$mtime" -gt "$best_mtime" ]; then
      best_mtime="$mtime"
      best_dir="$dir"
    fi
  done

  if [ -n "$best_dir" ]; then
    printf '%s\n' "$best_dir"
    return
  fi

  # No user-data folder exists yet. Fall back to the root belonging to a
  # detected Steam install, or the normal native-Linux location.
  if [ -d "$HOME/snap/steam/common/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII" ]; then
    printf '%s\n' "$HOME/snap/steam/common/My Games/Sid Meier's Civilization VII"
  elif [ -d "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII" ]; then
    printf '%s\n' "$HOME/.var/app/com.valvesoftware.Steam/My Games/Sid Meier's Civilization VII"
  elif [ -d "$HOME/.local/share/Steam/steamapps/common/Sid Meier's Civilization VII" ]; then
    printf '%s\n' "$HOME/My Games/Sid Meier's Civilization VII"
  else
    printf '%s\n' "$HOME/My Games/Sid Meier's Civilization VII"
  fi
}

if [ -n "${CIV7_MODS_DIR:-}" ]; then
  dest="$CIV7_MODS_DIR"
else
  user_dir="$(detect_user_dir)"
  echo "Detected Civilization VII user data folder:"
  echo "  $user_dir"
  dest="$user_dir/Mods"
fi

mod_name="$(sed -n 's:.*<Name>\(.*\)</Name>.*:\1:p' "$modinfo" | head -n 1)"
mod_name="${mod_name:-$mod_id}"

"$mod_dir/package.sh" >/dev/null

mkdir -p "$dest"

# The mod used to ship as "erichlf-all-cities". Remove that folder so the game
# does not list two copies of the same mod after the rename.
legacy_dir="$dest/erichlf-all-cities"
if [ "$mod_id" != "erichlf-all-cities" ] && [ -d "$legacy_dir" ]; then
  rm -rf "$legacy_dir"
  echo "Removed the old erichlf-all-cities install."
fi

rsync -a --delete "$mod_dir/dist/$mod_id/" "$dest/$mod_id/"

echo "Installed $mod_name to:"
echo "  $dest/$mod_id"
