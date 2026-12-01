-- Civ 6.5
--
-- The game already has a "No Age Transitions" option, but it is defined as a
-- multiplayer-only setup parameter, so it is hidden when you create a
-- single-player game. The engine option itself works in single player: the
-- game's own test automation sets it with Configuration.editGame().setSingleAge().
--
-- This exposes the existing parameter to single player. It stays off by
-- default; turn it on under Advanced Setup to play one continuous age.
-- To make it the default instead, add: DefaultValue = '1'
--
-- If a future patch renames the parameter this UPDATE simply matches no rows
-- and the game keeps its normal behaviour.

UPDATE Parameters
SET SupportsSinglePlayer = 1
WHERE ParameterID = 'SingleAgeGame';
