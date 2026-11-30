-- All Settlements Are Cities
--
-- Give every settlement a build queue. The engine tracks this as a count:
-- towns have 0, cities have 1. A global modifier adding +1 therefore turns
-- every newly founded settlement into a city without paying the upgrade cost.

INSERT INTO Types (Type, Kind)
VALUES ('MOD_ALL_CITIES_BUILD_QUEUE_TYPE', 'KIND_MODIFIER');

INSERT INTO DynamicModifiers (ModifierType, CollectionType, EffectType)
VALUES ('MOD_ALL_CITIES_BUILD_QUEUE_TYPE', 'COLLECTION_PLAYER_CITIES', 'EFFECT_CITY_ADJUST_BUILD_QUEUE');

INSERT INTO Modifiers (ModifierId, ModifierType)
VALUES ('MOD_ALL_CITIES_BUILD_QUEUE', 'MOD_ALL_CITIES_BUILD_QUEUE_TYPE');

INSERT INTO ModifierArguments (ModifierId, Name, Value)
VALUES
    ('MOD_ALL_CITIES_BUILD_QUEUE', 'Amount', 1),
    ('MOD_ALL_CITIES_BUILD_QUEUE', 'BuildQueue', 1),
    ('MOD_ALL_CITIES_BUILD_QUEUE', 'Count', 1),
    ('MOD_ALL_CITIES_BUILD_QUEUE', 'Value', 1);

INSERT INTO GameModifiers (ModifierId)
VALUES ('MOD_ALL_CITIES_BUILD_QUEUE');
