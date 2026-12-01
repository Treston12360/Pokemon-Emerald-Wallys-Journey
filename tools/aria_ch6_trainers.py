#!/usr/bin/env python3
"""Project ARIA ch. 6 trainers (idempotent; run from the repo root).

Owner 2026-11-29: Silph trainers are Silph scientists + engineers (no guard art exists), with evolved, level-fitting
teams (the FireRed teams are far too weak at this point); Mimi (TRAINER_LEADER_MIMI) leads the Saffron Gym with her
draft team (KANTO_TASKS S-COPYCAT). Levels: route trainers ~5 below the simulated player (ch. 6 ~ 66-70), Mimi's ace
72 (KANTO_PROJECT_ARIA §5 "Gyms 5-6"). Moves left to the game (level-up moves) for the scientists/engineers; Mimi's set
is a first pass for L4 (leaders' full builds), not final.
Lines are DRAFT (owner to approve).
  * src/data/trainers_frlg.party: replaces the 10 Silph scientists' parties; adds Mimi + 3 engineers at the end
  * include/constants/opponents_frlg.h: TRAINER_LEADER_MIMI 627, TRAINER_ENGINEER_HOLT/GREER/MASON 628-630
  * Silph maps: scientists always shown (were hidden with the Rockets); their lines; three Rocket spots -> engineers
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from aria_text import strings

SCI = {  # trainer: (map, floor tag, [(species, level)], intro, defeat, post)
 'CONNOR': ('SilphCo_2F_Frlg', [('Weezing', 61), ('Muk', 61), ('Magnezone', 62)],
   "Nobody goes up until I see your team. Something came through a pad on 4F this morning and bit a hole in a wall.",
   "All right, all right!",
   "Silph runs containment drills twice a year. This is the first time it wasn't a drill."),
 'JERRY': ('SilphCo_2F_Frlg', [('Magnezone', 62), ('Electrode', 62)],
   "Card Key or not, you battle me first. Drill rules: anyone going up proves they can handle what's loose up there.",
   "That'll do.",
   "We keep the old drill manual by the stairs. Page one: stay calm. Page two... we never wrote page two."),
 'JOSE': ('SilphCo_3F_Frlg', [('Porygon2', 62), ('Electrode', 62)],
   "Wait! Are you real? The pads have been spitting out the strangest things all morning. ...Prove it.",
   "Very real. Ow.",
   "If a pad sends you somewhere strange, step off and wait. Don't take it twice."),
 'RODNEY': ('SilphCo_4F_Frlg', [('Muk', 63), ('Weezing', 63)],
   "I measure teleport error for a living. Usually it's a hair's width. Today it's a whole floor. Let's see if your Pokémon hold steady.",
   "Steadier than my numbers.",
   "Whatever's pulling the pads off target, it isn't anything we built."),
 'BEAU': ('SilphCo_5F_Frlg', [('Magnezone', 63), ('Porygon2', 63), ('Electrode', 63)],
   "This floor's labs are sealed. If you're after the relay, you get past me first. Drill rules.",
   "Fine, fine.",
   "The relay's in the sealed lab in the middle of this floor. Your Card Key will open it."),
 'TAYLOR': ('SilphCo_6F_Frlg', [('Electrode', 63), ('Weezing', 63), ('Muk', 63)],
   "Everyone on this floor is hiding in the break room. I'm the one who drew the short straw.",
   "Short straw indeed.",
   "Tell them downstairs we're fine. Hungry, but fine."),
 'JOSHUA': ('SilphCo_7F_Frlg', [('Porygon2', 64), ('Magnezone', 64)],
   "Something with far too many eyes came off a pad up here an hour ago. I'd like to know you can handle that.",
   "You can. Good.",
   "It went back the way it came. I hope."),
 'PARKER': ('SilphCo_8F_Frlg', [('Electrode', 64), ('Magnezone', 64), ('Weezing', 64)],
   "The president's orders: nobody reaches the top floors without a battle check. Ready?",
   "Check passed.",
   "None of us have ever been allowed near the new array on 11F. We just keep the lights on."),
 'ED': ('SilphCo_9F_Frlg', [('Porygon2', 64), ('Muk', 64)],
   "My Pokémon haven't been out of their Balls all day. They're as restless as I am.",
   "That helped, honestly.",
   "Nine floors of pads, and every one of them a coin toss."),
 'TRAVIS': ('SilphCo_10F_Frlg', [('Magnezone', 65), ('Porygon2', 65), ('Electrode', 65)],
   "Last floor before the top. If anything's waiting up there, I'd rather it met a strong team.",
   "Strong enough.",
   "The president's on 11F. He won't leave until everyone else is out."),
}

ENG = {  # new engineers on three of FireRed's Rocket spots: id, map, grunt script to replace, party, lines
 'HOLT': (628, 'SilphCo_4F_Frlg', 'SilphCo_4F_EventScript_Grunt1', [('Machamp', 63), ('Golem', 63)],
   "I fix the pads. Today they fixed me: sent me to the roof in my slippers. Let's see what you've got.",
   "Ha! Right.",
   "Three relays tie the pads together between floors. Lock those and the pads should calm down."),
 'GREER': (629, 'SilphCo_6F_Frlg', 'SilphCo_6F_EventScript_Grunt1', [('Golem', 63), ('Electivire', 63), ('Machamp', 63)],
   "Hard hats on, everyone. ...You too. Battle first, then you can go.",
   "Keep the hat.",
   "This building's been through worse. Mostly."),
 'MASON': (630, 'SilphCo_8F_Frlg', 'SilphCo_8F_EventScript_Grunt1', [('Rhyperior', 64), ('Electivire', 64)],
   "I ran the cable for that array up top. Big machine, nobody told us what it was for. Let's see your team.",
   "All right, all right.",
   "It isn't Silph's machine, so we don't touch it. Those were the rules."),
}

MIMI = """=== TRAINER_LEADER_MIMI ===
Name: MIMI
Class: Leader Frlg
Pic: Copycat
Gender: Female
Music: Female
Items: Full Restore / Full Restore / Full Restore
Double Battle: No
AI: Check Bad Move / Try To Faint / Check Viability
Mugshot: Pink

Ditto @ Choice Scarf
Ability: Imposter
Level: 68
IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe
- Transform

Tauros @ Life Orb
Ability: Intimidate
Level: 69
IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe
- Double-Edge
- Earthquake
- Close Combat
- Zen Headbutt

Blissey @ Leftovers
Ability: Natural Cure
Level: 69
IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe
- Soft-Boiled
- Seismic Toss
- Toxic
- Thunder Wave

Porygon-Z @ Choice Specs
Ability: Adaptability
Level: 70
IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe
- Tri Attack
- Thunderbolt
- Ice Beam
- Shadow Ball

Snorlax @ Leftovers
Ability: Thick Fat
Level: 70
IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe
- Curse
- Body Slam
- Rest
- Earthquake

Kangaskhan @ Kangaskhanite
Ability: Scrappy
Level: 72
IVs: 31 HP / 31 Atk / 31 Def / 31 SpA / 31 SpD / 31 Spe
- Fake Out
- Double-Edge
- Sucker Punch
- Earthquake
"""

def party_block(tid, name, cls, pic, gender, mons, music='Dangerous'):
    s = '=== %s ===\nName: %s\nClass: %s\nPic: %s\nGender: %s\nMusic: %s\nDouble Battle: No\nAI: Check Bad Move / Try To Faint\n' % (tid, name, cls, pic, gender, music)
    for sp, lv in mons:
        s += '\n%s\nLevel: %d\nIVs: 20 HP / 20 Atk / 20 Def / 20 SpA / 20 SpD / 20 Spe\n' % (sp, lv)
    return s

def party():
    p = os.path.join(ROOT, 'src/data/trainers_frlg.party'); s = open(p).read()
    for n, (m, mons, *_x) in SCI.items():
        tid = 'TRAINER_SCIENTIST_' + n
        i = s.index('=== %s ===' % tid); j = s.find('\n=== ', i + 5)
        blk = party_block(tid, n, 'Scientist Frlg', 'Scientist Frlg', 'Male', mons)
        s = s[:i] + blk + s[j:] if j > 0 else s[:i] + blk
    s = re.sub(r'\n=== TRAINER_LEADER_MIMI ===.*?(?=\n=== |\Z)', '', s, flags=re.S)
    for n in ENG:
        s = re.sub(r'\n=== TRAINER_ENGINEER_%s ===.*?(?=\n=== |\Z)' % n, '', s, flags=re.S)
    s = s.rstrip('\n') + '\n\n' + MIMI
    for n, (num, m, g, mons, *_x) in ENG.items():
        s += '\n' + party_block('TRAINER_ENGINEER_' + n, n, 'Engineer Frlg', 'Engineer Frlg', 'Male', mons, 'Serious')
    open(p, 'w').write(s)

def consts():
    p = os.path.join(ROOT, 'include/constants/opponents_frlg.h'); s = open(p).read()
    s = re.sub(r'#define TRAINER_LEADER_MIMI .*\n', '', s)
    s = re.sub(r'#define TRAINER_ENGINEER_(HOLT|GREER|MASON) .*\n', '', s)
    add = '#define TRAINER_LEADER_MIMI                        KANTO_TRAINER(627) // ARIA ch. 6: Saffron Gym, the Copycat\n'
    for n, (num, *_x) in ENG.items():
        add += '#define TRAINER_ENGINEER_%-26s KANTO_TRAINER(%d) // ARIA ch. 6: Silph engineer\n' % (n, num)
    anchor = '\n#define TRAINER_LEADER_BLAINE_SEAFOAM' if 'TRAINER_LEADER_BLAINE_SEAFOAM' in s else '\n\n#define TRAINERS_COUNT_FRLG '
    s = s.replace(anchor, '\n' + add.rstrip('\n') + anchor, 1)
    cur = int(re.search(r'#define TRAINERS_COUNT_FRLG\s+(\d+)', s).group(1))
    if cur < 631:  # (later chapters add more after 630)
        s = re.sub(r'#define TRAINERS_COUNT_FRLG\s+\d+', '#define TRAINERS_COUNT_FRLG                      631', s)
    s = re.sub(r'\n\n+(#define TRAINER_LEADER_MIMI)', r'\n\1', s)
    open(p, 'w').write(s)

def set_text(src, label, boxes):
    """replace the .string lines of `label::` in a scripts.inc text"""
    i = src.index(label + '::\n'); j = i + len(label) + 3
    k = j
    while k < len(src) and src[k:k+9] == '\t.string ':
        k = src.index('\n', k) + 1
    return src[:j] + strings(boxes) + '\n' + src[k:]

def maps():
    for n, (m, mons, intro, defeat, post) in SCI.items():
        fl = m.split('_')[1]
        sp = os.path.join(ROOT, 'data/maps', m, 'scripts.inc'); s = open(sp).read()
        cap = n.capitalize()
        s = set_text(s, 'SilphCo_%s_Text_%sIntro' % (fl, cap), [intro])
        s = set_text(s, 'SilphCo_%s_Text_%sDefeat' % (fl, cap), [defeat])
        s = set_text(s, 'SilphCo_%s_Text_%sPostBattle' % (fl, cap), [post])
        open(sp, 'w').write(s)
        jp = os.path.join(ROOT, 'data/maps', m, 'map.json'); d = json.load(open(jp))
        for o in d['object_events']:
            if o.get('script') == 'SilphCo_%s_EventScript_%s' % (fl, cap):
                o['flag'] = '0'   # Silph staff, not Rockets: always there
        open(jp, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    for n, (num, m, grunt, mons, intro, defeat, post) in ENG.items():
        jp = os.path.join(ROOT, 'data/maps', m, 'map.json'); d = json.load(open(jp))
        for o in d['object_events']:
            if o.get('script') in (grunt, 'Aria_Ch6_Engineer' + n.capitalize()):
                o['script'] = 'Aria_Ch6_Engineer' + n.capitalize()
                o['graphics_id'] = 'OBJ_EVENT_GFX_WORKER_M'
                o['flag'] = '0'
        open(jp, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')

def inc():
    out = ['@ GENERATED by tools/aria_ch6_trainers.py - Silph engineers (ARIA ch. 6). Lines DRAFT.\n']
    for n, (num, m, grunt, mons, intro, defeat, post) in ENG.items():
        c = n.capitalize()
        out.append('Aria_Ch6_Engineer%s::\n\ttrainerbattle_single TRAINER_ENGINEER_%s, Aria_Ch6_Text_Eng%sIntro, Aria_Ch6_Text_Eng%sDefeat\n'
                   '\tmsgbox Aria_Ch6_Text_Eng%sPost, MSGBOX_AUTOCLOSE\n\tend\n' % (c, n, c, c, c))
        out.append('Aria_Ch6_Text_Eng%sIntro::\n%s\n\nAria_Ch6_Text_Eng%sDefeat::\n%s\n\nAria_Ch6_Text_Eng%sPost::\n%s\n'
                   % (c, strings([intro]), c, strings([defeat]), c, strings([post])))
    open(os.path.join(ROOT, 'data/scripts/aria_ch6_trainers.inc'), 'w').write('\n'.join(out))

if __name__ == '__main__':
    party(); consts(); maps(); inc(); print('ok')
