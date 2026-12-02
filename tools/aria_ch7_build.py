#!/usr/bin/env python3
"""Project ARIA ch. 7 "Fuchsia" — puts the chapter into the game (idempotent; run from the repo root).

Owner's call 2026-11-29 (KANTO_PROJECT_ARIA.md "chapters 6 to 14"): Safari Zone with Blue -> Janine's Gym ->
Varnell's call -> Power Plant with Blue (three generators; the tear closes by itself). No Zapdos.
Approved in the call: the Safari gate scene, Blue's "It's not just where", the "back to back" lines, Blue's Power Plant
lines. DRAFT: Varnell's call, Janine's lines, Blue's Power Plant hand-off, generator text.
VAR_ARIA_STORY: 28 ch. 6 done -> 29 Safari gate -> 30 Safari tear sealed -> 31 Varnell's call (after the tear AND
Janine's badge) -> 32 Power Plant done = ch. 7 complete (Seafoam opens). VAR_ARIA_SUB1 = met Blue at the plant door, VAR_ARIA_SUB2 = generators on (1 + 2).
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from aria_text import strings, call_strings
from aria_ch6_build import obj, bg, edit_map

def rep(path, old, new):
    p = os.path.join(ROOT, path); s = open(p).read()
    if new in s: return
    assert old in s, (path, old[:60]); s = s.replace(old, new, 1); open(p, 'w').write(s)

def set_text(path, label, boxes):
    p = os.path.join(ROOT, path); t = open(p).read()
    i = t.index(label + '::\n'); j = i + len(label) + 3; k = j
    while t[k:k+9] == '\t.string ': k = t.index('\n', k) + 1
    t = t[:j] + strings(boxes) + '\n' + t[k:]; open(p, 'w').write(t)

def maps():
    # rename helper: edit_map strips 'ARIA6' objects; use our own marker
    def edit(m, objs=(), bgs=(), coords=()):
        p = os.path.join(ROOT, 'data/maps', m, 'map.json'); d = json.load(open(p))
        d['object_events'] = [o for o in d['object_events'] if 'ARIA7' not in o.get('local_id', '')] + list(objs)
        d['bg_events'] = [b for b in d['bg_events'] if not b.get('script', '').startswith('Aria_Ch7_')] + list(bgs)
        d['coord_events'] = [c for c in d['coord_events'] if not c.get('script', '').startswith('Aria_Ch7_')] + list(coords)
        open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    def coord(x, y, script, var='VAR_TEMP_9', val='1'):
        return {"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var, "var_value": val, "script": script}
    edit('FuchsiaCity_SafariZone_Entrance_Frlg', [
        obj('LOCALID_SAFARI_ARIA7_WARDEN', 'OBJ_EVENT_GFX_OLD_MAN_1', 3, 5, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_RIGHT'),
        obj('LOCALID_SAFARI_ARIA7_BLUE', 'OBJ_EVENT_GFX_BLUE', 5, 5, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_LEFT')])
    edit('SafariZone_West_Frlg', [
        obj('LOCALID_SAFARI_W_ARIA7_TEAR', 'OBJ_EVENT_GFX_ARIA_TEAR', 9, 13, 'Aria_Ch7_SafariTear', 'FLAG_TEMP_11'),
        obj('LOCALID_SAFARI_W_ARIA7_BLUE', 'OBJ_EVENT_GFX_BLUE', 12, 12, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_LEFT'),
        obj('LOCALID_SAFARI_W_ARIA7_KABUTO', 'OBJ_EVENT_GFX_SPECIES(KABUTO)', 11, 11, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_LEFT'),
        obj('LOCALID_SAFARI_W_ARIA7_OMANYTE', 'OBJ_EVENT_GFX_SPECIES(OMANYTE)', 11, 14, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_LEFT')],
        coords=[coord(13, y, 'Aria_Ch7_SafariTear') for y in range(10, 15)])
    edit('PowerPlant_Frlg', [
        obj('LOCALID_POWER_PLANT_ARIA7_BLUE', 'OBJ_EVENT_GFX_BLUE', 5, 36, '0x0', 'FLAG_TEMP_11'),
        obj('LOCALID_POWER_PLANT_ARIA7_BLUE2', 'OBJ_EVENT_GFX_BLUE', 6, 11, '0x0', 'FLAG_TEMP_12', 'MOVEMENT_TYPE_FACE_LEFT'),
        obj('LOCALID_POWER_PLANT_ARIA7_TEAR', 'OBJ_EVENT_GFX_ARIA_TEAR', 3, 12, 'Aria_Ch7_PlantTear', 'FLAG_TEMP_13')],
        bgs=[bg(5, 25, 'Aria_Ch7_Gen1'), bg(6, 25, 'Aria_Ch7_Gen1'), bg(27, 15, 'Aria_Ch7_Gen2'), bg(28, 15, 'Aria_Ch7_Gen2'),
             bg(8, 11, 'Aria_Ch7_Gen3')])
    # map script hooks
    M = 'data/maps/'
    rep(M + 'FuchsiaCity_SafariZone_Entrance_Frlg/scripts.inc',
        'FuchsiaCity_SafariZone_Entrance_Frlg_MapScripts::\n\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, FuchsiaCity_SafariZone_Entrance_OnFrame\n',
        'FuchsiaCity_SafariZone_Entrance_Frlg_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, Aria_Ch7_SafariGateOnTransition\n\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, FuchsiaCity_SafariZone_Entrance_OnFrame\n')
    rep(M + 'FuchsiaCity_SafariZone_Entrance_Frlg/scripts.inc',
        'FuchsiaCity_SafariZone_Entrance_OnFrame::\n',
        'FuchsiaCity_SafariZone_Entrance_OnFrame::\n\tmap_script_2 VAR_TEMP_9, 1, Aria_Ch7_SafariGate   @ ARIA ch. 7\n')
    p = os.path.join(ROOT, M + 'SafariZone_West_Frlg/scripts.inc'); t = open(p).read()
    if 'Aria_Ch7_SafariWestOnTransition' not in t:
        head = t.split('\n', 1)[0]
        if 'map_script' not in t.split('.byte 0', 1)[0]:
            t = t.replace(head + '\n\t.byte 0', head + '\n\tmap_script MAP_SCRIPT_ON_TRANSITION, Aria_Ch7_SafariWestOnTransition\n\t.byte 0', 1)
        else:
            t = t.replace(head + '\n', head + '\n\tmap_script MAP_SCRIPT_ON_TRANSITION, Aria_Ch7_SafariWestOnTransition\n', 1)
        open(p, 'w').write(t)
    p = os.path.join(ROOT, M + 'PowerPlant_Frlg/scripts.inc'); t = open(p).read()
    if 'Aria_Ch7_PlantOnTransition' not in t:
        head = t.split('\n', 1)[0]
        t = t.replace(head + '\n', head + '\n\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Aria_Ch7_PlantOnFrame\n', 1)
        t = t.replace('PowerPlant_OnTransition::\n', 'PowerPlant_OnTransition::\n\tcall Aria_Ch7_PlantOnTransition\n', 1)
        open(p, 'w').write(t)
    # Janine (Fuchsia Gym): her own lines (were Koga's FireRed text); the Varnell call after her badge
    g = M + 'FuchsiaCity_Gym_Frlg/scripts.inc'
    rep(g, '\tsetflag FLAG_GOT_TM06_FROM_KOGA\n\tmsgbox FuchsiaCity_Gym_Text_KogaExplainTM06\n\trelease\n\tend\n',
        '\tsetflag FLAG_GOT_TM06_FROM_KOGA\n\tmsgbox FuchsiaCity_Gym_Text_KogaExplainTM06\n\tcall Aria_Ch7_TryCall\n\trelease\n\tend\n')
    for lab, key in [('KogaIntro', 'JanineIntro'), ('KogaDefeat', 'JanineDefeat'), ('KogaPostBattle', 'JaninePost'),
                     ('KogaExplainSoulBadge', 'JanineBadge'), ('ReceivedTM06FromKoga', 'JanineGotTM'), ('KogaExplainTM06', 'JanineTM')]:
        set_text(g, 'FuchsiaCity_Gym_Text_' + lab, T[key])
    # the fossil Pokémon that came through stay in Area 3 (owner 2026-11-29): three of the Venonat slots
    p = os.path.join(ROOT, 'src/data/wild_encounters.json'); s = open(p).read()
    for lab in ('sSafariZoneWest_FireRed', 'sSafariZoneWest_LeafGreen'):
        i = s.index('"base_label": "%s"' % lab); j = s.index('"land_mons"', i); k = s.index(']', j)
        blk = s[j:k]
        spans = [m.span() for m in re.finditer(r'"min_level": \d+,\s*"max_level": \d+,\s*"species": "SPECIES_[A-Z_]+"', blk)]
        for slot, (sp, lv) in sorted({4: ('KABUTO', 31), 8: ('OMANYTE', 31), 10: ('AERODACTYL', 33)}.items(), reverse=True):
            x, y = spans[slot]; old = blk[x:y]
            ind = re.search(r'\n(\s*)"max_level"', old).group(1)
            new = '"min_level": %d,\n%s"max_level": %d,\n%s"species": "SPECIES_%s"' % (lv, ind, lv, ind, sp)
            blk = blk[:x] + new + blk[y:]
        s = s[:j] + blk + s[k:]
    open(p, 'w').write(s)

T = {
 # approved in the call
 'Warden': ["I've worked this park thirty years. I know every Pokémon in it. Yesterday a ranger got chased out of Area 3 by an Aerodactyl."],
 'BlueG1': ["Aerodactyl don't live anywhere anymore. They're fossils."],
 'Warden2': ["Tell that to my ranger."],
 'BlueG2': ["I checked your readings from Saffron. You were right. Two numbers that should've matched didn't. I missed it.",
            "...There's something in there. I was going to go alone. Come on."],
 'BlueT1': ["It's not just where they came from. It's when.", "This thing is reaching back."],
 'BlueT2': ["Mt. Moon. Cerulean. Lavender. Saffron. Now this.",
            "They used to be months apart. Now they're coming back to back.",
            "Whatever's causing this, it's speeding up."],
 'BlueP1': ["My scanner's been jumping since we walked in. Same readings as the Safari Zone.",
            "Whatever's reaching back in time... it's close to here."],
 'BlueP3': ["...We didn't seal that. It closed on its own.", "Something on the other end pulled it shut."],
 # DRAFT
 'TearHeld': ["{PLAYER} held up the Rift Scanner."],
 'TearSeal': ["The Rift Scanner locks on... The tear folds shut."],
 'BlueT3': ["...I'll write this one up. Go see Janine if you haven't. I'll be in touch."],
 'BlueP2': ["There's a tear in the back room, by the big generator. The scanner can't touch it.",
            "This place has been dead for years. Get the generators running. I'll keep an eye on it."],
 'Gen': ["The generator is off. Turn it on?"],
 'GenOn': ["{PLAYER} switched the generator on!", "Somewhere in the building, machines hum to life."],
 'GenAlready': ["The generator is humming."],
 'Gen3NotYet': ["The main generator won't start. The two smaller generators need to be running first."],
 'Gen3Off': ["The main generator is off. Turn it on?"],
 'PlantTear': ["The Rift Scanner can't get a lock. The tear is too strong."],
 'PlantSurge': ["The lights flare! The Rift Scanner spikes..."],
 'PlantAfter': ["The main generator is humming."],
 'BlueP4': ["...That spike wasn't the plant. Something pulled on all this power at once.",
            "...Must have been a surge. Old wiring."],
 'JanineIntro': ["So you're the trainer everyone in Saffron keeps talking about.",
                 "I just got back from League business, and the first thing waiting for me is a challenger. Fine.",
                 "My father taught me to strike from the shadows. My Ghost Pokémon don't need shadows. They are the shadows!"],
 'JanineDefeat': ["...You saw through every one of them.", "Here. The Soul Badge is yours."],
 'JaninePost': ["Venoshock hits twice as hard when the foe is already poisoned. My father swore by it.",
                "...I still use it. Don't tell him."],
 'JanineBadge': ["With the Soul Badge, the League lets you use Surf here in Kanto.", "Take this, too."],
 'JanineGotTM': ["{PLAYER} received TM55 from Janine."],
 'JanineTM': ["TM55 is Venoshock. My family's technique, handed down for generations."],
}
CALL = ["A tear reaching back in time... Remarkable. Blue's right to be careful.",
        "These readings need far more power than my equipment has. The Power Plant on Route 10 has been offline for years. If you could get it running again, we'd be able to track this properly.",
        "...I'm sorry. I know I keep asking more of you."]

LOGIC = r'''@ Project ARIA — chapter 7 "Fuchsia". GENERATED by tools/aria_ch7_build.py — edit there, not here.
@ VAR_ARIA_STORY: 28 -> 29 Safari gate, 30 Safari tear sealed, 31 Varnell's call (tear + Janine's badge),
@ 32 Power Plant (ch. 7 complete; Seafoam's ranger stands aside). VAR_ARIA_SUB1: Blue met at the door, VAR_ARIA_SUB2: generators (bit 1 = first, 2 = second).

@ ---- 7.1 Safari Zone gate: the warden and Blue
Aria_Ch7_SafariGateOnTransition::
	setflag FLAG_TEMP_11
	goto_if_ne VAR_ARIA_STORY, 28, Aria_Ch7_Return
	clearflag FLAG_TEMP_11
	setvar VAR_TEMP_9, 1
Aria_Ch7_Return::
	return

Aria_Ch7_SafariGate::
	lockall
	setvar VAR_TEMP_9, 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkUp
	waitmovement 0
	turnobject LOCALID_PLAYER, DIR_WEST
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch7_Text_Warden, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_PLAYER, DIR_EAST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch7_Text_BlueG1, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_PLAYER, DIR_WEST
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch7_Text_Warden2, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_PLAYER, DIR_EAST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch7_Text_BlueG2, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	applymovement LOCALID_SAFARI_ARIA7_BLUE, Aria_Ch7_Movement_BlueIntoSafari
	waitmovement 0
	removeobject LOCALID_SAFARI_ARIA7_BLUE
	setvar VAR_ARIA_STORY, 29
	releaseall
	end

Aria_Ch7_Movement_BlueIntoSafari:
	walk_up
	walk_left
	walk_up
	walk_up
	walk_up
	step_end

@ ---- 7.2 Area 3 (Safari Zone West): the tear that reaches back in time
Aria_Ch7_SafariWestOnTransition::
	setflag FLAG_TEMP_11
	goto_if_ne VAR_ARIA_STORY, 29, Aria_Ch7_Return
	clearflag FLAG_TEMP_11
	setvar VAR_TEMP_9, 1
	return

Aria_Ch7_SafariTear::
	lockall
	goto_if_ne VAR_ARIA_STORY, 29, Aria_Ch7_Release
	setvar VAR_TEMP_9, 0
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch7_Text_BlueT1, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch7_Text_TearHeld, MSGBOX_DEFAULT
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
	removeobject LOCALID_SAFARI_W_ARIA7_TEAR
	removeobject LOCALID_SAFARI_W_ARIA7_KABUTO
	removeobject LOCALID_SAFARI_W_ARIA7_OMANYTE
	fadescreenspeed FADE_FROM_WHITE, 6
	msgbox Aria_Ch7_Text_TearSeal, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch7_Text_BlueT2, MSGBOX_DEFAULT
	msgbox Aria_Ch7_Text_BlueT3, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_SAFARI_W_ARIA7_BLUE
	fadescreen FADE_FROM_BLACK
	setvar VAR_ARIA_STORY, 30
	call Aria_Ch7_TryCall
	releaseall
	end
Aria_Ch7_Release::
	releaseall
	end

@ ---- 7.3 Varnell's call: once the Safari tear is sealed AND Janine's badge is won (either order)
Aria_Ch7_TryCall::
	goto_if_ne VAR_ARIA_STORY, 30, Aria_Ch7_Return
	goto_if_unset FLAG_KANTO_BADGE05_GET, Aria_Ch7_Return
	closemessage
	delay 30
	setspeaker SP_NAME_VARNELL
	pokenavcall Aria_Ch7_Text_Call
	waitmessage
	closemessage
	setspeaker SP_NAME_NONE
	setvar VAR_ARIA_STORY, 31
	return

@ ---- 7.4 the Power Plant: Blue at the door, three generators, the tear that closes on its own
Aria_Ch7_PlantOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	setflag FLAG_TEMP_13
	goto_if_ne VAR_ARIA_STORY, 31, Aria_Ch7_Return
	clearflag FLAG_TEMP_13
	goto_if_ne VAR_ARIA_SUB1, 0, Aria_Ch7_PlantBlueInBack
	clearflag FLAG_TEMP_11
	setvar VAR_TEMP_9, 1
	return
Aria_Ch7_PlantBlueInBack::
	clearflag FLAG_TEMP_12
	return

Aria_Ch7_PlantOnFrame::
	map_script_2 VAR_TEMP_9, 1, Aria_Ch7_PlantDoor
	.2byte 0

@ the player comes in at (5,38): Blue waits at (5,36)
Aria_Ch7_PlantDoor::
	lockall
	setvar VAR_TEMP_9, 0
	applymovement LOCALID_PLAYER, Common_Movement_WalkUp
	waitmovement 0
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch7_Text_BlueP1, MSGBOX_DEFAULT
	msgbox Aria_Ch7_Text_BlueP2, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_POWER_PLANT_ARIA7_BLUE
	clearflag FLAG_TEMP_12
	addobject LOCALID_POWER_PLANT_ARIA7_BLUE2
	fadescreen FADE_FROM_BLACK
	setvar VAR_ARIA_SUB1, 1
	releaseall
	end

Aria_Ch7_Gen1::
	lockall
	goto_if_ne VAR_ARIA_STORY, 31, Aria_Ch7_GenIdle
	goto_if_eq VAR_ARIA_SUB2, 1, Aria_Ch7_GenAlready
	goto_if_eq VAR_ARIA_SUB2, 3, Aria_Ch7_GenAlready
	msgbox Aria_Ch7_Text_Gen, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Aria_Ch7_Release
	addvar VAR_ARIA_SUB2, 1
	goto Aria_Ch7_GenOn
Aria_Ch7_Gen2::
	lockall
	goto_if_ne VAR_ARIA_STORY, 31, Aria_Ch7_GenIdle
	goto_if_ge VAR_ARIA_SUB2, 2, Aria_Ch7_GenAlready
	msgbox Aria_Ch7_Text_Gen, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Aria_Ch7_Release
	addvar VAR_ARIA_SUB2, 2
Aria_Ch7_GenOn::
	playse SE_PC_LOGIN
	msgbox Aria_Ch7_Text_GenOn, MSGBOX_DEFAULT
	releaseall
	end
Aria_Ch7_GenAlready::
Aria_Ch7_GenIdle::
	msgbox Aria_Ch7_Text_GenAlready, MSGBOX_DEFAULT
	releaseall
	end

@ the main generator, beside the tear (where Zapdos used to sit)
Aria_Ch7_Gen3::
	lockall
	goto_if_ne VAR_ARIA_STORY, 31, Aria_Ch7_Gen3After
	goto_if_ne VAR_ARIA_SUB2, 3, Aria_Ch7_Gen3NotYet
	msgbox Aria_Ch7_Text_Gen3Off, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Aria_Ch7_Release
	playse SE_PC_LOGIN
	msgbox Aria_Ch7_Text_GenOn, MSGBOX_DEFAULT
	closemessage
	playse SE_THUNDER
	fadescreenspeed FADE_TO_WHITE, 2
	fadescreenspeed FADE_FROM_WHITE, 2
	msgbox Aria_Ch7_Text_PlantSurge, MSGBOX_DEFAULT
	closemessage
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, 1
	setvar VAR_0x8006, 20
	setvar VAR_0x8007, 4
	special ShakeCamera
	waitstate
	playse SE_M_REFLECT
	fadescreenspeed FADE_TO_WHITE, 6
	removeobject LOCALID_POWER_PLANT_ARIA7_TEAR
	fadescreenspeed FADE_FROM_WHITE, 8
	delay 30
	turnobject LOCALID_PLAYER, DIR_WEST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch7_Text_BlueP3, MSGBOX_DEFAULT
	msgbox Aria_Ch7_Text_BlueP4, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_POWER_PLANT_ARIA7_BLUE2
	fadescreen FADE_FROM_BLACK
	setvar VAR_ARIA_SUB1, 0
	setvar VAR_ARIA_SUB2, 0
	setvar VAR_ARIA_STORY, 32
	releaseall
	end
Aria_Ch7_Gen3NotYet::
	msgbox Aria_Ch7_Text_Gen3NotYet, MSGBOX_DEFAULT
	releaseall
	end
Aria_Ch7_Gen3After::
	goto_if_lt VAR_ARIA_STORY, 31, Aria_Ch7_Gen3NotYet
	msgbox Aria_Ch7_Text_PlantAfter, MSGBOX_DEFAULT
	releaseall
	end

Aria_Ch7_PlantTear::
	lockall
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch7_Text_TearHeld, MSGBOX_DEFAULT
	playse SE_SELECT
	msgbox Aria_Ch7_Text_PlantTear, MSGBOX_DEFAULT
	releaseall
	end

'''

def write_inc():
    out = [LOGIC]
    for k, boxes in T.items():
        out.append('Aria_Ch7_Text_%s::\n%s\n' % (k, strings(boxes)))
    out.append('Aria_Ch7_Text_Call::\n%s\n' % call_strings(None, CALL))
    open(os.path.join(ROOT, 'data/scripts/aria_ch7.inc'), 'w').write('\n'.join(out))

if __name__ == '__main__':
    maps(); write_inc()
    rep('data/event_scripts.s', '\t.include "data/scripts/aria_ch6_trainers.inc"\n',
        '\t.include "data/scripts/aria_ch6_trainers.inc"\n\t.include "data/scripts/aria_ch7.inc"\n')
    print('ok')
