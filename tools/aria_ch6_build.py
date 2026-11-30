#!/usr/bin/env python3
"""Project ARIA ch. 6 "Saffron: the quarantine" — puts the chapter into the game (idempotent; run from the repo root).

Source: docs/KANTO_CH6_DRAFT.md (owner answered its questions 2026-11-29: ends at Mimi's badge, sunrise clue cut,
Porygon2 instead of Lapras, Silph scientists + engineers). Lines are the draft's (DRAFT until the owner OKs them in
game). Generic people have no name box (FireRed style); Blue / Varnell use setspeaker.

  * edits map.json objects / bg events of: CeladonCity, Route7_EastEntrance, SaffronCity, SilphCo 1F/3F/5F/9F/11F
  * writes data/scripts/aria_ch6.inc (logic + text)
Story steps (VAR_ARIA_STORY): 22 bulletin heard -> 23 checkpoint -> 24 Silph lobby (Card Key) -> relays (3 flags)
-> 25 the array -> 26 the president (Master Ball) -> 27 quarantine lifted -> 28 Mimi's badge = ch. 6 complete.
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from aria_text import strings

def obj(lid, gfx, x, y, script, flag='0', move='MOVEMENT_TYPE_FACE_DOWN'):
    return {"type": "object", "graphics_id": gfx, "x": x, "y": y, "elevation": 3, "movement_type": move,
            "movement_range_x": 0, "movement_range_y": 0, "trainer_type": "TRAINER_TYPE_NONE",
            "trainer_sight_or_berry_tree_id": "0", "script": script, "flag": flag, "local_id": lid}

def bg(x, y, script, facing='BG_EVENT_PLAYER_FACING_NORTH'):
    return {"type": "sign", "x": x, "y": y, "elevation": 0, "player_facing_dir": facing, "script": script}

def edit_map(m, objs=(), bgs=(), setlid=None):
    p = os.path.join(ROOT, 'data/maps', m, 'map.json')
    d = json.load(open(p))
    d['object_events'] = [o for o in d['object_events'] if 'ARIA6' not in o.get('local_id', '')]
    d['bg_events'] = [b for b in d['bg_events'] if not b.get('script', '').startswith('Aria_Ch6_')]
    if setlid:
        for (x, y), lid in setlid.items():
            for o in d['object_events']:
                if (o['x'], o['y']) == (x, y): o['local_id'] = lid
    d['object_events'] += list(objs)
    d['bg_events'] += list(bgs)
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')

def maps():
    edit_map('CeladonCity_Frlg', [obj('LOCALID_CELADON_ARIA6_RADIO', 'OBJ_EVENT_GFX_WOMAN_2_FRLG', 13, 31,
             'Aria_Ch6_RadioWoman', 'FLAG_TEMP_15', 'MOVEMENT_TYPE_FACE_LEFT')])
    edit_map('Route7_EastEntrance_Frlg', [
        obj('LOCALID_ROUTE7_ARIA6_WORKER', 'OBJ_EVENT_GFX_WORKER_M', 8, 2, 'Aria_Ch6_GateWorker', 'FLAG_TEMP_11'),
        obj('LOCALID_ROUTE7_ARIA6_EVACUEE1', 'OBJ_EVENT_GFX_WOMAN_1_FRLG', 3, 8, 'Aria_Ch6_Evacuee1', 'FLAG_TEMP_12', 'MOVEMENT_TYPE_FACE_UP'),
        obj('LOCALID_ROUTE7_ARIA6_EVACUEE2', 'OBJ_EVENT_GFX_OLD_MAN_1', 9, 8, 'Aria_Ch6_Evacuee2', 'FLAG_TEMP_12', 'MOVEMENT_TYPE_FACE_UP')],
        setlid={(6, 2): 'LOCALID_ROUTE7_EAST_GUARD'})
    edit_map('SaffronCity_Frlg', [
        obj('LOCALID_SAFFRON_ARIA6_OFFICER', 'OBJ_EVENT_GFX_POLICEMAN', 32, 32, 'Aria_Ch6_SaffronOfficer', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_UP'),
        obj('LOCALID_SAFFRON_ARIA6_BLUE', 'OBJ_EVENT_GFX_BLUE', 34, 32, '0x0', 'FLAG_TEMP_12', 'MOVEMENT_TYPE_FACE_UP')])
    edit_map('SilphCo_1F_Frlg', [
        obj('LOCALID_SILPH1F_ARIA6_BLUE', 'OBJ_EVENT_GFX_BLUE', 5, 10, '0x0', 'FLAG_TEMP_11'),
        obj('LOCALID_SILPH1F_ARIA6_ENGINEER', 'OBJ_EVENT_GFX_WORKER_M', 4, 10, 'Aria_Ch6_LobbyEngineer', 'FLAG_TEMP_12'),
        obj('LOCALID_SILPH1F_ARIA6_ENGINEER2', 'OBJ_EVENT_GFX_WORKER_M', 20, 6, 'Aria_Ch6_LobbyEngineer2', 'FLAG_TEMP_12', 'MOVEMENT_TYPE_LOOK_AROUND')])
    edit_map('SilphCo_3F_Frlg', bgs=[bg(18, 9, 'Aria_Ch6_Relay3F'), bg(19, 9, 'Aria_Ch6_Relay3F')])
    edit_map('SilphCo_5F_Frlg', bgs=[bg(14, 10, 'Aria_Ch6_Relay5F'), bg(15, 10, 'Aria_Ch6_Relay5F'), bg(16, 10, 'Aria_Ch6_Relay5F')])
    edit_map('SilphCo_9F_Frlg', bgs=[bg(18, 13, 'Aria_Ch6_Relay9F'), bg(19, 13, 'Aria_Ch6_Relay9F')])
    edit_map('SilphCo_11F_Frlg', [
        obj('LOCALID_SILPH11F_ARIA6_BLUE', 'OBJ_EVENT_GFX_BLUE', 6, 8, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_LEFT'),
        obj('LOCALID_SILPH11F_ARIA6_VARNELL', 'OBJ_EVENT_GFX_VARNELL', 5, 9, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_UP'),
        obj('LOCALID_SILPH11F_ARIA6_STAFF1', 'OBJ_EVENT_GFX_SCIENTIST', 5, 10, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_UP'),
        obj('LOCALID_SILPH11F_ARIA6_STAFF2', 'OBJ_EVENT_GFX_SCIENTIST', 6, 10, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_UP'),
        obj('LOCALID_SILPH11F_ARIA6_ENGINEER', 'OBJ_EVENT_GFX_WORKER_M', 7, 9, '0x0', 'FLAG_TEMP_11', 'MOVEMENT_TYPE_FACE_LEFT')],
        bgs=[bg(5, 7, 'Aria_Ch6_Array')])
    # Saffron Gym: Mimi takes Sabrina's place (S-COPYCAT; the maze stays until S-SAFFRON-GYM)
    p = os.path.join(ROOT, 'data/maps/SaffronCity_Gym_Frlg/map.json'); d = json.load(open(p))
    for o in d['object_events']:
        if o.get('script') in ('SaffronCity_Gym_EventScript_Sabrina', 'Aria_Ch6_Mimi'):
            o['graphics_id'] = 'OBJ_EVENT_GFX_MIMI'; o['script'] = 'Aria_Ch6_Mimi'
        if o.get('script') in ('SaffronCity_Gym_EventScript_GymGuy', 'Aria_Ch6_SaffronGymGuy'):
            o['script'] = 'Aria_Ch6_SaffronGymGuy'
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    # Fuchsia Gym: Janine is away until ch. 6 is complete (S-FUCHSIA-EARLY)
    p = os.path.join(ROOT, 'data/maps/FuchsiaCity_Gym_Frlg/map.json'); d = json.load(open(p))
    for o in d['object_events']:
        if o.get('script') == 'FuchsiaCity_Gym_EventScript_Koga': o['flag'] = 'FLAG_TEMP_11'
        if o.get('script') in ('FuchsiaCity_Gym_EventScript_GymGuy', 'Aria_Ch6_FuchsiaGymGuy'):
            o['script'] = 'Aria_Ch6_FuchsiaGymGuy'
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    # Silph 7F: the grateful employee gives a Porygon2, not FireRed's Lapras (owner 2026-11-29)
    p = os.path.join(ROOT, 'data/maps/SilphCo_7F_Frlg/scripts.inc'); t = open(p).read()
    t = t.replace('SPECIES_LAPRAS', 'SPECIES_PORYGON2').replace('givemon SPECIES_PORYGON2, 25', 'givemon SPECIES_PORYGON2, 58')
    for lab, boxes in [('SilphCo_7F_Text_HaveMonForSavingUs', T['Pory1']), ('SilphCo_7F_Text_ObtainedLaprasFromEmployee', T['PoryGot']),
                       ('SilphCo_7F_Text_ExplainLapras', T['Pory2']), ('SilphCo_7F_Text_RocketBossWentToBoardroom', T['Pory3'])]:
        i = t.index(lab + '::\n'); j = i + len(lab) + 3; k = j
        while t[k:k+9] == '\t.string ': k = t.index('\n', k) + 1
        t = t[:j] + strings(boxes) + '\n' + t[k:]
    open(p, 'w').write(t)
    p = os.path.join(ROOT, 'data/maps/FuchsiaCity_Gym_Frlg/scripts.inc'); t = open(p).read()
    if 'Aria_Ch6_FuchsiaGymOnTransition' not in t:
        t = t.replace('FuchsiaCity_Gym_Frlg_MapScripts::\n\t.byte 0', 'FuchsiaCity_Gym_Frlg_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, Aria_Ch6_FuchsiaGymOnTransition\n\t.byte 0', 1)
    open(p, 'w').write(t)
    p = os.path.join(ROOT, 'data/maps/SaffronCity_Gym_Frlg/scripts.inc'); t = open(p).read()
    t = t.replace('\t.string "Leader: Sabrina\\p"', '\t.string "Leader: Mimi\\p"')
    open(p, 'w').write(t)

# ---------------------------------------------------------------- text (DRAFT lines from KANTO_CH6_DRAFT.md)
T = {
 'Radio': ["(The woman's portable radio crackles.)",
           "...We interrupt this program with a bulletin from Saffron City.",
           "Silph Co. has confirmed an equipment failure at its headquarters. Its teleport system is not responding normally.",
           "As a precaution, the League has closed all four gates into Saffron. Residents near the Silph building are being moved to Celadon and Vermilion.",
           "League officers are asking registered trainers with anomaly field experience to report to the Route 7 checkpoint."],
 'RadioWoman': ["Silph again... After the Rocket years, I hoped that building was done making the news."],
 'Evacuee1': ["They told us to leave everything. Something about the pads sending people to the wrong floors..."],
 'Evacuee2': ["First the Rockets locked this city in. Now it's a machine. At least the machine doesn't shout."],
 'Officer1': ["Hold it. Saffron's closed. ...You're a registered challenger? Let me see your pass.",
              "Kanto badges... anomaly team... Huh.",
              "You're already on the access list. Filed this morning.",
              "...Before the first alarm went off."],
 'Worker1': ["That'll be Dr. Varnell's office. They register their field people ahead of time for anything near the Silph arrays."],
 'Officer2': ["...Fine. You're cleared."],
 'Worker2': ["Two of our engineers stepped on the same pad on 3F this morning. One came out on 5F.",
             "The other came out on the roof. Ten minutes later."],
 'Officer3': ["That's why nobody without clearance goes in. The pads are reading like those tears, and you've closed tears before. Most people haven't.",
              "Stay with the Silph engineers. If a pad sends you somewhere strange, don't step on it again."],
 'GateWorker': ["Stay with the Silph engineers. If a pad sends you somewhere strange, don't step on it again."],
 'GateOpen': ["Go on through. Saffron's counting on you."],
 'Blue1': ["...You heard the bulletin too.",
           "The readings on Route 16 jumped this morning. I followed them here.",
           "Good. You've got the scanner. Varnell only ever gave out one of those."],
 'Eng1': ["The doors still work. The problem is where they send you.",
          "We can send an object across this building a hundred times and have it arrive a fraction off every time. That's never happened before."],
 'Blue2': ["Can you isolate the machines on this floor?"],
 'Eng2': ["We did. Whatever's shifting the destinations isn't coming from inside the building."],
 'Blue3': ["Then where's it coming from?"],
 'Eng3': ["...If I knew that, I wouldn't need you two.",
          "There are three relays between here and the top floor. If that scanner can lock them like it locks a tear, the pads should settle.",
          "Here. A Card Key. The emergency doors are sealed shut until the system's stable."],
 'Blue4': ["Then we split it. {PLAYER}, you take the relays. I'll work the control room and keep the pads talking to you.",
           "...Don't get yourself sent to the roof."],
 'LobbyEng': ["Three relays: 3F, 5F and 9F. If that scanner can lock them like it locks a tear, the pads should settle."],
 'LobbyEngDone': ["The pads are behaving again. I never thought I'd be glad to see a door go where it's supposed to."],
 'LobbyEng2': ["Dr. Varnell's team put a new receiving array up on 11F last month, for the anomaly study.",
               "It's been humming ever since. Nobody here's allowed to touch it."],
 'RelayLock': ["{PLAYER} held up the Rift Scanner.", "The Rift Scanner locks onto the relay... The pads on this floor stop humming."],
 'RelayDone': ["The relay is quiet. The Rift Scanner holds it steady."],
 'RelayIdle': ["A Silph relay. It hums quietly."],
 'Intercom1': ["(Blue, over the building's intercom:)", "That's one. The pads on 3F just came back. Keep going."],
 'Intercom2': ["(Blue, over the building's intercom:)", "Two. Whatever you're doing, it's working."],
 'Intercom3': ["(Blue, over the building's intercom:)", "That's all three... but 11F is still pulling. Get up there."],
 'ArrayNotYet': ["A big machine fills the corner. It hums so loudly the floor shakes.", "The relays below still aren't locked."],
 'ArrayIdle': ["Dr. Varnell's receiving array. It's silent now."],
 'ArrayBeep': ["{PLAYER} held up the Rift Scanner.", "The Rift Scanner beeps faster and faster..."],
 'Terminal': ["RECEIVER DRIFT: ELIMINATED.", "SECONDARY LOAD: ROUTED OFF-SITE."],
 'Var1': ["{PLAYER}! Blue! You're both all right."],
 'Blue5': ["You got here fast."],
 'Var2': ["I was on my way the moment I heard."],
 'Eng4': ["Doctor, how did you know to come to eleven? We hadn't put out a floor yet."],
 'Var3': ["......"],
 'Var4': ["It's my array. Where else would it be?"],
 'Eng5': ["...Fair enough."],
 'Var5': ["(quietly, to the array) ...It held. It all held."],
 'Eng6': ["We'll need the array's logs for the incident report."],
 'Var6': ["Of course. I'll take the drives back to the lab and send you a copy tonight.",
          "{PLAYER}. You kept a great many people safe today. Thank you.",
          "The president will want to see you. I have to get these readings home."],
 'Blue6': ["He's been like that all week. Barely sleeps.", "......",
           "They made it sound like the whole building was going to fold in on itself.",
           "...You handled your side well."],
 'Pres0': ["The whole building has been shaking since this morning... If the League sent you, please, do what you can."],
 'Pres1': ["So you're the trainer the League sent in. I don't know how to thank you.",
           "The last time this building was sealed, a trainer about your age walked in and set it right too. Silph seems to need saving every few years.",
           "Please, take this. A Master Ball, the finest ball we've ever made. It will catch any Pokémon without fail."],
 'PresBall': ["{PLAYER} received a Master Ball!"],
 'Pres2': ["We stopped making them after the Rocket years. A ball that can't fail is a dangerous thing in the wrong hands.",
           "Funny... your Dr. Varnell asked us for the Master Ball plans last spring. For containment research, he said.",
           "We said no, of course. I hope he understood."],
 'PresAfter': ["A ball that can't fail is a dangerous thing in the wrong hands. Use it well."],
 'PresNoRoom': ["Oh... your Bag is full. Come back when you have room."],
 'Off4': ["The pads are stable and the readings are flat. We're lifting the quarantine.",
          "Saffron's open again. That's on you two."],
 'Blue7': ["I'm heading to Fuchsia. The Safari Zone's been giving off strange readings for a week.",
           "...I'll let you know if it turns into anything."],
 'OfficerAfter': ["Saffron's open again. That's on you two."],
 'Pory1': ["You came up through all those pads? For us? Thank you.", "Please, take this Pokémon. Silph made the first ones, and we've upgraded it since."],
 'PoryGot': ["{PLAYER} obtained a Porygon2 from the Silph employee!"],
 'Pory2': ["It's a Porygon2. It learns from everything it sees. Take good care of it."],
 'Pory3': ["Porygon2 was built right here. It's nice to know it's in good hands."],
 'MimiClosed': ["Hi! No battles while the city's sealed, sorry. Come back when the quarantine's lifted!"],
 'MimiIntro': ["Hi! I'm Mimi! I copy people. Voices, walks, faces... sometimes Pokémon too.",
               "I used to copy trainers for fun. Then I started copying how they win.",
               "Sabrina left me this Gym when the League called her up. Let's see if you can tell which parts of me are really me!"],
 'MimiDefeat': ["Wow... I couldn't copy that. Not even a little."],
 'MimiBadge': ["Your victory has earned you the Mirrorbadge!"],
 'MimiTM': ["And take this TM too!"],
 'MimiGotTM': ["{PLAYER} received TM56 from Mimi."],
 'MimiPost': ["Come battle me again sometime. I still want to copy how you did that."],
 'MimiNoRoom': ["Your Bag is full of other items."],
 'SaffronGymGuy': ["Yo! Champ in the making!", "Mimi copies whatever she sees. Her Pokémon are Normal types, but don't count on that from every one of them.", "Fighting moves hit Normal types hard!"],
 'SaffronGymGuyAfter': ["You out-copied the Copycat! Nice!"],
 'FuchsiaAway': ["Lady Janine's away on League business. She'll be back once things in Saffron settle down."],
}

LOGIC = r'''@ Project ARIA — chapter 6 "Saffron: the quarantine". GENERATED by tools/aria_ch6_build.py — edit there, not here.
@ Story: docs/KANTO_CH6_DRAFT.md (owner answers 2026-11-29). All lines DRAFT until the owner OKs them in game.
@ VAR_ARIA_STORY: 22 bulletin, 23 checkpoint, 24 lobby, 25 array, 26 president, 27 quarantine lifted, 28 Mimi's badge.

@ ---- 6.1 Celadon: the radio bulletin (after Erika's badge and the office visit)
Aria_Ch6_CeladonOnTransition::
	setflag FLAG_TEMP_15
	goto_if_lt VAR_ARIA_STORY, 20, Aria_Ch6_Return
	goto_if_gt VAR_ARIA_STORY, 26, Aria_Ch6_Return
	clearflag FLAG_TEMP_15
	goto_if_gt VAR_ARIA_STORY, 21, Aria_Ch6_Return
	goto_if_unset FLAG_KANTO_BADGE04_GET, Aria_Ch6_Return
	setvar VAR_TEMP_9, 1
Aria_Ch6_Return::
	return

Aria_Ch6_CeladonOnFrame::
	map_script_2 VAR_TEMP_9, 1, Aria_Ch6_Bulletin
	.2byte 0

Aria_Ch6_Bulletin::
	lockall
	setvar VAR_TEMP_9, 0
	delay 20
	playse SE_PC_ON
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Radio, MSGBOX_DEFAULT
	msgbox Aria_Ch6_Text_RadioWoman, MSGBOX_DEFAULT
	closemessage
	setvar VAR_ARIA_STORY, 22
	releaseall
	end

Aria_Ch6_RadioWoman::
	msgbox Aria_Ch6_Text_RadioWoman, MSGBOX_NPC
	end

@ ---- 6.2 Route 7 checkpoint (Route7_EastEntrance; its guard trigger comes here)
Aria_Ch6_GateOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	goto_if_lt VAR_ARIA_STORY, 22, Aria_Ch6_Return
	goto_if_gt VAR_ARIA_STORY, 26, Aria_Ch6_Return
	clearflag FLAG_TEMP_11
	clearflag FLAG_TEMP_12
	return

@ called by Route7_EastEntrance_EventScript_GuardTrigger: VAR 22 -> the checkpoint scene; 23-26 -> walk on
Aria_Ch6_GateTrigger::
	goto_if_eq VAR_ARIA_STORY, 22, Aria_Ch6_Checkpoint
	goto_if_ge VAR_ARIA_STORY, 23, Aria_Ch6_GatePass
	return
Aria_Ch6_GatePass::
	releaseall
	end

Aria_Ch6_Checkpoint::
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterUp
	waitmovement 0
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Officer1, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_ROUTE7_ARIA6_WORKER, DIR_SOUTH
	msgbox Aria_Ch6_Text_Worker1, MSGBOX_DEFAULT
	closemessage
	msgbox Aria_Ch6_Text_Officer2, MSGBOX_DEFAULT
	closemessage
	msgbox Aria_Ch6_Text_Worker2, MSGBOX_DEFAULT
	closemessage
	msgbox Aria_Ch6_Text_Officer3, MSGBOX_DEFAULT
	closemessage
	setvar VAR_ARIA_STORY, 23
	releaseall
	end

Aria_Ch6_GateWorker::
	goto_if_ge VAR_ARIA_STORY, 23, Aria_Ch6_GateWorker2
	msgbox Aria_Ch6_Text_Worker1, MSGBOX_NPC
	end
Aria_Ch6_GateWorker2::
	msgbox Aria_Ch6_Text_GateWorker, MSGBOX_NPC
	end

Aria_Ch6_Evacuee1::
	msgbox Aria_Ch6_Text_Evacuee1, MSGBOX_NPC
	end

Aria_Ch6_Evacuee2::
	msgbox Aria_Ch6_Text_Evacuee2, MSGBOX_NPC
	end

@ the gate guard, talked to during the quarantine
Aria_Ch6_GateGuardTalk::
	goto_if_lt VAR_ARIA_STORY, 23, Aria_Ch6_Return
	msgbox Aria_Ch6_Text_GateOpen, MSGBOX_NPC
	end

@ ---- 6.3 Silph 1F: Blue and the engineer
Aria_Ch6_Silph1FOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	goto_if_lt VAR_ARIA_STORY, 23, Aria_Ch6_Return
	clearflag FLAG_TEMP_12
	goto_if_ne VAR_ARIA_STORY, 23, Aria_Ch6_Return
	clearflag FLAG_TEMP_11
	setvar VAR_TEMP_9, 1
	return

Aria_Ch6_Silph1FOnFrame::
	map_script_2 VAR_TEMP_9, 1, Aria_Ch6_Lobby
	.2byte 0

Aria_Ch6_Lobby::
	lockall
	setvar VAR_TEMP_9, 0
	applymovement LOCALID_PLAYER, Aria_Ch6_Movement_PlayerToBlue
	waitmovement 0
	turnobject LOCALID_SILPH1F_ARIA6_BLUE, DIR_SOUTH
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch6_Text_Blue1, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_SILPH1F_ARIA6_ENGINEER, DIR_SOUTH
	turnobject LOCALID_PLAYER, DIR_WEST
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Eng1, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_SILPH1F_ARIA6_BLUE, DIR_WEST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch6_Text_Blue2, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_SILPH1F_ARIA6_ENGINEER, DIR_EAST
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Eng2, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch6_Text_Blue3, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_SILPH1F_ARIA6_ENGINEER, DIR_SOUTH
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Eng3, MSGBOX_DEFAULT
	giveitem ITEM_CARD_KEY
	setflag FLAG_HIDE_SILPH_CO_5F_CARD_KEY
	closemessage
	turnobject LOCALID_PLAYER, DIR_NORTH
	turnobject LOCALID_SILPH1F_ARIA6_BLUE, DIR_SOUTH
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch6_Text_Blue4, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_SILPH1F_ARIA6_BLUE, Aria_Ch6_Movement_BlueToElevator
	waitmovement 0
	playse SE_EXIT
	removeobject LOCALID_SILPH1F_ARIA6_BLUE
	setvar VAR_ARIA_STORY, 24
	releaseall
	end

@ player comes in at (8,20) facing up; up 9 to row 11, then left to (5,11) under Blue (5,10)
Aria_Ch6_Movement_PlayerToBlue:
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_left
	walk_left
	walk_left
	walk_in_place_faster_up
	step_end

Aria_Ch6_Movement_BlueToElevator:
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_up
	walk_up
	walk_up
	walk_up
	walk_up
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_up
	step_end

Aria_Ch6_LobbyEngineer::
	goto_if_ge VAR_ARIA_STORY, 25, Aria_Ch6_LobbyEngineerDone
	msgbox Aria_Ch6_Text_LobbyEng, MSGBOX_NPC
	end
Aria_Ch6_LobbyEngineerDone::
	msgbox Aria_Ch6_Text_LobbyEngDone, MSGBOX_NPC
	end

Aria_Ch6_LobbyEngineer2::
	msgbox Aria_Ch6_Text_LobbyEng2, MSGBOX_NPC
	end

@ ---- 6.4 the three relays (3F, 5F, 9F): the Rift Scanner on each; Blue on the intercom after each
Aria_Ch6_Relay3F::
	lockall
	goto_if_set FLAG_ARIA_CH6_RELAY_3F, Aria_Ch6_RelayAlreadyDone
	goto_if_ne VAR_ARIA_STORY, 24, Aria_Ch6_RelayIdle
	call Aria_Ch6_RelayLock
	setflag FLAG_ARIA_CH6_RELAY_3F
	goto Aria_Ch6_Intercom
Aria_Ch6_Relay5F::
	lockall
	goto_if_set FLAG_ARIA_CH6_RELAY_5F, Aria_Ch6_RelayAlreadyDone
	goto_if_ne VAR_ARIA_STORY, 24, Aria_Ch6_RelayIdle
	call Aria_Ch6_RelayLock
	setflag FLAG_ARIA_CH6_RELAY_5F
	goto Aria_Ch6_Intercom
Aria_Ch6_Relay9F::
	lockall
	goto_if_set FLAG_ARIA_CH6_RELAY_9F, Aria_Ch6_RelayAlreadyDone
	goto_if_ne VAR_ARIA_STORY, 24, Aria_Ch6_RelayIdle
	call Aria_Ch6_RelayLock
	setflag FLAG_ARIA_CH6_RELAY_9F
	goto Aria_Ch6_Intercom

Aria_Ch6_RelayLock::
	setspeaker SP_NAME_NONE
	playse SE_SELECT
	delay 30
	playse SE_SELECT
	delay 16
	playse SE_SELECT
	delay 8
	msgbox Aria_Ch6_Text_RelayLock, MSGBOX_DEFAULT
	closemessage
	playse SE_M_REFLECT
	fadescreenspeed FADE_TO_WHITE, 4
	fadescreenspeed FADE_FROM_WHITE, 6
	delay 20
	return

@ how many relays are locked now -> Blue's intercom line
Aria_Ch6_Intercom::
	setvar VAR_0x8004, 0
	call_if_set FLAG_ARIA_CH6_RELAY_3F, Aria_Ch6_Count
	call_if_set FLAG_ARIA_CH6_RELAY_5F, Aria_Ch6_Count
	call_if_set FLAG_ARIA_CH6_RELAY_9F, Aria_Ch6_Count
	playse SE_PC_ON
	setspeaker SP_NAME_BLUE
	call_if_eq VAR_0x8004, 1, Aria_Ch6_Intercom1
	call_if_eq VAR_0x8004, 2, Aria_Ch6_Intercom2
	call_if_eq VAR_0x8004, 3, Aria_Ch6_Intercom3
	closemessage
	setspeaker SP_NAME_NONE
	releaseall
	end
Aria_Ch6_Count::
	addvar VAR_0x8004, 1
	return
Aria_Ch6_Intercom1::
	msgbox Aria_Ch6_Text_Intercom1, MSGBOX_DEFAULT
	return
Aria_Ch6_Intercom2::
	msgbox Aria_Ch6_Text_Intercom2, MSGBOX_DEFAULT
	return
Aria_Ch6_Intercom3::
	msgbox Aria_Ch6_Text_Intercom3, MSGBOX_DEFAULT
	return

Aria_Ch6_RelayAlreadyDone::
	msgbox Aria_Ch6_Text_RelayDone, MSGBOX_DEFAULT
	releaseall
	end
Aria_Ch6_RelayIdle::
	msgbox Aria_Ch6_Text_RelayIdle, MSGBOX_DEFAULT
	releaseall
	end

@ ---- 6.5 11F: the array (the tall machine in the president's office, bg event (5,7) read from (5,8))
Aria_Ch6_Silph11FOnTransition::
	setflag FLAG_TEMP_11
	return

Aria_Ch6_Array::
	lockall
	goto_if_ge VAR_ARIA_STORY, 25, Aria_Ch6_ArrayIdle
	goto_if_ne VAR_ARIA_STORY, 24, Aria_Ch6_ArrayIdle
	goto_if_unset FLAG_ARIA_CH6_RELAY_3F, Aria_Ch6_ArrayNotYet
	goto_if_unset FLAG_ARIA_CH6_RELAY_5F, Aria_Ch6_ArrayNotYet
	goto_if_unset FLAG_ARIA_CH6_RELAY_9F, Aria_Ch6_ArrayNotYet
	setspeaker SP_NAME_NONE
	setvar VAR_0x8004, 1
	setvar VAR_0x8005, 1
	setvar VAR_0x8006, 16
	setvar VAR_0x8007, 3
	special ShakeCamera
	waitstate
	msgbox Aria_Ch6_Text_ArrayBeep, MSGBOX_DEFAULT
	closemessage
	playse SE_SELECT
	delay 24
	playse SE_SELECT
	delay 12
	playse SE_SELECT
	delay 6
	playse SE_SELECT
	delay 6
	playse SE_M_REFLECT
	fadescreenspeed FADE_TO_WHITE, 4
	delay 40
	@ while white: Blue, Varnell, his two staff and the lobby engineer come up (placed, not walked)
	clearflag FLAG_TEMP_11
	addobject LOCALID_SILPH11F_ARIA6_BLUE
	addobject LOCALID_SILPH11F_ARIA6_VARNELL
	addobject LOCALID_SILPH11F_ARIA6_STAFF1
	addobject LOCALID_SILPH11F_ARIA6_STAFF2
	addobject LOCALID_SILPH11F_ARIA6_ENGINEER
	fadescreenspeed FADE_FROM_WHITE, 6
	delay 30
	msgbox Aria_Ch6_Text_Terminal, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_PLAYER, DIR_SOUTH
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch6_Text_Var1, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_PLAYER, DIR_EAST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch6_Text_Blue5, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_PLAYER, DIR_SOUTH
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch6_Text_Var2, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Eng4, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch6_Text_Var3, MSGBOX_DEFAULT
	msgbox Aria_Ch6_Text_Var4, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Eng5, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_SILPH11F_ARIA6_VARNELL, DIR_NORTH
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch6_Text_Var5, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Eng6, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_SILPH11F_ARIA6_VARNELL, DIR_NORTH
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch6_Text_Var6, MSGBOX_DEFAULT
	closemessage
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_SILPH11F_ARIA6_VARNELL
	removeobject LOCALID_SILPH11F_ARIA6_STAFF1
	removeobject LOCALID_SILPH11F_ARIA6_STAFF2
	removeobject LOCALID_SILPH11F_ARIA6_ENGINEER
	fadescreen FADE_FROM_BLACK
	turnobject LOCALID_PLAYER, DIR_EAST
	turnobject LOCALID_SILPH11F_ARIA6_BLUE, DIR_WEST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch6_Text_Blue6, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	fadescreen FADE_TO_BLACK
	removeobject LOCALID_SILPH11F_ARIA6_BLUE
	fadescreen FADE_FROM_BLACK
	setvar VAR_ARIA_STORY, 25
	releaseall
	end

Aria_Ch6_ArrayNotYet::
	msgbox Aria_Ch6_Text_ArrayNotYet, MSGBOX_DEFAULT
	releaseall
	end
Aria_Ch6_ArrayIdle::
	msgbox Aria_Ch6_Text_ArrayIdle, MSGBOX_DEFAULT
	releaseall
	end

@ ---- 6.6 the president (SilphCo_11F_EventScript_President comes here)
Aria_Ch6_President::
	lock
	faceplayer
	setspeaker SP_NAME_NONE
	goto_if_set FLAG_GOT_MASTER_BALL_FROM_SILPH, Aria_Ch6_PresidentAfter
	goto_if_lt VAR_ARIA_STORY, 25, Aria_Ch6_PresidentBefore
	msgbox Aria_Ch6_Text_Pres1, MSGBOX_DEFAULT
	checkitemspace ITEM_MASTER_BALL
	goto_if_eq VAR_RESULT, FALSE, Aria_Ch6_PresidentNoRoom
	giveitem ITEM_MASTER_BALL
	setflag FLAG_GOT_MASTER_BALL_FROM_SILPH
	msgbox Aria_Ch6_Text_Pres2, MSGBOX_DEFAULT
	call_if_eq VAR_ARIA_STORY, 25, Aria_Ch6_SetPresidentDone
	release
	end
Aria_Ch6_SetPresidentDone::
	setvar VAR_ARIA_STORY, 26
	return
Aria_Ch6_PresidentBefore::
	msgbox Aria_Ch6_Text_Pres0, MSGBOX_DEFAULT
	release
	end
Aria_Ch6_PresidentAfter::
	msgbox Aria_Ch6_Text_PresAfter, MSGBOX_DEFAULT
	release
	end
Aria_Ch6_PresidentNoRoom::
	msgbox Aria_Ch6_Text_PresNoRoom, MSGBOX_DEFAULT
	release
	end

@ ---- 6.7 the quarantine lifts (outside Silph, leaving the building at 26)
Aria_Ch6_SaffronOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	goto_if_ne VAR_ARIA_STORY, 26, Aria_Ch6_Return
	clearflag FLAG_TEMP_11
	clearflag FLAG_TEMP_12
	setvar VAR_TEMP_9, 1
	return

Aria_Ch6_SaffronOnFrame::
	map_script_2 VAR_TEMP_9, 1, Aria_Ch6_Quarantine
	.2byte 0

Aria_Ch6_Quarantine::
	lockall
	setvar VAR_TEMP_9, 0
	turnobject LOCALID_PLAYER, DIR_SOUTH
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch6_Text_Off4, MSGBOX_DEFAULT
	closemessage
	turnobject LOCALID_SAFFRON_ARIA6_BLUE, DIR_WEST
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch6_Text_Blue7, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	applymovement LOCALID_SAFFRON_ARIA6_BLUE, Aria_Ch6_Movement_BlueLeavesSaffron
	waitmovement 0
	removeobject LOCALID_SAFFRON_ARIA6_BLUE
	@ the quarantine is over: all four gates open, the city's people come back
	setvar VAR_MAP_SCENE_ROUTE5_ROUTE6_ROUTE7_ROUTE8_GATES, 1
	clearflag FLAG_HIDE_SAFFRON_CIVILIANS
	setvar VAR_ARIA_STORY, 27
	releaseall
	end

Aria_Ch6_Movement_BlueLeavesSaffron:
	walk_down
	walk_down
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	walk_right
	step_end

@ ---- 6.8 Mimi's Gym (badge = ch. 6 complete, VAR 28); Cycling Road opens for ch. 7
Aria_Ch6_Mimi::
	goto_if_lt VAR_ARIA_STORY, 27, Aria_Ch6_MimiClosed
	trainerbattle_single TRAINER_LEADER_MIMI, Aria_Ch6_Text_MimiIntro, Aria_Ch6_Text_MimiDefeat, Aria_Ch6_MimiDefeated, NO_MUSIC
	goto_if_unset FLAG_GOT_TM04_FROM_SABRINA, Aria_Ch6_MimiGiveTM
	msgbox Aria_Ch6_Text_MimiPost, MSGBOX_DEFAULT
	release
	end
Aria_Ch6_MimiClosed::
	msgbox Aria_Ch6_Text_MimiClosed, MSGBOX_NPC
	end
Aria_Ch6_MimiDefeated::
	setflag FLAG_DEFEATED_SABRINA
	setflag FLAG_KANTO_BADGE06_GET
	set_gym_trainers_frlg 6
	call_if_lt VAR_ARIA_STORY, 28, Aria_Ch6_Complete
	msgbox Aria_Ch6_Text_MimiBadge, MSGBOX_DEFAULT
	goto Aria_Ch6_MimiGiveTM
Aria_Ch6_Complete::
	setvar VAR_ARIA_STORY, 28
	setflag FLAG_ARIA_CYCLING_ROAD_OPEN
	return
Aria_Ch6_MimiGiveTM::
	msgbox Aria_Ch6_Text_MimiTM, MSGBOX_DEFAULT
	checkitemspace ITEM_TM56
	goto_if_eq VAR_RESULT, FALSE, Aria_Ch6_MimiNoRoom
	giveitem_msg Aria_Ch6_Text_MimiGotTM, ITEM_TM56
	setflag FLAG_GOT_TM04_FROM_SABRINA
	msgbox Aria_Ch6_Text_MimiPost, MSGBOX_DEFAULT
	release
	end
Aria_Ch6_MimiNoRoom::
	msgbox Aria_Ch6_Text_MimiNoRoom, MSGBOX_DEFAULT
	release
	end

Aria_Ch6_SaffronGymGuy::
	lock
	faceplayer
	goto_if_set FLAG_KANTO_BADGE06_GET, Aria_Ch6_SaffronGymGuyAfter
	msgbox Aria_Ch6_Text_SaffronGymGuy, MSGBOX_DEFAULT
	release
	end
Aria_Ch6_SaffronGymGuyAfter::
	msgbox Aria_Ch6_Text_SaffronGymGuyAfter, MSGBOX_DEFAULT
	release
	end

@ ---- S-FUCHSIA-EARLY: Fuchsia is open early, but Janine and her Gym wait for the end of ch. 6
Aria_Ch6_FuchsiaGymOnTransition::
	setflag FLAG_TEMP_11
	goto_if_lt VAR_ARIA_STORY, 28, Aria_Ch6_Return
	clearflag FLAG_TEMP_11
	return

Aria_Ch6_FuchsiaGymGuy::
	goto_if_ge VAR_ARIA_STORY, 28, FuchsiaCity_Gym_EventScript_GymGuy
	msgbox Aria_Ch6_Text_FuchsiaAway, MSGBOX_NPC
	end

Aria_Ch6_SaffronOfficer::
	msgbox Aria_Ch6_Text_OfficerAfter, MSGBOX_NPC
	end

'''

def write_inc():
    out = [LOGIC]
    for k, boxes in T.items():
        out.append('Aria_Ch6_Text_%s::\n%s\n' % (k, strings(boxes)))
    open(os.path.join(ROOT, 'data/scripts/aria_ch6.inc'), 'w').write('\n'.join(out))

if __name__ == '__main__':
    maps(); write_inc(); print('ok')
