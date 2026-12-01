# Civ 6.5

Civ VII, but with the bits that feel least like classic Civ removed: there are no towns, and you can turn off age transitions entirely.

Works on any map and from any starting age.

## What it does

- **No towns.** Every settlement owned by every player becomes a city with a player-controlled build queue — founded, captured, or traded.
- **Softer age transitions.** Cities do not revert to towns, and your gold and influence are no longer clamped when the age changes.
- **No Age Transitions switch.** Civ VII has a single-age mode, but it is multiplayer-only and hidden in single-player setup. This mod exposes it under **Advanced Setup**, so you can choose to play one continuous age. It is off by default.

For the closest thing to a Civ VI campaign without losing Exploration or Modern content: leave **No Age Transitions** off, and pick **Continuity** under Age Transition Impact. On Update 1.4+, you can also choose to lead one civilization across every age.

## Notes

- **No Age Transitions** means a single age. You stay in your starting age and will not see Exploration or Modern content. That is the point, but it is a big change — leave it off for a normal campaign.
- The normal settlement cap and its soft penalties still apply.
- Town-only mechanics (specializations, automatic Production-to-Gold) do not apply, because there are no towns.
- AI players also get cities, not towns.
- Designed for new games. Existing saves can be loaded, but the mod is designed for a fresh start.
- Works on every map, including the Earth maps.
- No DLC required.

## Compatibility

The mod replaces `age-transition-post-load.js` with the current base-game script plus three small changes. A game patch that changes that script can break the age-transition behaviour; the mod will be updated after patches.

## Source

https://github.com/erichlf/civ7-all-cities

Not affiliated with Firaxis or 2K. Civilization VII mods are created by the community and are not officially supported.
