# All Settlements Are Cities

A small Civ VII mod that makes every founded settlement a city from the moment it is founded, so the production/build queue is player-controlled instead of being locked behind town upgrading.

## What it changes

1. **Every settlement gets a build queue**  
   Adds a gameplay script that listens for settlement/city events and calls `settlement.changeHasBuildQueue(1)` on any town. This is the same state change used by the normal “upgrade to city” process and by age transitions, but it happens automatically and costs no gold.

2. **Age transitions no longer downgrade cities**  
   Overrides `scripts/age-transition-post-load.js` with a one-line change that disables the normal “revert non-capital cities to towns” step. This keeps all player-founded cities through every age transition without needing the Economic Golden Age legacy card.

## Install locally

From this directory:

```bash
./install.sh
```

The script copies the mod into:

```
~/snap/steam/common/My Games/Sid Meier's Civilization VII/Mods/erichlf-all-cities
```

Then start Civ VII, open **Mods** from the main menu, enable **All Settlements Are Cities**, and start a new game. A game restart is required after enabling any mod.

## Notes and caveats

- This affects newly founded settlements. Captured or traded towns are not converted.
- The normal city-count cap / soft cap still applies; this does not remove settlement limits.
- Town-only mechanics (specializations and automatic Production-to-Gold conversion) no longer apply to settlements you found, because they are cities from the start.
- Changing the JS override requires a full game restart, not just a reload.
- To uninstall, delete the installed `erichlf-all-cities` folder from the `Mods` directory.
