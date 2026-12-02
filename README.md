# Civ 6.5

A Civ VII mod that removes the parts that feel least like classic Civ: there are no towns, and you can turn off age transitions entirely. Works on any map and from any starting age.

## What it changes

1. **Every settlement is a city.**
   A game-wide modifier applies the game's own `EFFECT_PROMOTE_TOWN_TO_CITY`, and a UI script calls `changeHasBuildQueue(1)` as a safety net. Every town owned by any player — founded, captured, or traded — becomes a city with a player-controlled build queue.

2. **Softer age transitions.**
   The vendored `age-transition-post-load.js` disables three resets:
   - non-capital cities are no longer reverted to towns,
   - your treasury is no longer clamped at the transition,
   - your influence is no longer clamped at the transition.

3. **A No Age Transitions switch.**
   Civ VII already has a single-age mode, but it is defined as a multiplayer-only option and is hidden in single-player setup. The mod exposes it under **Advanced Setup** so you can play one continuous age. It is **off by default**; turn it on when you want it. The toggle's in-game label is **No Age Transitions**.

Combined with the game's native **Continuity** age-transition setting (and, on Update 1.4+, the option to lead one civilization across every age), this gets a normal campaign close to a Civ VI-style continuous run without losing Exploration or Modern content.

## Install locally

From this directory:

```bash
./install.sh
```

The script looks for the game's user-data folder in the usual native, Snap, Flatpak, and Proton/Wine Steam locations, picks the most recently used one, and copies the mod into its `Mods` folder. It prints the detected path, for example:

```
~/snap/steam/common/My Games/Sid Meier's Civilization VII/Mods/erichlf-civ65
```

To install somewhere else, point it at a `Mods` folder explicitly:

```bash
CIV7_MODS_DIR="/path/to/Mods" ./install.sh
```

`install.sh` builds the upload-ready copy with `package.sh` first, so the installed folder contains only the files the game needs. It also removes the old `erichlf-all-cities` folder if the mod was installed under its previous name.

Then start Civ VII, open **Mods** from the main menu, enable **Civ 6.5**, and start a new game. A game restart is required after enabling any mod.

## Package for Steam Workshop

```bash
./package.sh
```

This validates the `.modinfo` (integer version, every referenced file present) and writes a clean folder to:

```
dist/erichlf-civ65/
```

That folder is what you point the **Workshop Uploader** from the Civilization VII Modding SDK at. It contains the `.modinfo` and the mod files only — no `.git`, installer, license, or workshop assets. `dist/` is git-ignored.

Workshop page assets live in `workshop/`:

- `description.md` — copy for the Workshop page
- `preview.png` — 512×512 Workshop thumbnail, drawn by `tools/make-preview.py` from the game's own Skema Pro Livro and Core Sansar fonts:

  ```bash
  python3 tools/make-preview.py
  ```

  It needs Pillow and numpy; set `CIV7_GAME_DIR` if the game folder is not detected automatically.

When updating, bump `version` in `civ65.modinfo` to the next whole number (1 → 2 → 3) and upload to the same Workshop item. Do not change the mod `id`.

## Compatibility

- Works on every map, including the Earth maps. The vendored age-transition script is the current base-game file, so vanilla map and resource logic (including the Earth-specific resource placement) is untouched.
- Works from any starting age. The database modifier applies at game setup, and the UI fallback promotes any remaining towns on load, at turn start, and when settlements or ages change.
- No DLC required; only the `base-standard` module is referenced.

## Refreshing the vendored script

`scripts/age-transition-post-load.js` is a copy of the base-game script with the three changes listed above. After a game patch, refresh it from the installed game and re-apply them:

```bash
./tools/refresh-age-transition.sh
```

The script refuses to run if any of the lines it patches no longer exists, so a patch cannot silently produce a wrong replacement.

## Notes and caveats

- **No towns at all.** The UI sweep promotes every town owned by every player, including AI players and captured or traded settlements. That is intentional for a no-towns game, but it does change AI behaviour too.
- **No Age Transitions is a single age.** With it enabled you stay in your starting age; you will not see Exploration or Modern content. Leave it off to play the full game with softer transitions.
- The normal settlement cap and its soft penalties still apply; this does not remove settlement limits.
- Town-only mechanics (specializations and automatic Production-to-Gold conversion) do not apply, because there are no towns.
- Existing saves can be loaded, but the mod is designed for new games.
- Changing the JS override requires a full game restart, not just a reload.
- The mod replaces `age-transition-post-load.js`. A game patch that changes that script can break the age-transition behaviour; refresh it with `tools/refresh-age-transition.sh` and retest after patches.
- To uninstall, delete the installed `erichlf-civ65` folder from the `Mods` directory, or rename it back.

## License

MIT. See `LICENSE`.

Civilization VII mods are community content and are not officially supported by Firaxis or 2K.
