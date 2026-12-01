# All Settlements Are Cities

Every settlement you found becomes a city immediately, with a build queue you control from the first turn.

## What it does

- **Found a settlement, get a city.** Newly founded settlements are promoted with the game's own `EFFECT_PROMOTE_TOWN_TO_CITY` effect, the same one the age-transition logic uses, with a UI script fallback that calls `changeHasBuildQueue(1)`.
- **Cities stay cities.** The normal "revert non-capital cities to towns" step at age transitions is disabled, so your cities do not need the Economic Golden Age legacy card to survive into the next age.
- **Any map, any starting age.** Works on standard and Earth maps, and from Antiquity, Exploration, or Modern starts.

## Notes

- Designed for **new games**. Existing saves can be loaded, but settlements founded before the mod was enabled are not retroactively converted.
- Only **founded** settlements are affected. Captured or traded towns behave normally.
- The normal settlement cap and its soft penalties still apply.
- Town-only mechanics (specializations, automatic Production-to-Gold conversion) do not apply to settlements you found, because they are cities from the start.
- This mod replaces `age-transition-post-load.js`. A game patch that changes that script can break the age-transition behaviour; disable the mod until it is updated if you see problems after a patch.

## Compatibility

Uses only base-game content and the `base-standard` module. No DLC required.

## Source

https://github.com/erichlf/civ7-all-cities

Not affiliated with Firaxis or 2K. Civilization VII mods are created by the community and are not officially supported.
