// All Settlements Are Cities
//
// Database modifiers are the primary fix (data/all-cities.sql uses the game's
// own EFFECT_PROMOTE_TOWN_TO_CITY).  This script is a safety net: it also
// calls the same gameplay state change that age transitions use when a town
// needs to become a city.

const ALL_CITIES_EVENTS = [
  "CityInitialized",
  "CityAddedToMap",
  "CityGovernmentLevelChanged",
  "CityCommandStarted",
  "UnitOperationStarted",
  "TurnBegin",
  "PlayerTurnActivated",
  "GameAgeEnded",
];

function allCitiesGetPlayers() {
  const players = [];

  if (typeof Players.getAlive === "function") {
    for (const player of Players.getAlive()) {
      if (player != null) players.push(player);
    }
    return players;
  }

  if (typeof Players.getAliveIds === "function") {
    for (const playerId of Players.getAliveIds()) {
      const player = Players.get(playerId);
      if (player != null) players.push(player);
    }
  }

  return players;
}

function allCitiesPromoteTowns(reason) {
  let promoted = 0;

  try {
    for (const player of allCitiesGetPlayers()) {
      const cityIds = player.Cities?.getCityIds?.() ?? [];
      for (const cityId of cityIds) {
        const settlement = Cities.get(cityId);
        if (settlement?.isTown && typeof settlement.changeHasBuildQueue === "function") {
          settlement.changeHasBuildQueue(1);
          promoted += 1;
          console.log(
            `All Settlements Are Cities: promoted ${settlement.name ?? cityId} to a city (${reason}).`
          );
        }
      }
    }
  } catch (error) {
    console.error("All Settlements Are Cities: promotion failed.", error);
  }

  return promoted;
}

for (const eventName of ALL_CITIES_EVENTS) {
  engine.on(eventName, () => allCitiesPromoteTowns(eventName));
}

if (typeof setInterval === "function") {
  setInterval(() => allCitiesPromoteTowns("periodic check"), 2500);
}

allCitiesPromoteTowns("initial load");
console.log("All Settlements Are Cities: script loaded.");
