@ Project ARIA — S-BLOCK: the story's road blocks (owner-confirmed table, KANTO_PROJECT_ARIA.md §4, 2026-11-29).
@ Each block is opened by the chapter named in the table:
@   Saffron gates (Routes 5-8)   VAR_MAP_SCENE_ROUTE5_ROUTE6_ROUTE7_ROUTE8_GATES = 1   ch. 6 (quarantine lifted)
@   Underground Path east-west   VAR_ARIA_STORY >= 19                                  end of ch. 4 (Varnell's call)
@   Cycling Road (Routes 16/18)  FLAG_ARIA_CYCLING_ROAD_OPEN                           ch. 7
@   Sea routes 19 / 21           FLAG_ARIA_SEA_ROUTES_OPEN                             ch. 8
@   Cinnabar (Routes 20 / 21S)   FLAG_ARIA_CINNABAR_OPEN                               after Seafoam
@   Viridian Gym door            FLAG_ARIA_VIRIDIAN_GYM_OPEN (ViridianCity_Frlg)       ch. 10
@ Nugget Bridge needs nothing new: the ch. 3 officer at Cerulean's north exit already holds it.
@ Sea and Cinnabar triggers use VAR_TEMP_1: 0 = closed (the map's OnTransition sets 1 when open).

@ ---- Saffron gates: the gate maps' own guard scripts use Aria_Block_Text_SaffronCordon while the gate scene is 0

@ ---- Underground Path east-west: a League ranger stands on the stairs until the Tower is quiet
@ (each entrance map moves him aside in its own OnTransition)
Aria_Block_EventScript_UndergroundRanger::
	goto_if_ge VAR_ARIA_STORY, 19, Aria_Block_EventScript_UndergroundRangerOpen
	msgbox Aria_Block_Text_UndergroundClosed, MSGBOX_NPC
	end
Aria_Block_EventScript_UndergroundRangerOpen::
	msgbox Aria_Block_Text_UndergroundOpen, MSGBOX_NPC
	end

@ ---- Sea routes (Coast Guard) and Cinnabar (eruption warning)
Aria_Block_EventScript_SeaOnTransition::
	call_if_set FLAG_ARIA_SEA_ROUTES_OPEN, Aria_Block_EventScript_SetTemp1
	end
Aria_Block_EventScript_CinnabarOnTransition::
	call_if_set FLAG_ARIA_CINNABAR_OPEN, Aria_Block_EventScript_SetTemp1
	end
Aria_Block_EventScript_SetTemp1::
	setvar VAR_TEMP_1, 1
	return

Aria_Block_EventScript_SeaClosedGoBackUp::
	lockall
	msgbox Aria_Block_Text_SeaClosed
	closemessage
	applymovement LOCALID_PLAYER, Aria_Block_Movement_Up
	waitmovement 0
	releaseall
	end

Aria_Block_EventScript_CinnabarClosedGoBackUp::
	lockall
	msgbox Aria_Block_Text_CinnabarClosed
	closemessage
	applymovement LOCALID_PLAYER, Aria_Block_Movement_Up
	waitmovement 0
	releaseall
	end

Aria_Block_EventScript_CinnabarClosedGoBackRight::
	lockall
	msgbox Aria_Block_Text_CinnabarClosed
	closemessage
	applymovement LOCALID_PLAYER, Aria_Block_Movement_Right
	waitmovement 0
	releaseall
	end

Aria_Block_Movement_Up::
	face_up
	walk_up
	step_end

Aria_Block_Movement_Right::
	face_right
	walk_right
	step_end

@ approved 2026-11-29
Aria_Block_Text_UndergroundClosed::
	.string "Sorry, the Underground Path is\n"
	.string "closed.\p"
	.string "Our instruments have been going wild\n"
	.string "down there ever since the trouble at\l"
	.string "the Pokémon Tower started. Until it\l"
	.string "settles, nobody goes through.$"

@ approved 2026-11-29
Aria_Block_Text_UndergroundOpen::
	.string "Readings dropped right off. Whatever\n"
	.string "was going on in that tower, it's\l"
	.string "quiet now. The path's open.$"

@ DRAFT (KANTO_SCRIPT.md) — not yet approved
Aria_Block_Text_SaffronCordon::
	.string "Sorry, Saffron's closed. The League\n"
	.string "put a cordon around the whole city.\p"
	.string "Strange readings in the middle of\n"
	.string "town. Nobody without clearance goes\l"
	.string "in until they know what it is.$"

@ DRAFT (KANTO_SCRIPT.md) — not yet approved
Aria_Block_Text_CyclingRoadClosed::
	.string "Sorry, Cycling Road's closed.\p"
	.string "Part of the road came down in the\n"
	.string "tremors. The repair crews are still\l"
	.string "out there.$"

@ DRAFT (KANTO_SCRIPT.md) — not yet approved
Aria_Block_Text_SeaClosed::
	.string "A Coast Guard boat pulls up beside\n"
	.string "you.\p"
	.string "Turn back, please! The sea routes\n"
	.string "are closed.\p"
	.string "The currents out here have been\n"
	.string "running the wrong way. Nobody goes\l"
	.string "out until we know why.$"

@ DRAFT (KANTO_SCRIPT.md) — not yet approved
Aria_Block_Text_CinnabarClosed::
	.string "A Coast Guard boat pulls up beside\n"
	.string "you.\p"
	.string "…You can't go any closer! Cinnabar\n"
	.string "Island is under an eruption warning.\l"
	.string "Everyone's been evacuated.$"
