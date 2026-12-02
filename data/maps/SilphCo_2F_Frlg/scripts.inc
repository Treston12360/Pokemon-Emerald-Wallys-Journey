SilphCo_2F_Frlg_MapScripts::
	map_script MAP_SCRIPT_ON_LOAD, SilphCo_2F_OnLoad
	.byte 0

SilphCo_2F_OnLoad::
	call_if_unset FLAG_SILPH_2F_DOOR_1, EventScript_Close2FDoor1
	call_if_unset FLAG_SILPH_2F_DOOR_2, EventScript_Close2FDoor2
	end

SilphCo_2F_EventScript_ThunderWaveTutor::
	goto EventScript_ThunderWaveTutor
	end

SilphCo_2F_EventScript_FloorSign::
	msgbox SilphCo_2F_Text_FloorSign, MSGBOX_SIGN
	end

SilphCo_2F_EventScript_Connor::
	trainerbattle_single TRAINER_SCIENTIST_CONNOR, SilphCo_2F_Text_ConnorIntro, SilphCo_2F_Text_ConnorDefeat
	msgbox SilphCo_2F_Text_ConnorPostBattle, MSGBOX_AUTOCLOSE
	end

SilphCo_2F_EventScript_Jerry::
	trainerbattle_single TRAINER_SCIENTIST_JERRY, SilphCo_2F_Text_JerryIntro, SilphCo_2F_Text_JerryDefeat
	msgbox SilphCo_2F_Text_JerryPostBattle, MSGBOX_AUTOCLOSE
	end

SilphCo_2F_EventScript_Grunt1::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_23, SilphCo_2F_Text_Grunt1Intro, SilphCo_2F_Text_Grunt1Defeat
	msgbox SilphCo_2F_Text_Grunt1PostBattle, MSGBOX_AUTOCLOSE
	end

SilphCo_2F_EventScript_Grunt2::
	trainerbattle_single TRAINER_TEAM_ROCKET_GRUNT_24, SilphCo_2F_Text_Grunt2Intro, SilphCo_2F_Text_Grunt2Defeat
	msgbox SilphCo_2F_Text_Grunt2PostBattle, MSGBOX_AUTOCLOSE
	end

SilphCo_2F_Text_ConnorIntro::
	.string "Nobody goes up until I see your\n"
	.string "team. Something came through a pad\l"
	.string "on 4F this morning and bit a hole in\l"
	.string "a wall.$"

SilphCo_2F_Text_ConnorDefeat::
	.string "All right, all right!$"

SilphCo_2F_Text_ConnorPostBattle::
	.string "Silph runs containment drills twice\n"
	.string "a year. This is the first time it\l"
	.string "wasn't a drill.$"

SilphCo_2F_Text_JerryIntro::
	.string "Card Key or not, you battle me\n"
	.string "first. Drill rules: anyone going up\l"
	.string "proves they can handle what's loose\l"
	.string "up there.$"

SilphCo_2F_Text_JerryDefeat::
	.string "That'll do.$"

SilphCo_2F_Text_JerryPostBattle::
	.string "We keep the old drill manual by the\n"
	.string "stairs. Page one: stay calm. Page\l"
	.string "two... we never wrote page two.$"

SilphCo_2F_Text_Grunt1Intro::
	.string "No kids are allowed in here!$"

SilphCo_2F_Text_Grunt1Defeat::
	.string "Tough!$"

SilphCo_2F_Text_Grunt1PostBattle::
	.string "Diamond-shaped tiles are teleport\n"
	.string "blocks.\p"
	.string "They're transporters for this\n"
	.string "high-tech building.$"

SilphCo_2F_Text_Grunt2Intro::
	.string "Hey, kid!\n"
	.string "What are you wandering here for?$"

SilphCo_2F_Text_Grunt2Defeat::
	.string "I goofed!$"

SilphCo_2F_Text_Grunt2PostBattle::
	.string "Silph Co. will be associated with\n"
	.string "Team Rocket!$"

Text_ThunderWaveTeach::
	.string "Eeek!\n"
	.string "No! Stop! Help!\p"
	.string "Oh, you're not with Team Rocket.\n"
	.string "I'm sorry, I thought…\p"
	.string "Will you forgive me if I teach\n"
	.string "you the Thunder Wave technique?$"

Text_ThunderWaveDeclined::
	.string "Oh…\n"
	.string "But Thunder Wave is convenient…$"

Text_ThunderWaveWhichMon::
	.string "Which Pokémon should I teach\n"
	.string "Thunder Wave?$"

Text_ThunderWaveTaught::
	.string "Thunder Wave causes paralysis in\n"
	.string "the target Pokémon.\p"
	.string "A paralyzed Pokémon may be unable\n"
	.string "to move in battle.\p"
	.string "It's an Electric-type move, so it\n"
	.string "won't work on some Pokémon.$"

SilphCo_2F_Text_FloorSign::
	.string "Silph Co. Head Office\n"
	.string "2F$"

