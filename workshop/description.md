# Civ 6.5

Civ VII with the bits that feel least like classic Civ removed: there are no towns, and age transitions no longer demote your cities or clamp your gold and influence. Your civilization still moves from Antiquity to Exploration to Modern.

Works on any map and from any starting age. Age transitions are on by default and **Age Transition Impact** defaults to **Continuity**; a **No Age Transitions** switch is there if you want a single continuous age instead.

## What it does

- **No towns.** Every settlement owned by every player becomes a city with a player-controlled build queue — founded, captured, or traded.
- **Age transitions keep your empire.** You still advance from Antiquity to Exploration to Modern, and **Age Transition Impact** defaults to **Continuity**. Cities do not revert to towns, and your gold and influence are no longer clamped when the age changes. You can still pick **Regroup** if you want the harsher base-game reset.
- **Optional No Age Transitions switch.** Civ VII has a single-age mode, but it is multiplayer-only and hidden in single-player setup. This mod exposes it under **Advanced Setup**, so you can choose to play one continuous age. It is off by default, so normal campaigns are unaffected.

For a classic-Civ-style run that still sees every age: leave **No Age Transitions** off and keep **Age Transition Impact** on **Continuity** (the default). At each transition, choose whether to take a new civilization or stay as your current one. The mod does not force either choice.

## Notes

- **No Age Transitions** is optional and off by default. If you turn it on, you stay in your starting age and will not see Exploration or Modern content — a big change, so leave it off for a normal campaign.
- The normal settlement cap and its soft penalties still apply.
- Town-only mechanics (specializations, automatic Production-to-Gold) do not apply, because there are no towns.
- AI players also get cities, not towns.
- Designed for new games. Existing saves can be loaded, but the mod is designed for a fresh start.
- Works on every map, including the Earth maps.
- No DLC required.

## Compatibility

The mod replaces `age-transition-post-load.js` with the current base-game script plus three small changes. A game patch that changes that script can break the age-transition behaviour; the mod will be updated after patches.

## Source

https://github.com/erichlf/civ65

Not affiliated with Firaxis or 2K. Civilization VII mods are created by the community and are not officially supported.
