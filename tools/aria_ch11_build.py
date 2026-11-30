#!/usr/bin/env python3
"""Project ARIA ch. 11 — the League and the Hall of Fame vault. Run from the repo root (idempotent).

Owner decisions (docs/KANTO_PROJECT_ARIA.md, "Ch. 11 League + vault", 2026-11-29 / 2026-11-30):
  * After the Hall of Fame record, LANCE: "Congratulations, Champion. Take a moment. You've earned it." (APPROVED)
    and he walks out. The player is free in the Hall of Fame.
  * The vault door is a SECRET scanner in a plain wall panel: left wall, beside the middle pillar, (0,6).
    Varnell's 10b directions line (APPROVED) tells you which panel. Press A there, it scans the Transfer Pass, the
    wall slides open (the two wall tiles become a doorway) and you walk into the vault.
  * The vault: a new room from the Hall of Fame's own tiles (mockup OK'd). The capsule pillars are sealed cases
    with labels (owner: yes, DRAFT lines). Only the Griseous Orb's case (middle of the back row) opens.
  * Walking out of the vault starts the normal Hall of Fame ending (save, credits) but you wake in the
    Indigo Plateau Pokémon Center (src/post_battle_event_funcs.c), and Varnell calls, a little too eager.
  * The ticket: a NEW key item; the Seagallop ferry in Vermilion goes only to Five Island with it (owner).
  * Before Varnell's request (story 43) Victory Road's gate is closed for a League inspection (DRAFT), so the
    League can't be cleared without the vault.
Every line not listed as APPROVED is DRAFT.
VAR_ARIA_STORY: 44 (Transfer Pass) -> 45 Griseous Orb taken -> 46 Varnell's call + ferry ticket (ch. 11 done).
"""
import json, os, struct, sys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from aria_text import strings, call_strings
from aria_ch6_build import obj, bg

VAULT = 'PokemonLeague_Vault'

def rep(path, old, new):
    p = os.path.join(ROOT, path); s = open(p).read()
    if new in s: return
    assert old in s, (path, old[:60]); s = s.replace(old, new, 1); open(p, 'w').write(s)

def coord(x, y, script, var='VAR_TEMP_0', val='0'):
    return {"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var, "var_value": val, "script": script}

def edit(m, objs=(), bgs=(), coords=(), coords_first=False):
    p = os.path.join(ROOT, 'data/maps', m, 'map.json'); d = json.load(open(p))
    d['object_events'] = [o for o in d['object_events'] if 'ARIA11' not in o.get('local_id', '')] + list(objs)
    d['bg_events'] = [b for b in d['bg_events'] if not b.get('script', '').startswith('Aria_Ch11_')] + list(bgs)
    keep = [c for c in d['coord_events'] if not c.get('script', '').startswith('Aria_Ch11_')]
    d['coord_events'] = (list(coords) + keep) if coords_first else (keep + list(coords))
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')

# ---------------------------------------------------------------- the vault map (11 x 11, Hall of Fame tiles)
F = 0x2B0
GRID = [
    [0x281, 0x282, 0x283, 0x284, 0x285, 0x286, 0x283, 0x284, 0x285, 0x286, 0x287],
    [0x289, 0x28A, 0x28B, 0x28C, 0x28D, 0x28E, 0x28B, 0x28C, 0x28D, 0x28E, 0x288],
    [0x291, 0x292, 0x293, 0x294, 0x295, 0x296, 0x293, 0x294, 0x295, 0x296, 0x290],
    [0x2AB, 0x2B4, F, 0x2B4, F, 0x2B4, F, 0x2B4, F, 0x2B4, 0x2B3],
    [0x2AB, 0x2B5, F, 0x2B5, F, 0x2B5, F, 0x2B5, F, 0x2B5, 0x2AC],
    [0x2AB, 0x2B6, F, 0x2B6, F, 0x2B6, F, 0x2B6, F, 0x2B6, 0x2AC],
    [0x2AB, F, F, F, F, F, F, F, F, F, 0x2AC],
    [0x2AB, 0x2B4, F, 0x2B4, F, F, F, 0x2B4, F, 0x2B4, 0x2AC],
    [0x2AB, 0x2B5, F, 0x2B5, F, F, F, 0x2B5, F, 0x2B5, 0x2AC],
    [0x2B8, 0x2B6, F, 0x2B6, F, F, F, 0x2B6, F, 0x2B6, 0x2B9],
    [0x008, 0x008, 0x008, 0x008, 0x2BA, F, 0x2BB, 0x008, 0x008, 0x008, 0x008],
]
W, H = 11, 11
# cases: (x of the pillar, rows) -> label key. Back row rows 3-5, front row rows 7-9.
CASES = {(1, 'b'): 'Case1', (3, 'b'): 'Case2', (5, 'b'): 'Orb', (7, 'b'): 'Case3', (9, 'b'): 'Case4',
         (1, 'f'): 'Case5', (3, 'f'): 'Case6', (7, 'f'): 'Case7', (9, 'f'): 'Case8'}

SOLID = {0x2AB, 0x2AC, 0x2B3, 0x2B8, 0x2B9, 0x2BA, 0x2BB, 0x2B4, 0x2B5,      # walls, corners, pillar cap + body
         0x2A5, 0x2A6, 0x2A7, 0x2AD, 0x2AF} | set(range(0x288, 0x298)) | {0x2A8, 0x2A9, 0x2AA}  # machine, wall base
def solid(v):
    return (v | 0x400) if (v & 0x3FF) in SOLID else v

def vault_map():
    layouts_p = os.path.join(ROOT, 'data/layouts/layouts.json'); L = json.load(open(layouts_p))
    hof = [l for l in L['layouts'] if l and l.get('id') == 'LAYOUT_POKEMON_LEAGUE_HALL_OF_FAME'][0]
    b = open(os.path.join(ROOT, hof['blockdata_filepath']), 'rb').read()
    vals = [struct.unpack_from('<H', b, i * 2)[0] for i in range(hof['width'] * hof['height'])]
    full = {}
    for v, n in Counter(vals).most_common():
        full.setdefault(v & 0x3FF, v)      # Game Freak's own collision/elevation for each tile
    d = os.path.join(ROOT, 'data/layouts', VAULT); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'map.bin'), 'wb').write(b''.join(struct.pack('<H', solid(full[t])) for row in GRID for t in row))
    # FireRed's Hall of Fame never let the player walk (scripted scene), so its walls and pillars have no collision.
    # Now the player is free there: walls, the wall base, the machine and the pillars (cap + body) become solid; the
    # pillar foot (0x2B6) stays walkable, which is how you reach the strip along the left wall and the panel.
    hp = os.path.join(ROOT, hof['blockdata_filepath'])
    open(hp, 'wb').write(b''.join(struct.pack('<H', solid(v)) for v in vals))
    open(os.path.join(d, 'border.bin'), 'wb').write(open(os.path.join(ROOT, hof['border_filepath']), 'rb').read())
    if not any(l and l.get('id') == 'LAYOUT_POKEMON_LEAGUE_VAULT' for l in L['layouts']):
        i = L['layouts'].index(hof)
        L['layouts'].insert(i + 1, {
            "id": "LAYOUT_POKEMON_LEAGUE_VAULT", "name": VAULT + "_Layout", "width": W, "height": H,
            "border_width": 2, "border_height": 2, "primary_tileset": "gTileset_BuildingFrlg",
            "secondary_tileset": "gTileset_HallOfFame",
            "border_filepath": "data/layouts/%s/border.bin" % VAULT,
            "blockdata_filepath": "data/layouts/%s/map.bin" % VAULT, "layout_version": "frlg"})
        open(layouts_p, 'w').write(json.dumps(L, indent=2, ensure_ascii=False) + '\n')
    g_p = os.path.join(ROOT, 'data/maps/map_groups.json'); G = json.load(open(g_p))
    grp = G['gMapGroup_Dungeons_Frlg']
    if VAULT not in grp:
        grp.append(VAULT)      # appended at the end of the group: no other map changes number (saves)
        open(g_p, 'w').write(json.dumps(G, indent=2, ensure_ascii=False) + '\n')
    md = os.path.join(ROOT, 'data/maps', VAULT); os.makedirs(md, exist_ok=True)
    bgs = []
    for (x, row), key in CASES.items():
        ys = (3, 4, 5) if row == 'b' else (7, 8, 9)
        for y in ys:
            for face in ('BG_EVENT_PLAYER_FACING_ANY',):
                bgs.append(bg(x, y, 'Aria_Ch11_%s' % key, face))
    m = {
        "id": "MAP_POKEMON_LEAGUE_VAULT", "name": VAULT, "layout": "LAYOUT_POKEMON_LEAGUE_VAULT",
        "music": "MUS_RG_SLOW_PALLET", "region": "REGION_KANTO", "region_map_section": "MAPSEC_POKEMON_LEAGUE",
        "requires_flash": False, "weather": "WEATHER_NONE", "map_type": "MAP_TYPE_INDOOR",
        "allow_cycling": False, "allow_escaping": False, "allow_running": False, "show_map_name": False,
        "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
        "object_events": [], "warp_events": [],
        "coord_events": [coord(5, 10, 'Aria_Ch11_VaultExit')],
        "bg_events": bgs}
    open(os.path.join(md, 'map.json'), 'w').write(json.dumps(m, indent=2, ensure_ascii=False) + '\n')
    open(os.path.join(md, 'scripts.inc'), 'w').write(
        '@ Project ARIA ch. 11 — the Hall of Fame vault (scripts in data/scripts/aria_ch11.inc)\n'
        '%s_MapScripts::\n\t.byte 0\n' % VAULT)
    rep('data/event_scripts.s', '\t.include "data/maps/SixIsland_AlteringCave_Frlg/scripts.inc"\n',
        '\t.include "data/maps/SixIsland_AlteringCave_Frlg/scripts.inc"\n\t.include "data/maps/%s/scripts.inc"\n' % VAULT)

def hof_floor():
    # The Hall of Fame tileset's floor/wall tiles carry behavior 0x20, which this engine reads as MB_ICE: once the player
    # walks freely there (FireRed only ever moved them by script) they slid across the room and skipped coord events.
    # Make them plain floor (behavior 0). Same tileset as the Champion's room, which gets normal floor too.
    p = os.path.join(ROOT, 'data/tilesets/secondary/hall_of_fame_frlg/metatile_attributes.bin')
    a = bytearray(open(p, 'rb').read())
    for i in range(0, len(a), 4):
        v = struct.unpack_from('<I', a, i)[0]
        if v & 0x1FF == 0x20:
            struct.pack_into('<I', a, i, v & ~0x1FF)
    open(p, 'wb').write(bytes(a))

# ---------------------------------------------------------------- the ticket
def items():
    rep('include/constants/items.h',
        "    ITEM_TRANSFER_PASS = 880, // Project ARIA 10b: Varnell's (forged) League transfer pass for the vault\n",
        "    ITEM_TRANSFER_PASS = 880, // Project ARIA 10b: Varnell's (forged) League transfer pass for the vault\n"
        "    ITEM_FERRY_TICKET = 881, // Project ARIA ch. 11: Varnell's Seagallop ticket to Five Island\n")
    rep('src/data/items.h', '''        .iconPic = gItemIcon_CardKey,
        .iconPalette = gItemIconPalette_CardKey,
    },
};''', '''        .iconPic = gItemIcon_CardKey,
        .iconPalette = gItemIconPalette_CardKey,
    },

    [ITEM_FERRY_TICKET] =
    {
        .name = ITEM_NAME("Ferry Ticket"),
        .description = COMPOUND_STRING(
            "A Seagallop ticket\\n"
            "to Five Island, from\\n"
            "Dr. Varnell."),
        .price = 0,
        .importance = 1,
        .pocket = POCKET_KEY_ITEMS,
        .type = ITEM_USE_BAG_MENU,
        .fieldUseFunc = ItemUseOutOfBattle_CannotUse,
        .iconPic = gItemIcon_SSTicket,
        .iconPalette = gItemIconPalette_SSTicket,
    },
};''')

# ---------------------------------------------------------------- hooks into FireRed's maps
def maps():
    M = 'data/maps/'
    h = M + 'PokemonLeague_HallOfFame_Frlg/scripts.inc'
    rep(h, '\tdofieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG\n\twaitfieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG\n\tdelay 40\n',
        '\tdofieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG\n\twaitfieldeffect FLDEFF_HALL_OF_FAME_RECORD_FRLG\n\tdelay 40\n'
        '\tgoto_if_eq VAR_ARIA_STORY, 44, Aria_Ch11_AfterRecord   @ ARIA ch. 11: Lance leaves, the vault\n')
    p = os.path.join(ROOT, M, 'PokemonLeague_HallOfFame_Frlg/map.json'); d = json.load(open(p))
    for o in d['object_events']:
        if o.get('local_id') == 'LOCALID_HALL_OF_FAME_PROF_OAK':
            o['flag'] = 'FLAG_TEMP_11'   # removeobject sets it, so Lance stays gone while you walk around
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    edit('PokemonLeague_HallOfFame_Frlg',
         bgs=[bg(0, 6, 'Aria_Ch11_Panel', 'BG_EVENT_PLAYER_FACING_WEST')],
         coords=[coord(5, 11, 'Aria_Ch11_HofExit', 'VAR_ARIA_STORY', '44')])
    # Victory Road is closed until Varnell's request (story 43 = 8 badges, request not heard yet)
    edit('Route22_NorthEntrance_Frlg', coords=[coord(7, 2, 'Aria_Ch11_LeagueClosed', 'VAR_ARIA_STORY', '43')],
         coords_first=True)
    rep(M + 'Route22_NorthEntrance_Frlg/scripts.inc', 'Route22_NorthEntrance_EventScript_BoulderBadgeGuard::\n\tlock\n\tfaceplayer\n',
        'Route22_NorthEntrance_EventScript_BoulderBadgeGuard::\n\tlock\n\tfaceplayer\n'
        '\tgoto_if_eq VAR_ARIA_STORY, 43, Aria_Ch11_LeagueClosedTalk   @ ARIA ch. 11\n')
    # waking up in the Indigo Plateau Pokémon Center: Varnell's call + the ticket
    p = M + 'IndigoPlateau_PokemonCenter_1F_Frlg/scripts.inc'
    rep(p, '\tmap_script MAP_SCRIPT_ON_TRANSITION, IndigoPlateau_PokemonCenter_1F_OnTransition\n',
        '\tmap_script MAP_SCRIPT_ON_TRANSITION, IndigoPlateau_PokemonCenter_1F_OnTransition\n'
        '\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Aria_Ch11_IndigoOnFrame\n')
    rep(p, 'IndigoPlateau_PokemonCenter_1F_OnTransition::\n\tsetrespawn HEAL_LOCATION_INDIGO_PLATEAU\n',
        'IndigoPlateau_PokemonCenter_1F_OnTransition::\n\tsetrespawn HEAL_LOCATION_INDIGO_PLATEAU\n\tcall Aria_Ch11_IndigoOnTransition\n')
    # the ferry to Five Island
    rep(M + 'VermilionCity_Frlg/scripts.inc', 'VermilionCity_EventScript_FerrySailor::\n\tlock\n\tfaceplayer\n',
        'VermilionCity_EventScript_FerrySailor::\n\tlock\n\tfaceplayer\n\tcall Aria_Ch11_Ferry   @ ARIA: Varnell\'s ticket\n')
    # wake in the Indigo Plateau Pokémon Center after this Hall of Fame (not Pallet / home)
    rep('src/post_battle_event_funcs.c', '    SetContinueGameWarpStatus();\n    SetContinueGameWarpToHealLocation(HEAL_LOCATION_PALLET_TOWN);\n',
        '    SetContinueGameWarpStatus();\n'
        '    if (VarGet(VAR_ARIA_STORY) == 45) // Project ARIA ch. 11: the vault night ends at the Indigo Plateau\n'
        '        SetContinueGameWarpToHealLocation(HEAL_LOCATION_INDIGO_PLATEAU);\n'
        '    else\n'
        '        SetContinueGameWarpToHealLocation(HEAL_LOCATION_PALLET_TOWN);\n')

# ---------------------------------------------------------------- text
T = {
 # APPROVED (owner's call 2026-11-29)
 'Lance': ["Congratulations, Champion. Take a moment. You've earned it."],
 'PanelScan': ["{PLAYER} held the Transfer Pass up to the wall panel...", "A light blinks green."],
 'PanelOpen': ["Part of the wall slides open!"],
 'HofExit': ["Varnell's item is still in the vault.", "The panel is on the left wall, beside the middle pillar."],
 'Sealed': ["The case is sealed. The Transfer Pass isn't cleared for it."],
 'Case1': ["The label reads:", "\"Seized from Team Rocket: Silph Scope prototype.\""],
 'Case2': ["The label reads:", "\"Seized from Team Rocket: Master Ball blueprints, stolen from Silph Co.\""],
 'Case3': ["The label reads:", "\"Seized from Team Rocket: fossil crates from the Mt. Moon dig.\""],
 'Case4': ["The label reads:", "\"Seized from Team Rocket: rare stones, uncut. Origin unknown.\""],
 'Case5': ["The label reads:", "\"Seized from Team Rocket: an old relic, a cracked stone tablet.\""],
 'Case6': ["The label reads:", "\"Seized from Team Rocket: Game Corner prize ledgers.\""],
 'Case7': ["The label reads:", "\"Seized from Team Rocket: a Poké Ball jamming device.\""],
 'Case8': ["The label reads:", "\"Seized from Team Rocket: research files from the Cinnabar mansion.\""],
 'OrbLabel': ["The label reads:", "\"Seized from Team Rocket: Griseous Orb.\""],
 'OrbScan': ["{PLAYER} held up the Transfer Pass...", "The lock clicks. The case slides open!"],
 'OrbEmpty': ["The case is empty."],
 'VaultExitNoOrb': ["Varnell's item is still here. The Griseous Orb's case is in the middle of the back row."],
 'LeagueClosed': ["Hold on. Victory Road is closed while the League runs an inspection.",
                  "It should be open again soon."],
 'Nurse': ["Oh, {PLAYER}! You're awake.", "Someone left this for you at the counter."],
}
CALL = ["{PLAYER}! Did you get it? ...Good. Good.",
        "There's a ticket waiting for you at the Pokémon Center counter. The Seagallop ferry in Vermilion will take you to Five Island.",
        "My real facility is there. Bring it to me as soon as you can. Please."]
FERRY = ["That ticket's for the Seagallop to Five Island. Want to sail now?"]
T['Ferry'] = FERRY

def case_script(key):
    return '''Aria_Ch11_%s::
	lockall
	msgbox Aria_Ch11_Text_%s, MSGBOX_DEFAULT
	msgbox Aria_Ch11_Text_Sealed, MSGBOX_DEFAULT
	releaseall
	end
''' % (key, key)

LOGIC = r'''@ Project ARIA — ch. 11 League + Hall of Fame vault. GENERATED by tools/aria_ch11_build.py.
@ VAR_ARIA_STORY: 44 (Transfer Pass) -> 45 Griseous Orb taken -> 46 Varnell's call + Ferry Ticket.

Aria_Ch11_Return::
	return

@ ---- Hall of Fame: after the record (story 44) Lance congratulates you and walks out
Aria_Ch11_AfterRecord::
	setvar VAR_TEMP_1, 1
	call EventScript_SetDefeatedEliteFourFlagsVars
	applymovement LOCALID_HALL_OF_FAME_PROF_OAK, Common_Movement_WalkInPlaceFasterLeft
	applymovement LOCALID_PLAYER, Common_Movement_WalkInPlaceFasterRight
	waitmovement 0
	setspeaker SP_NAME_LANCE
	msgbox Aria_Ch11_Text_Lance, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	applymovement LOCALID_HALL_OF_FAME_PROF_OAK, Aria_Ch11_Movement_LanceLeaves
	waitmovement 0
	removeobject LOCALID_HALL_OF_FAME_PROF_OAK
	playse SE_EXIT
	releaseall
	end

Aria_Ch11_Movement_LanceLeaves:
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_down
	walk_left
	walk_down
	step_end

@ the way out is closed while the Orb is still in the vault
Aria_Ch11_HofExit::
	lockall
	msgbox Aria_Ch11_Text_HofExit, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkUp
	waitmovement 0
	releaseall
	end

@ the secret panel: left wall, beside the middle pillar
Aria_Ch11_Panel::
	goto_if_ne VAR_ARIA_STORY, 44, Aria_Ch11_End
	lockall
	msgbox Aria_Ch11_Text_PanelScan, MSGBOX_DEFAULT
	playse SE_PC_LOGIN
	waitse
	delay 20
	playse SE_DOOR
	setmetatile 0, 6, 0x2B0, FALSE
	setmetatile 0, 7, 0x2B0, FALSE
	special DrawWholeMapView
	msgbox Aria_Ch11_Text_PanelOpen, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkLeft
	waitmovement 0
	warp MAP_POKEMON_LEAGUE_VAULT, 5, 9
	waitstate
	releaseall
	end
Aria_Ch11_End::
	end

@ ---- the vault
Aria_Ch11_Orb::
	lockall
	msgbox Aria_Ch11_Text_OrbLabel, MSGBOX_DEFAULT
	goto_if_ge VAR_ARIA_STORY, 45, Aria_Ch11_OrbEmpty
	msgbox Aria_Ch11_Text_OrbScan, MSGBOX_DEFAULT
	playse SE_PC_LOGIN
	waitse
	giveitem ITEM_GRISEOUS_ORB
	setvar VAR_ARIA_STORY, 45
	releaseall
	end
Aria_Ch11_OrbEmpty::
	msgbox Aria_Ch11_Text_OrbEmpty, MSGBOX_DEFAULT
	releaseall
	end

Aria_Ch11_VaultExit::
	lockall
	goto_if_ge VAR_ARIA_STORY, 45, Aria_Ch11_TheEnd
	msgbox Aria_Ch11_Text_VaultExitNoOrb, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkUp
	waitmovement 0
	releaseall
	end

@ walking out: the normal Hall of Fame ending (save, credits); you wake in the Indigo Plateau Pokémon Center
Aria_Ch11_TheEnd::
	setrespawn HEAL_LOCATION_INDIGO_PLATEAU
	fadescreenspeed FADE_TO_BLACK, 24
	special EnterHallOfFame
	waitstate
	releaseall
	end

@ ---- Indigo Plateau Pokémon Center: Varnell's call, the Ferry Ticket
Aria_Ch11_IndigoOnTransition::
	goto_if_ne VAR_ARIA_STORY, 45, Aria_Ch11_Return
	setvar VAR_TEMP_9, 1
	return

Aria_Ch11_IndigoOnFrame::
	map_script_2 VAR_TEMP_9, 1, Aria_Ch11_IndigoCall
	.2byte 0

Aria_Ch11_IndigoCall::
	lockall
	setvar VAR_TEMP_9, 0
	delay 40
	setspeaker SP_NAME_VARNELL
	pokenavcall Aria_Ch11_Text_Call
	waitmessage
	closemessage
	setspeaker SP_NAME_NONE
	msgbox Aria_Ch11_Text_Nurse, MSGBOX_DEFAULT
	giveitem ITEM_FERRY_TICKET
	setvar VAR_ARIA_STORY, 46
	releaseall
	end

@ ---- Route 22 gate: closed until Varnell's request
Aria_Ch11_LeagueClosed::
	lockall
	msgbox Aria_Ch11_Text_LeagueClosed, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_WalkDown
	waitmovement 0
	releaseall
	end
Aria_Ch11_LeagueClosedTalk::
	msgbox Aria_Ch11_Text_LeagueClosed, MSGBOX_DEFAULT
	release
	end

@ ---- Vermilion: the Seagallop to Five Island
Aria_Ch11_Ferry::
	goto_if_lt VAR_ARIA_STORY, 46, Aria_Ch11_Return
	checkitem ITEM_FERRY_TICKET
	goto_if_eq VAR_RESULT, FALSE, Aria_Ch11_Return
	msgbox Aria_Ch11_Text_Ferry, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, Aria_Ch11_FerryNo
	setvar VAR_0x8004, SEAGALLOP_VERMILION_CITY
	setvar VAR_0x8006, SEAGALLOP_FIVE_ISLAND
	goto EventScript_SailToDest
Aria_Ch11_FerryNo::
	release
	end

'''

def write_inc():
    out = [LOGIC] + [case_script('Case%d' % i) for i in range(1, 9)]
    out += ['Aria_Ch11_Text_%s::\n%s\n' % (k, strings(b)) for k, b in T.items()]
    out.append('Aria_Ch11_Text_Call::\n%s\n' % call_strings(None, CALL))
    open(os.path.join(ROOT, 'data/scripts/aria_ch11.inc'), 'w').write('\n'.join(out))

if __name__ == '__main__':
    vault_map(); hof_floor(); items(); maps(); write_inc()
    rep('data/event_scripts.s', '\t.include "data/scripts/aria_ch9.inc"\n', '\t.include "data/scripts/aria_ch9.inc"\n\t.include "data/scripts/aria_ch11.inc"\n')
    print('ok')
