UndergroundPath_WestEntrance_Frlg_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, UndergroundPath_WestEntrance_OnTransition
	.byte 0

@ ARIA S-BLOCK (owner 2026-11-29, option 2): a League ranger stands on the stairs while the Lavender ghost is
@ active; once VAR_ARIA_STORY >= 19 (Varnell's call to Celadon) he stands aside and the path is open.
UndergroundPath_WestEntrance_OnTransition::
	call_if_ge VAR_ARIA_STORY, 19, UndergroundPath_WestEntrance_EventScript_AriaRangerAside
	end

UndergroundPath_WestEntrance_EventScript_AriaRangerAside::
	setobjectxyperm LOCALID_UNDERGROUND_WEST_ARIA_RANGER, 8, 6
	setobjectmovementtype LOCALID_UNDERGROUND_WEST_ARIA_RANGER, MOVEMENT_TYPE_FACE_LEFT
	return

UndergroundPath_WestEntrance_EventScript_BaldingMan::
	msgbox UndergroundPath_WestEntrance_Text_SleepyMonNearCeladon, MSGBOX_NPC
	end

UndergroundPath_WestEntrance_Text_SleepyMonNearCeladon::
	.string "I heard a sleepy Pokémon appeared\n"
	.string "out near Celadon City, too.$"

