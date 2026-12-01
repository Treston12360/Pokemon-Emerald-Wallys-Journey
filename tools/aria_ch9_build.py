#!/usr/bin/env python3
"""Project ARIA ch. 9 "Cinnabar", 8b "Rocket Hideout", ch. 10 "Viridian" and 10b "the private request"
(idempotent; run from the repo root).

Owner's call 2026-11-29 (KANTO_PROJECT_ARIA.md "chapters 6 to 14"):
 9  Cinnabar opens after Seafoam (FLAG_ARIA_CINNABAR_OPEN). Blaine's Gym (full challenge) -> badge -> he gives the
    Mansion key (flip of FireRed: the Mansion is locked, the Gym is not). The Mansion has a tear; subtle signs Varnell's
    people were there (a diary with its last page freshly torn out). Blue arrives after you seal it and says what the
    old journals said (APPROVED lines), then leaves ("Smell you later" - owner's phrase).
 8b Varnell calls you ALONE: Rocket's research is sealed under the Game Corner; your badges open it. You find Rocket's
    inventory record (the Griseous Orb is on the League's list) and walk it to his Celadon office.
 10 Blue calls right after (APPROVED): "Varnell convinced me you deserve a shot" -> Viridian Gym opens -> 8th badge.
 10b Varnell's private request: secrecy sounds like safety; LOCKED last line "This is the last piece. Once I have it,
    everything can finally be made right." He gives the (forged) Transfer Pass.
Every other line DRAFT. FireRed's Bill/Sevii scene after Blaine is not started (Sevii is post-game).
VAR_ARIA_STORY: 35 -> 36 Blaine's badge (Mansion key) -> 37 Mansion tear + Blue -> 38 Varnell's call ->
39 inventory record found -> 40 record delivered -> 41 Blue's call (Viridian Gym open) -> 42 Blue's badge ->
43 Varnell asks you to come in -> 44 the private request done (Transfer Pass).
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from aria_text import strings, call_strings
from aria_ch6_build import obj, bg

def edit(m, objs=(), bgs=(), coords=()):
    p = os.path.join(ROOT, 'data/maps', m, 'map.json'); d = json.load(open(p))
    d['object_events'] = [o for o in d['object_events'] if 'ARIA9' not in o.get('local_id', '')] + list(objs)
    d['bg_events'] = [b for b in d['bg_events'] if not b.get('script', '').startswith('Aria_Ch9_')] + list(bgs)
    d['coord_events'] = [c for c in d['coord_events'] if not c.get('script', '').startswith('Aria_Ch9_')] + list(coords)
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')

def coord(x, y, script, var='VAR_TEMP_9', val='1'):
    return {"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var, "var_value": val, "script": script}

def rep(path, old, new):
    p = os.path.join(ROOT, path); s = open(p).read()
    if new in s: return
    assert old in s, (path, old[:60]); s = s.replace(old, new, 1); open(p, 'w').write(s)

def items():
    rep('include/constants/items.h', '    ITEM_CALIBRATION_LENS = 878, // Project ARIA ch. 4: does what FireRed\'s Silph Scope did (see GHOSTS_REVEALED)\n',
        '    ITEM_CALIBRATION_LENS = 878, // Project ARIA ch. 4: does what FireRed\'s Silph Scope did (see GHOSTS_REVEALED)\n'
        '    ITEM_ROCKET_INVENTORY = 879, // Project ARIA 8b: Rocket\'s inventory record (Rocket Hideout), for Varnell\n'
        '    ITEM_TRANSFER_PASS = 880, // Project ARIA 10b: Varnell\'s (forged) League transfer pass for the vault\n')
    rep('src/data/items.h', '''        .iconPic = gItemIcon_SilphScope,
        .iconPalette = gItemIconPalette_SilphScope,
    },
};''', '''        .iconPic = gItemIcon_SilphScope,
        .iconPalette = gItemIconPalette_SilphScope,
    },

    [ITEM_ROCKET_INVENTORY] =
    {
        .name = ITEM_NAME("Rocket Record"),
        .description = COMPOUND_STRING(
            "Team Rocket's old\\n"
            "inventory, from the\\n"
            "sealed hideout."),
        .price = 0,
        .importance = 1,
        .pocket = POCKET_KEY_ITEMS,
        .type = ITEM_USE_BAG_MENU,
        .fieldUseFunc = ItemUseOutOfBattle_CannotUse,
        .iconPic = gItemIcon_Letter,
        .iconPalette = gItemIconPalette_LavaCookieAndLetter,
    },

    [ITEM_TRANSFER_PASS] =
    {
        .name = ITEM_NAME("Transfer Pass"),
        .description = COMPOUND_STRING(
            "A League transfer\\n"
            "order from Dr.\\n"
            "Varnell."),
        .price = 0,
        .importance = 1,
        .pocket = POCKET_KEY_ITEMS,
        .type = ITEM_USE_BAG_MENU,
        .fieldUseFunc = ItemUseOutOfBattle_CannotUse,
        .iconPic = gItemIcon_CardKey,
        .iconPalette = gItemIconPalette_CardKey,
    },
};''')

def maps():
    M = 'data/maps/'
    # Cinnabar: the Gym opens with the island (not with the Mansion's Secret Key); the Mansion is locked until 36
    rep(M + 'CinnabarIsland_Frlg/scripts.inc', 'CinnabarIsland_EventScript_CheckUnlockGym::\n\tgoto_if_set FLAG_HIDE_POKEMON_MANSION_B1F_SECRET_KEY, CinnabarIsland_EventScript_UnlockGym\n',
        'CinnabarIsland_EventScript_CheckUnlockGym::\n\tcall Aria_Ch9_CinnabarOnTransition   @ ARIA: Gym open from the start, Mansion locked until Blaine\'s key\n\tgoto_if_set FLAG_ARIA_CINNABAR_OPEN, CinnabarIsland_EventScript_UnlockGym\n')
    edit('CinnabarIsland_Frlg', coords=[coord(8, 4, 'Aria_Ch9_MansionLocked')])
    # Blaine's Gym: no Bill / Sevii scene; the Mansion key after the badge
    g = M + 'CinnabarIsland_Gym_Frlg/scripts.inc'
    rep(g, '\tsetvar VAR_MAP_SCENE_CINNABAR_ISLAND, 1\n\tclearflag FLAG_HIDE_CINNABAR_BILL\n',
        '\t@ ARIA: FireRed\'s Bill / Sevii scene is not started (Sevii is post-game)\n\tcall Aria_Ch9_BlaineKey\n')
    # Mansion B1F: the tear, Blue; the torn diary page
    edit('PokemonMansion_B1F_Frlg', [
        obj('LOCALID_MANSION_ARIA9_TEAR', 'OBJ_EVENT_GFX_ARIA_TEAR', 8, 11, 'Aria_Ch9_MansionTear', 'FLAG_TEMP_11'),
        obj('LOCALID_MANSION_ARIA9_BLUE', 'OBJ_EVENT_GFX_BLUE', 3, 13, '0x0', 'FLAG_TEMP_12', 'MOVEMENT_TYPE_FACE_RIGHT')],
        coords=[coord(8, 12, 'Aria_Ch9_MansionTear'), coord(7, 12, 'Aria_Ch9_MansionTear'), coord(9, 12, 'Aria_Ch9_MansionTear')])
    rep(M + 'PokemonMansion_B1F_Frlg/scripts.inc', 'PokemonMansion_B1F_EventScript_DiarySep1st::\n\tmsgbox PokemonMansion_B1F_Text_MewtwoIsFarTooPowerful, MSGBOX_SIGN\n\tend\n',
        'PokemonMansion_B1F_EventScript_DiarySep1st::\n\tmsgbox PokemonMansion_B1F_Text_MewtwoIsFarTooPowerful, MSGBOX_SIGN\n\tmsgbox Aria_Ch9_Text_TornPage, MSGBOX_SIGN   @ ARIA: a hindsight clue\n\tend\n')
    rep(M + 'PokemonMansion_B1F_Frlg/scripts.inc', '\tmap_script MAP_SCRIPT_ON_LOAD, PokemonMansion_B1F_OnLoad\n',
        '\tmap_script MAP_SCRIPT_ON_LOAD, PokemonMansion_B1F_OnLoad\n\tmap_script MAP_SCRIPT_ON_TRANSITION, Aria_Ch9_MansionOnTransition\n')
    # Game Corner: the switch behind the poster is under a League seal until Varnell sends you (38)
    rep(M + 'CeladonCity_GameCorner_Frlg/scripts.inc', 'CeladonCity_GameCorner_EventScript_Poster::\n\tlockall\n',
        'CeladonCity_GameCorner_EventScript_Poster::\n\tlockall\n\tcall Aria_Ch9_Poster   @ ARIA: sealed by the League until 8b\n')
    # Rocket Hideout B1F: the inventory record (right room table), an old raid report (left room table)
    edit('RocketHideout_B1F_Frlg', bgs=[bg(24, 16, 'Aria_Ch9_Record'), bg(25, 16, 'Aria_Ch9_Record'),
                                        bg(5, 26, 'Aria_Ch9_RaidReport'), bg(6, 26, 'Aria_Ch9_RaidReport')])
    # Varnell's office: the delivery (40) and the private request (44)
    rep('data/scripts/aria_ch5.inc', 'Aria_Ch5_Varnell::\n\tlock\n\tfaceplayer\n', 'Aria_Ch5_Varnell::\n\tlock\n\tfaceplayer\n\tcall Aria_Ch9_Varnell   @ ARIA 8b / 10b\n')
    rep(M + 'ViridianCity_Frlg/scripts.inc', 'ViridianCity_Frlg_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, ViridianCity_OnTransition\n',
        'ViridianCity_Frlg_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, ViridianCity_OnTransition\n\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Aria_Ch9_ViridianOnFrame\n')
    rep(M + 'ViridianCity_Frlg/scripts.inc', 'ViridianCity_OnTransition::\n\tsetworldmapflag FLAG_WORLD_MAP_VIRIDIAN_CITY\n',
        'ViridianCity_OnTransition::\n\tsetworldmapflag FLAG_WORLD_MAP_VIRIDIAN_CITY\n\tcall Aria_Ch9_ViridianOnTransition\n')
    rep(g, '\tsetflag FLAG_GOT_TM38_FROM_BLAINE\n\tmsgbox CinnabarIsland_Gym_Text_FireBlastIsUltimateFireMove\n\trelease\n',
        '\tsetflag FLAG_GOT_TM38_FROM_BLAINE\n\tmsgbox CinnabarIsland_Gym_Text_FireBlastIsUltimateFireMove\n\tcall Aria_Ch9_BlaineKeyText\n\trelease\n')

T = {
 'MansionLocked': ["The door is locked. A League notice is taped to it:", "\"Unsafe structure. Entry by Gym Leader permission only.\""],
 'BlaineKey': ["One more thing.", "Strange things have been going on in that old mansion since the volcano started up. You've earned a look.",
               "{PLAYER} received the Mansion key from Blaine."],
 'TearHeld': ["{PLAYER} held up the Rift Scanner."],
 'TearSeal': ["The Rift Scanner locks on... The tear folds shut."],
 # APPROVED (owner's call 2026-11-29)
 'Blue1': ["You found it before I did. ...Good work.",
           "Did you read any of those old journals? The scientists here were trying to send things from one room to another.",
           "One time, what they sent didn't arrive. It came back hours later, cold and twisted, like it had been somewhere that wasn't here or there.",
           "They wrote it off as a failed test and never tried again."],
 'Blue2': ["...I've got some reports to write. Smell you later."],
 'TornPage': ["The page after this one has been torn out.", "The edge is still clean."],
 'PosterSealed': ["There's a switch behind the poster, under a metal plate stamped with the League's seal:",
                  "\"Sealed by order of the Pokémon League. Entry with Kanto badge clearance only.\""],
 'PosterOpen': ["The plate reads your badges... The League seal clicks open."],
 'Record': ["A thick binder. On the cover: \"Seized from Team Rocket. Transferred to Pokémon League custody.\"",
            "It's a list of everything Rocket stole... Rare stones, old relics, a Griseous Orb... Every entry ends with the same stamp: LEAGUE VAULT.",
            "{PLAYER} took the record for Dr. Varnell."],
 'RecordTaken': ["The rest of the binders are Rocket's old supply orders."],
 'RaidReport': ["An old report: \"Pokémon Tower. Structural damage: origin undetermined.",
                "Civilian victims recorded. One adult not identified.\""],
 'VarDeliver1': ["You found it. Rocket's own inventory.", "......",
                 "Thank you, {PLAYER}. There may be something in here we can compare against Silph's readings."],
 'ViridianLocked': ["Viridian Gym's doors are locked..."],
 'Var10b1': ["Thank you for coming. I'll be brief.",
             "There's one piece of equipment I still need. It was recovered from Team Rocket years ago, and the League keeps it sealed in the vault behind the Hall of Fame.",
             "The item's from the Rocket case. Dangerous in the wrong hands. That's why it's been sealed all these years.",
             "Transfers like this are handled quietly. The fewer people who know something like that is being moved, the safer it is.",
             "The paperwork's done. You just need to be the one to collect it. Only a Champion can enter the vault."],
 'GotPass': ["{PLAYER} received the Transfer Pass from Dr. Varnell."],
 # first page: the secret door directions (owner OK 2026-11-30); last page LOCKED (owner 2026-11-29)
 'Var10b2': ["The vault door is hidden in the Hall of Fame. Left wall, beside the middle pillar. Hold the pass up to the panel there.",
             "This is the last piece. Once I have it, everything can finally be made right."],
 'Var10bAfter': ["The Indigo Plateau is past Victory Road. Good luck, {PLAYER}."],
}
CALL8B = ["The Mansion readings you sent are fascinating.",
          "Team Rocket was studying these anomalies long before we were. Their research is still sealed under the Game Corner in Celadon.",
          "The League won't open it for my staff. But with your badges, {PLAYER}, they'll let you in.",
          "Bring me whatever you find. Records, inventories, anything."]
CALLBLUE = ["Hey. Varnell just called me.",            # APPROVED
            "He kept going on about how much you've helped. ...I can't argue with him. You've been there for every tear, and you never backed down.",
            "I'll be honest, I doubted you when Oak brought you in.",
            "But Varnell convinced me you deserve a shot.",
            "My Gym's been closed a long time. Come to Viridian. Let's see if you can earn that eighth badge."]
CALL10B = ["{PLAYER}. Congratulations on your eighth badge.",
           "Could you come by my office in Celadon? Alone, if you can. There's something I need to ask you."]

LOGIC = r'''@ Project ARIA — ch. 9 Cinnabar, 8b Rocket Hideout, ch. 10 Viridian, 10b. GENERATED by tools/aria_ch9_build.py.
@ VAR_ARIA_STORY: 35 -> 36 Blaine's badge + key, 37 Mansion tear + Blue, 38 Varnell's call, 39 record found,
@ 40 record delivered, 41 Blue's call (Viridian Gym open), 42 Blue's badge, 43 Varnell's call, 44 Transfer Pass.

Aria_Ch9_Return::
	return
Aria_Ch9_Release::
	releaseall
	end

@ ---- Cinnabar: the Mansion is locked until Blaine's key
Aria_Ch9_CinnabarOnTransition::
	setvar VAR_TEMP_9, 0
	goto_if_ge VAR_ARIA_STORY, 36, Aria_Ch9_Return
	setvar VAR_TEMP_9, 1
	return

Aria_Ch9_MansionLocked::
	lockall
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch9_Text_MansionLocked, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

@ called from Blaine's defeat script (badge given): the Mansion key
Aria_Ch9_BlaineKey::
	goto_if_ne VAR_ARIA_STORY, 35, Aria_Ch9_Return
	setvar VAR_ARIA_STORY, 36
	setvar VAR_TEMP_7, 1
	return
@ after the TM: Blaine hands over the Mansion key (only right after the badge)
Aria_Ch9_BlaineKeyText::
	goto_if_ne VAR_TEMP_7, 1, Aria_Ch9_Return
	setvar VAR_TEMP_7, 0
	msgbox Aria_Ch9_Text_BlaineKey, MSGBOX_DEFAULT
	return

@ ---- the Mansion (B1F): the tear, then Blue
Aria_Ch9_MansionOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	goto_if_ne VAR_ARIA_STORY, 36, Aria_Ch9_Return
	clearflag FLAG_TEMP_11
	setvar VAR_TEMP_9, 1
	return

Aria_Ch9_MansionTear::
	lockall
	goto_if_ne VAR_ARIA_STORY, 36, Aria_Ch9_Release
	setvar VAR_TEMP_9, 0
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch9_Text_TearHeld, MSGBOX_DEFAULT
	closemessage
	playse SE_SELECT
	delay 30
	playse SE_SELECT
	delay 16
	playse SE_SELECT
	delay 8
	setvar VAR_0x8004, 2
	setvar VAR_0x8005, 2
	setvar VAR_0x8006, 10
	setvar VAR_0x8007, 3
	special ShakeCamera
	waitstate
	playse SE_M_REFLECT
	fadescreenspeed FADE_TO_WHITE, 4
	removeobject LOCALID_MANSION_ARIA9_TEAR
	fadescreenspeed FADE_FROM_WHITE, 6
	msgbox Aria_Ch9_Text_TearSeal, MSGBOX_DEFAULT
	closemessage
	delay 20
	clearflag FLAG_TEMP_12
	addobject LOCALID_MANSION_ARIA9_BLUE
	applymovement LOCALID_MANSION_ARIA9_BLUE, Aria_Ch9_Movement_BlueIn
	waitmovement 0
	turnobject LOCALID_PLAYER, DIR_WEST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch9_Text_Blue1, MSGBOX_DEFAULT
	msgbox Aria_Ch9_Text_Blue2, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	applymovement LOCALID_MANSION_ARIA9_BLUE, Aria_Ch9_Movement_BlueOut
	waitmovement 0
	removeobject LOCALID_MANSION_ARIA9_BLUE
	setvar VAR_ARIA_STORY, 37
	@ 8b: right after, Varnell calls - you alone
	delay 40
	setspeaker SP_NAME_VARNELL
	pokenavcall Aria_Ch9_Text_Call8b
	waitmessage
	closemessage
	setspeaker SP_NAME_NONE
	setvar VAR_ARIA_STORY, 38
	releaseall
	end

Aria_Ch9_Movement_BlueIn:
	walk_right
	walk_right
	walk_right
	step_end
Aria_Ch9_Movement_BlueOut:
	walk_left
	walk_left
	walk_left
	step_end

@ ---- 8b the Game Corner poster: the League seal
Aria_Ch9_Poster::
	setspeaker SP_NAME_NONE
	goto_if_set FLAG_OPENED_ROCKET_HIDEOUT, Aria_Ch9_Return
	goto_if_ge VAR_ARIA_STORY, 38, Aria_Ch9_PosterOpen
	msgbox Aria_Ch9_Text_PosterSealed, MSGBOX_DEFAULT
	releaseall
	end
Aria_Ch9_PosterOpen::
	msgbox Aria_Ch9_Text_PosterOpen, MSGBOX_DEFAULT
	return

@ ---- 8b the inventory record (Rocket Hideout B1F)
Aria_Ch9_Record::
	lockall
	setspeaker SP_NAME_NONE
	goto_if_ne VAR_ARIA_STORY, 38, Aria_Ch9_RecordTaken
	msgbox Aria_Ch9_Text_Record, MSGBOX_DEFAULT
	giveitem ITEM_ROCKET_INVENTORY
	setvar VAR_ARIA_STORY, 39
	releaseall
	end
Aria_Ch9_RecordTaken::
	msgbox Aria_Ch9_Text_RecordTaken, MSGBOX_DEFAULT
	releaseall
	end

Aria_Ch9_RaidReport::
	msgbox Aria_Ch9_Text_RaidReport, MSGBOX_SIGN
	end

@ ---- the office (Varnell, called from Aria_Ch5's office scripts): 8b delivery (39 -> 40, Blue's call -> 41)
@ and 10b (43 -> 44)
Aria_Ch9_Varnell::
	goto_if_eq VAR_ARIA_STORY, 39, Aria_Ch9_Deliver
	goto_if_eq VAR_ARIA_STORY, 43, Aria_Ch9_Request
	goto_if_eq VAR_ARIA_STORY, 44, Aria_Ch9_RequestAfter
	return

Aria_Ch9_Deliver::
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch9_Text_VarDeliver1, MSGBOX_DEFAULT
	closemessage
	removeitem ITEM_ROCKET_INVENTORY
	setspeaker SP_NAME_NONE
	setvar VAR_ARIA_STORY, 40
	delay 40
	setspeaker SP_NAME_BLUE
	pokenavcall Aria_Ch9_Text_CallBlue
	waitmessage
	closemessage
	setspeaker SP_NAME_NONE
	setflag FLAG_ARIA_VIRIDIAN_GYM_OPEN
	setvar VAR_ARIA_STORY, 41
	release
	end

Aria_Ch9_Request::
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch9_Text_Var10b1, MSGBOX_DEFAULT
	closemessage
	giveitem ITEM_TRANSFER_PASS
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch9_Text_Var10b2, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	setvar VAR_ARIA_STORY, 44
	release
	end

Aria_Ch9_RequestAfter::
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch9_Text_Var10bAfter, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	release
	end

@ ---- 10b: leaving Viridian Gym with the 8th badge, Varnell calls (42 -> 43)
Aria_Ch9_ViridianOnTransition::
	goto_if_unset FLAG_KANTO_BADGE08_GET, Aria_Ch9_Return
	goto_if_ne VAR_ARIA_STORY, 41, Aria_Ch9_Return
	setvar VAR_ARIA_STORY, 42
	setvar VAR_TEMP_8, 1
	return

Aria_Ch9_ViridianOnFrame::
	map_script_2 VAR_TEMP_8, 1, Aria_Ch9_ViridianCall
	.2byte 0

Aria_Ch9_ViridianCall::
	lockall
	setvar VAR_TEMP_8, 0
	delay 30
	setspeaker SP_NAME_VARNELL
	pokenavcall Aria_Ch9_Text_Call10b
	waitmessage
	closemessage
	setspeaker SP_NAME_NONE
	setvar VAR_ARIA_STORY, 43
	releaseall
	end

'''

def write_inc():
    out = [LOGIC] + ['Aria_Ch9_Text_%s::\n%s\n' % (k, strings(b)) for k, b in T.items()]
    out.append('Aria_Ch9_Text_Call8b::\n%s\n' % call_strings(None, CALL8B))
    out.append('Aria_Ch9_Text_CallBlue::\n%s\n' % call_strings(None, CALLBLUE))
    out.append('Aria_Ch9_Text_Call10b::\n%s\n' % call_strings(None, CALL10B))
    open(os.path.join(ROOT, 'data/scripts/aria_ch9.inc'), 'w').write('\n'.join(out))

if __name__ == '__main__':
    items(); maps(); write_inc()
    rep('data/event_scripts.s', '\t.include "data/scripts/aria_ch8.inc"\n', '\t.include "data/scripts/aria_ch8.inc"\n\t.include "data/scripts/aria_ch9.inc"\n')
    print('ok')
