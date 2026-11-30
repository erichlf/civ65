// All Settlements Are Cities
//
// The engine represents a town as "no build queue" and a city as "has build
// queue".  Age transitions use settlement.changeHasBuildQueue(-1) to turn
// cities back into towns, so we use the same API in the other direction.
//
// Listen for several events so this works for newly founded settlements,
// settlements in loaded games, and settlements after an age transition.

const ALL_CITIES_PROMOTION_EVENTS = [
  "CityInitialized",
  "CityAddedToMap",
  "CityGovernmentLevelChanged",
  "CityCommandStarted",
  "UnitOperationStarted",
  "TurnBegin",
  "PhaseBegin",
  "PlayerTurnActivated",
  "PlayerAgeTransitionComplete",
  "GameAgeEnded",
];

function getAllCitiesPlayers() {
  const players = [];

  if (typeof Players.getAliveIds === "function") {
    for (const playerId of Players.getAliveIds()) {
      const player = Players.get(playerId);
      if (player != null) players.push(player);
    }
  }

  if (players.length === 0 && typeof Players.getAlive === "function") {
    for (const player of Players.getAlive()) {
      if (player != null) players.push(player);
    }
  }

  return players;
}

function promoteTownsToCities() {
  for (const player of getAllCitiesPlayers()) {
    const cityIds = player.Cities?.getCityIds?.() ?? [];
    for (const cityId of cityIds) {
      const settlement = Cities.get(cityId);
      if (settlement?.isTown && typeof settlement.changeHasBuildQueue === "function") {
        settlement.changeHasBuildQueue(1);
        console.log(`All Settlements Are Cities: promoted ${settlement.name ?? cityId} to a city.`);
      }
    }
  }
}

for (const eventName of ALL_CITIES_PROMOTION_EVENTS) {
  engine.on(eventName, promoteTownsToCities);
}

console.log("All Settlements Are Cities: gameplay script loaded.");
