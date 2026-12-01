# All Settlements Are Cities

A small Civ VII mod that makes every founded settlement a city from the moment it is founded, so the production/build queue is player-controlled instead of being locked behind town upgrading.

## What it changes

1. **Every settlement is promoted to a city**  
   Adds a game-wide modifier using the game's own `EFFECT_PROMOTE_TOWN_TO_CITY`, the same effect the age-transition respawn logic uses. A UI/gameplay script also calls `changeHasBuildQueue(1)` as a safety net when settlements initialize or change government level, so newly founded settlements get a player-controlled build queue immediately and for free.

2. **Age transitions no longer downgrade cities**  
   Overrides `scripts/age-transition-post-load.js` with a one-line change that disables the normal “revert non-capital cities to towns” step. This keeps all player-founded cities through every age transition without needing the Economic Golden Age legacy card.

## Install locally

From this directory:

```bash
./install.sh
```

The script looks for the game's user-data folder in the usual native, Snap, Flatpak, and Proton/Wine Steam locations, picks the most recently used one, and copies the mod into its `Mods` folder. It prints the detected path, for example:

```
~/snap/steam/common/My Games/Sid Meier's Civilization VII/Mods/erichlf-all-cities
```

To install somewhere else, point it at a `Mods` folder explicitly:

```bash
CIV7_MODS_DIR="/path/to/Mods" ./install.sh
```

`install.sh` builds the upload-ready copy with `package.sh` first, so the installed folder contains only the files the game needs.

Then start Civ VII, open **Mods** from the main menu, enable **All Settlements Are Cities**, and start a new game. A game restart is required after enabling any mod.

## Package for Steam Workshop

```bash
./package.sh
```

This validates the `.modinfo` (integer version, every referenced file present) and writes a clean folder to:

```
dist/erichlf-all-cities/
```

That folder is what you point the **Workshop Uploader** from the Civilization VII Modding SDK at. It contains the `.modinfo` and the mod files only — no `.git`, installer, license, or workshop assets. `dist/` is git-ignored.

Workshop page assets live in `workshop/`:

- `description.md` — copy for the Workshop page
- `preview.png` — 512×512 placeholder thumbnail; replace it with your own art before publishing

When updating, bump `version` in `all-cities.modinfo` to the next whole number (1 → 2 → 3) and upload to the same Workshop item. Do not change the mod `id`.

## Compatibility

- Works on every map, including the Earth maps. The vendored age-transition script is the current base-game file, so vanilla map and resource logic (including the Earth-specific resource placement) is untouched.
- Works from any starting age. The database modifier applies at game setup, and the UI fallback promotes any remaining towns on load, at turn start, and when settlements or ages change.
- No DLC required; only the `base-standard` module is referenced.

## Refreshing the vendored script

`scripts/age-transition-post-load.js` is a copy of the base-game script with one change: settlement regression at age transitions is disabled. After a game patch, refresh it from the installed game and re-apply that one change:

```bash
./tools/refresh-age-transition.sh
```

The script refuses to run if the guard line it patches no longer exists, so a patch cannot silently produce a wrong replacement.

## Notes and caveats

- This affects newly founded settlements. Captured or traded towns are not converted.
- Existing saves can be loaded, but settlements founded before the mod was enabled are not retroactively converted.
- The normal city-count cap / soft cap still applies; this does not remove settlement limits.
- Town-only mechanics (specializations and automatic Production-to-Gold conversion) no longer apply to settlements you found, because they are cities from the start.
- Changing the JS override requires a full game restart, not just a reload.
- The mod replaces `age-transition-post-load.js`. A game patch that changes that script can break the age-transition behaviour; refresh it with `tools/refresh-age-transition.sh` and retest after patches.
- To uninstall, delete the installed `erichlf-all-cities` folder from the `Mods` directory.

## License

MIT. See `LICENSE`.

Civilization VII mods are community content and are not officially supported by Firaxis or 2K.
