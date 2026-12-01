-- Civ 6.5 - every settlement is a city
--
-- Civ VII already has an effect that promotes a town to a city:
-- EFFECT_PROMOTE_TOWN_TO_CITY.  It is used by the age-transition respawn
-- logic.  Attaching it as a game-wide modifier makes it apply to every
-- player's settlements, including settlements founded later in the game.

INSERT INTO Types (Type, Kind)
VALUES ('MOD_ALL_CITIES_PROMOTE_TYPE', 'KIND_MODIFIER');

INSERT INTO DynamicModifiers (ModifierType, CollectionType, EffectType)
VALUES (
    'MOD_ALL_CITIES_PROMOTE_TYPE',
    'COLLECTION_PLAYER_CITIES',
    'EFFECT_PROMOTE_TOWN_TO_CITY'
);

INSERT INTO Modifiers (ModifierId, ModifierType)
VALUES ('MOD_ALL_CITIES_PROMOTE', 'MOD_ALL_CITIES_PROMOTE_TYPE');

INSERT INTO GameModifiers (ModifierId)
VALUES ('MOD_ALL_CITIES_PROMOTE');
