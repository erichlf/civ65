-- All Settlements Are Cities
--
-- The engine marks a newly founded settlement as a town only when its founding
-- unit has UNIT_CLASS_CREATE_TOWN and does NOT also have UNIT_CLASS_CREATE_CITY.
-- Adding the city tag to every FoundCity unit gives it a normal build queue
-- immediately, while leaving the town tag intact for AI, transition, and
-- land-claim behavior.

INSERT OR IGNORE INTO TypeTags (Tag, Type)
SELECT 'UNIT_CLASS_CREATE_CITY', t.Type
FROM Types AS t
WHERE t.Type IN (
    'UNIT_FOUNDER',       -- initial capital
    'UNIT_SETTLER',       -- standard settler
    'UNIT_NAGARIKA',      -- Maurya
    'UNIT_SOKEMAN',       -- Norman
    'UNIT_ZAMINDAR',      -- Mughal
    'UNIT_COLONIST',      -- Carthage
    'UNIT_VIET_KIEU',     -- Dai Viet
    'UNIT_DRUID'          -- Gaul
);
