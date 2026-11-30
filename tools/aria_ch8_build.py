#!/usr/bin/env python3
"""Project ARIA ch. 8 "Seafoam" — puts the chapter into the game (idempotent; run from the repo root).

Owner's call 2026-11-29 (KANTO_PROJECT_ARIA.md "chapters 6 to 14"): a ranger keeps Seafoam closed until the Power Plant
is back on (warning lights run off the grid); inside, Blaine blocks the way down and tests you with a lighter team
(his Gym stays on Cinnabar); the tear is where Articuno was (no Articuno); sealing it calms the volcano; back up top
Blaine: "...the calmest it's been in years ... Come find me on Cinnabar." -> the eruption warning lifts.
All lines DRAFT (the call's wording where there was one).
VAR_ARIA_STORY: 32 ch. 7 done -> 33 Blaine's test won -> 34 Seafoam tear sealed -> 35 Blaine heads home = ch. 8
complete (FLAG_ARIA_CINNABAR_OPEN).
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from aria_text import strings
from aria_ch6_build import obj, bg

def edit(m, objs=(), bgs=(), coords=()):
    p = os.path.join(ROOT, 'data/maps', m, 'map.json'); d = json.load(open(p))
    d['object_events'] = [o for o in d['object_events'] if 'ARIA8' not in o.get('local_id', '')] + list(objs)
    d['bg_events'] = [b for b in d['bg_events'] if not b.get('script', '').startswith('Aria_Ch8_')] + list(bgs)
    d['coord_events'] = [c for c in d['coord_events'] if not c.get('script', '').startswith('Aria_Ch8_')] + list(coords)
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')

def coord(x, y, script, var='VAR_TEMP_9', val='1'):
    return {"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var, "var_value": val, "script": script}

def rep(path, old, new):
    p = os.path.join(ROOT, path); s = open(p).read()
    if new in s: return
    assert old in s, (path, old[:60]); s = s.replace(old, new, 1); open(p, 'w').write(s)

TEAM = """=== TRAINER_LEADER_BLAINE_SEAFOAM ===
Name: BLAINE
Class: Leader Frlg
Pic: Leader Blaine Frlg
Gender: Male
Music: Serious
Items: Hyper Potion / Hyper Potion
Double Battle: No
AI: Check Bad Move / Try To Faint / Check Viability

Rapidash
Level: 65
IVs: 25 HP / 25 Atk / 25 Def / 25 SpA / 25 SpD / 25 Spe

Magmar
Level: 65
IVs: 25 HP / 25 Atk / 25 Def / 25 SpA / 25 SpD / 25 Spe

Arcanine
Level: 67
IVs: 25 HP / 25 Atk / 25 Def / 25 SpA / 25 SpD / 25 Spe
"""

def trainers():
    p = os.path.join(ROOT, 'src/data/trainers_frlg.party'); s = open(p).read()
    s = re.sub(r'\n=== TRAINER_LEADER_BLAINE_SEAFOAM ===.*?(?=\n=== |\Z)', '', s, flags=re.S)
    s = s.rstrip('\n') + '\n\n' + TEAM
    open(p, 'w').write(s)
    p = os.path.join(ROOT, 'include/constants/opponents_frlg.h'); s = open(p).read()
    if 'TRAINER_LEADER_BLAINE_SEAFOAM' not in s:
        s = s.replace('\n#define TRAINERS_COUNT_FRLG ', '\n#define TRAINER_LEADER_BLAINE_SEAFOAM              KANTO_TRAINER(631) // ARIA ch. 8: Blaine\'s test in Seafoam (lighter team)\n\n#define TRAINERS_COUNT_FRLG ', 1)
        s = re.sub(r'#define TRAINERS_COUNT_FRLG\s+\d+', '#define TRAINERS_COUNT_FRLG                      632', s)
        s = s.replace('// ARIA ch. 6: Silph engineer\n\n#define TRAINER_LEADER_BLAINE_SEAFOAM', '// ARIA ch. 6: Silph engineer\n#define TRAINER_LEADER_BLAINE_SEAFOAM')
    open(p, 'w').write(s)

def maps():
    edit('SeafoamIslands_1F_Frlg', [
        obj('LOCALID_SEAFOAM_ARIA8_RANGER', 'OBJ_EVENT_GFX_POLICEMAN', 34, 19, 'Aria_Ch8_Ranger', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_LEFT'),
        obj('LOCALID_SEAFOAM_ARIA8_BLAINE', 'OBJ_EVENT_GFX_BLAINE', 28, 19, 'Aria_Ch8_Blaine', 'FLAG_TEMP_12')],
        coords=[coord(x, 20, 'Aria_Ch8_RangerStop') for x in (31, 32, 33)])
    edit('SeafoamIslands_B4F_Frlg', [
        obj('LOCALID_SEAFOAM_B4F_ARIA8_TEAR', 'OBJ_EVENT_GFX_ARIA_TEAR', 10, 3, 'Aria_Ch8_Tear', 'FLAG_TEMP_11')],
        coords=[coord(10, 4, 'Aria_Ch8_Tear'), coord(11, 4, 'Aria_Ch8_Tear')])
    rep('data/maps/SeafoamIslands_1F_Frlg/scripts.inc', 'SeafoamIslands_1F_OnTransition::\n',
        'SeafoamIslands_1F_OnTransition::\n\tcall Aria_Ch8_1FOnTransition\n')
    rep('data/maps/SeafoamIslands_1F_Frlg/scripts.inc', '\tmap_script MAP_SCRIPT_ON_TRANSITION, SeafoamIslands_1F_OnTransition\n',
        '\tmap_script MAP_SCRIPT_ON_TRANSITION, SeafoamIslands_1F_OnTransition\n\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Aria_Ch8_1FOnFrame\n')
    rep('data/maps/SeafoamIslands_B4F_Frlg/scripts.inc', 'SeafoamIslands_B4F_OnTransition::\n',
        'SeafoamIslands_B4F_OnTransition::\n\tcall Aria_Ch8_B4FOnTransition\n')

T = {
 'Ranger': ["Sorry, the cave's closed. The ice has been shifting and the currents are all wrong.",
            "Our warning lights inside run off the regional power grid, and it's been down for weeks. Nobody goes in until we can see what's happening in there."],
 'RangerOpen': ["The warning lights came back on when the Power Plant did. Go on in, but watch the ice."],
 'BlaineIntro': ["Hold it! Nobody goes down there.",
                 "The heat on Cinnabar isn't the volcano's own. It's coming up from under this cave. I moved my watch here to keep an eye on it.",
                 "I've heard the rumors about you. Strong, they say. Before I let anyone down there, I make sure. Show me!"],
 'BlaineDefeat': ["Hah! The rumors undersold you."],
 'BlaineAfter': ["You've proven yourself to me.", "Whatever is stirring up the mountain, it's deeper in the cave. Go on. I'll keep watch up here."],
 'BlaineWatch': ["Whatever is stirring up the mountain, it's deeper in the cave. Go on. I'll keep watch up here."],
 'TearHeld': ["{PLAYER} held up the Rift Scanner."],
 'TearHeat': ["Heat pours out of the tear. The ice around it is sweating."],
 'TearSeal': ["The Rift Scanner locks on... The tear folds shut. The air goes cold again."],
 'BlaineHome': ["Whatever you did down there... the mountain's the calmest it's been in years.",
                "I think it's time I took my Gym home. Come find me on Cinnabar."],
}

LOGIC = r'''@ Project ARIA — chapter 8 "Seafoam". GENERATED by tools/aria_ch8_build.py — edit there, not here.
@ VAR_ARIA_STORY: 32 -> 33 Blaine's test won, 34 tear sealed, 35 Blaine heads home (Cinnabar open) = ch. 8 complete.

@ ---- the ranger at the east entrance (Route 20 side) until the Power Plant is back on (32)
Aria_Ch8_1FOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	goto_if_ge VAR_ARIA_STORY, 35, Aria_Ch8_Return
	clearflag FLAG_TEMP_11
	goto_if_ge VAR_ARIA_STORY, 32, Aria_Ch8_1FBlaine
	setvar VAR_TEMP_9, 1
	return
Aria_Ch8_1FBlaine::
	clearflag FLAG_TEMP_12
	goto_if_le VAR_ARIA_STORY, 32, Aria_Ch8_Return
	setobjectxyperm LOCALID_SEAFOAM_ARIA8_BLAINE, 29, 18
	goto_if_ne VAR_ARIA_STORY, 34, Aria_Ch8_Return
	setvar VAR_TEMP_8, 1
Aria_Ch8_Return::
	return

Aria_Ch8_1FOnFrame::
	map_script_2 VAR_TEMP_8, 1, Aria_Ch8_BlaineHome
	.2byte 0

Aria_Ch8_RangerStop::
	lockall
	setspeaker SP_NAME_NONE
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	msgbox Aria_Ch8_Text_Ranger, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end

Aria_Ch8_Ranger::
	goto_if_ge VAR_ARIA_STORY, 32, Aria_Ch8_RangerOpen
	msgbox Aria_Ch8_Text_Ranger, MSGBOX_NPC
	end
Aria_Ch8_RangerOpen::
	msgbox Aria_Ch8_Text_RangerOpen, MSGBOX_NPC
	end

@ ---- Blaine on the ladder down (28,19): a test battle (lighter team), then he steps aside to (29,18)
Aria_Ch8_Blaine::
	lock
	faceplayer
	setspeaker SP_NAME_NONE
	goto_if_ge VAR_ARIA_STORY, 33, Aria_Ch8_BlaineWatch
	msgbox Aria_Ch8_Text_BlaineIntro, MSGBOX_DEFAULT
	closemessage
	trainerbattle_no_intro TRAINER_LEADER_BLAINE_SEAFOAM, Aria_Ch8_Text_BlaineDefeat
	msgbox Aria_Ch8_Text_BlaineAfter, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_SEAFOAM_ARIA8_BLAINE, Aria_Ch8_Movement_BlaineAside
	waitmovement 0
	setobjectxyperm LOCALID_SEAFOAM_ARIA8_BLAINE, 29, 18
	setvar VAR_ARIA_STORY, 33
	release
	end
Aria_Ch8_BlaineWatch::
	msgbox Aria_Ch8_Text_BlaineWatch, MSGBOX_DEFAULT
	release
	end

Aria_Ch8_Movement_BlaineAside:
	walk_up
	walk_right
	face_down
	step_end

@ ---- B4F: the tear where Articuno was
Aria_Ch8_B4FOnTransition::
	setflag FLAG_TEMP_11
	goto_if_ne VAR_ARIA_STORY, 33, Aria_Ch8_Return
	clearflag FLAG_TEMP_11
	setvar VAR_TEMP_9, 1
	return

Aria_Ch8_Tear::
	lockall
	goto_if_ne VAR_ARIA_STORY, 33, Aria_Ch8_Release
	setvar VAR_TEMP_9, 0
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch8_Text_TearHeat, MSGBOX_DEFAULT
	msgbox Aria_Ch8_Text_TearHeld, MSGBOX_DEFAULT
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
	removeobject LOCALID_SEAFOAM_B4F_ARIA8_TEAR
	fadescreenspeed FADE_FROM_WHITE, 6
	msgbox Aria_Ch8_Text_TearSeal, MSGBOX_DEFAULT
	closemessage
	setvar VAR_ARIA_STORY, 34
Aria_Ch8_Release::
	releaseall
	end

@ ---- back on 1F (arriving up the ladder at 34): Blaine heads home, the eruption warning lifts
Aria_Ch8_BlaineHome::
	lockall
	setvar VAR_TEMP_8, 0
	delay 16
	turnobject LOCALID_SEAFOAM_ARIA8_BLAINE, DIR_SOUTH
	turnobject LOCALID_PLAYER, DIR_NORTH
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch8_Text_BlaineHome, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_SEAFOAM_ARIA8_BLAINE
	removeobject LOCALID_SEAFOAM_ARIA8_RANGER
	fadescreen FADE_FROM_BLACK
	setflag FLAG_ARIA_CINNABAR_OPEN
	setvar VAR_ARIA_STORY, 35
	releaseall
	end

'''

def write_inc():
    out = [LOGIC] + ['Aria_Ch8_Text_%s::\n%s\n' % (k, strings(b)) for k, b in T.items()]
    open(os.path.join(ROOT, 'data/scripts/aria_ch8.inc'), 'w').write('\n'.join(out))

if __name__ == '__main__':
    trainers(); maps(); write_inc()
    rep('data/event_scripts.s', '\t.include "data/scripts/aria_ch7.inc"\n', '\t.include "data/scripts/aria_ch7.inc"\n\t.include "data/scripts/aria_ch8.inc"\n')
    print('ok')
