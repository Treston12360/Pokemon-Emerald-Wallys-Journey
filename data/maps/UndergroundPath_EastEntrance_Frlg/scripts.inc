UndergroundPath_EastEntrance_Frlg_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, UndergroundPath_EastEntrance_OnTransition
	.byte 0

@ ARIA S-BLOCK (owner 2026-11-29, option 2): a League ranger stands on the stairs while the Lavender ghost is
@ active; once VAR_ARIA_STORY >= 19 (Varnell's call to Celadon) he stands aside and the path is open.
UndergroundPath_EastEntrance_OnTransition::
	call_if_ge VAR_ARIA_STORY, 19, UndergroundPath_EastEntrance_EventScript_AriaRangerAside
	end

UndergroundPath_EastEntrance_EventScript_AriaRangerAside::
	setobjectxyperm LOCALID_UNDERGROUND_EAST_ARIA_RANGER, 8, 6
	setobjectmovementtype LOCALID_UNDERGROUND_EAST_ARIA_RANGER, MOVEMENT_TYPE_FACE_LEFT
	return

UndergroundPath_EastEntrance_EventScript_Woman::
	msgbox UndergroundPath_EastEntrance_Text_DoYouGoToCeladonDeptStore, MSGBOX_NPC
	end

UndergroundPath_EastEntrance_Text_DoYouGoToCeladonDeptStore::
	.string "The Department Store in Celadon\n"
	.string "has a great selection.\p"
	.string "Do you go there very often?$"

