SilphCo_1F_Frlg_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, SilphCo_1F_OnTransition
	map_script MAP_SCRIPT_ON_FRAME_TABLE, Aria_Ch6_Silph1FOnFrame
	.byte 0

SilphCo_1F_OnTransition::
	setworldmapflag FLAG_WORLD_MAP_SILPH_CO_1F
	call Aria_Ch6_Silph1FOnTransition
	end

SilphCo_1F_EventScript_Receptionist::
	msgbox SilphCo_1F_Text_WelcomePresidentInBoardroom, MSGBOX_NPC
	end

SilphCo_1F_EventScript_FloorSign::
	msgbox SilphCo_1F_Text_FloorSign, MSGBOX_SIGN
	end

SilphCo_1F_Text_WelcomePresidentInBoardroom::
	.string "Welcome.\p"
	.string "The President is in the boardroom\n"
	.string "on 11F.$"

SilphCo_1F_Text_FloorSign::
	.string "Silph Co. Head Office\n"
	.string "1F$"

