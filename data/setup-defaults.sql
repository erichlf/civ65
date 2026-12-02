-- Civ 6.5 - game setup defaults
--
-- Two setup-screen defaults shape a Civ 6.5 game:
--
-- 1. Age Transition Impact defaults to Continuity, so ages still change but
--    most of the empire carries over. The game already defaults to this value;
--    setting it here pins the intent and keeps it stable if a patch changes the
--    base default. Players can still pick Regroup in Advanced Setup.
--
-- 2. The game already has a "No Age Transitions" option, but it is defined as
--    a multiplayer-only setup parameter, so it is hidden when you create a
--    single-player game. The engine option itself works in single player: the
--    game's own test automation sets it with Configuration.editGame().setSingleAge().
--    This exposes the existing parameter to single player, still off by
--    default; turn it on under Advanced Setup to play one continuous age.
--
-- If a future patch renames either parameter these UPDATEs simply match no
-- rows and the game keeps its normal behaviour.

UPDATE Parameters
SET DefaultValue = 'AGE_TRANSITION_SETTING_KEEP_MORE'
WHERE ParameterID = 'AgeTransitionSetting';

UPDATE Parameters
SET SupportsSinglePlayer = 1
WHERE ParameterID = 'SingleAgeGame';
