#!/usr/bin/env python3
"""Project ARIA ch. 12 (second part) — the stairs that were never there, the holding bay, the confrontation.
Idempotent. Run after tools/aria_ch12_build.py.

What the owner has decided (docs/KANTO_PROJECT_ARIA.md):
- 2026-11-14: Blue arrives; together you go back in and find a new staircase down to a bottom floor. Right before
  you go down, Blue says there was never a lower floor - he explored this place after Rocket left.
  Going down is when you see the holding chamber.
- The holding bay: the owner saw the mockup `docs/kanto_mockups/bay2_mons_big.png` (four sealed tanks: Dialga, Palkia,
  Giratina, Hoopa; Emerald Aqua Hideout facility tiles) and approved the **Void** recolour direction
  (`bay_schemes.png`). Recolours only as Varnell-only tileset copies: this map uses two new tilesets that SHARE
  Emerald's tiles/metatiles but carry recoloured palettes (gTileset_AriaBayGeneral, gTileset_AriaBayFacility), so no
  other map changes. The grid is built by the mockup's own script (docs/kanto_mockups/tools/bay2.py) plus a doorway.
- Each tank has a log pointing back (Dialga - a person held from another time; Palkia - teleport drift; Giratina -
  Seafoam + Mansion). Nobody explains it out loud. The terminal: "Good night, Aria."
- Owner lines kept exactly: "Finally... Giratina. I have every piece." / "That's why you brought them in. You knew not
  to ask me, because I'd start questioning your motives." / "After everything you did for me... I can't believe you'd
  betray me." / "I'm sorry, Blue. But she matters more." (APPROVED). The reveal's gist: Aria, the project, "a world
  without her isn't worth having". EVERY OTHER LINE IS DRAFT.
- NOT built: the "breathing" tank pulse, Red Alert (ch. 13), the legendaries tinted by the fluid, ch. 13 itself.

VAR_ARIA_STORY: 48 (Blue at the warehouse) -> 49 the stairs found, Blue's line -> 50 confrontation and reveal done.
"""
import json, os, sys, struct, colorsys
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from aria_text import strings
from aria_ch6_build import obj, bg

MAP = 'FiveIsland_AriaBay'
MAPID = 'MAP_FIVE_ISLAND_ARIA_BAY'
LAYOUT = 'LAYOUT_FIVE_ISLAND_ARIA_BAY'
W, H = 50, 36
DOOR = (21, 1)                       # the way back up: an Aqua Hideout wall doorway left of the core
TANKS = {'Dialga': (2, 7), 'Palkia': (36, 7), 'Giratina': (2, 24), 'Hoopa': (36, 24)}   # tank x, y (12 x 9)
STAIRS = (22, 3)                     # warehouse office: top-left of FireRed's 3x3 Rocket Hideout stairs down


def rep(path, old, new):
    p = os.path.join(ROOT, path); s = open(p).read()
    if new in s: return
    assert old in s, (path, old[:60]); s = s.replace(old, new, 1); open(p, 'w').write(s)


# ------------------------------------------------------------------ the grid (the mockup's script, unchanged)
def grid():
    tools = os.path.join(ROOT, 'docs/kanto_mockups/tools')
    sys.path.insert(0, tools)
    os.environ['WJ_ROOT'] = ROOT
    src = open(os.path.join(tools, 'bay2.py')).read().split("m.save('bay2')")[0]
    cwd = os.getcwd(); os.chdir(tools)
    try:
        g = {}
        exec(compile(src, 'bay2', 'exec'), g)
    finally:
        os.chdir(cwd)
    m = g['m']
    # the doorway: Aqua Hideout B1F's own 3x3 wall doorway (2c3 2c4 2c5 / 2cb 2cc 2cd / 2c6 229 2c7); it replaces the
    # second monitor bank left of the core (x19-20 -> only x19 kept as wall) so it sits in plain wall
    m.fill(19, 0, 2, 1, 0x2e0); m.fill(19, 1, 2, 1, 0x221); m.fill(19, 2, 2, 1, 0x229)
    dx, dy = DOOR
    for j, row in enumerate(((0x2c3, 0x2c4, 0x2c5), (0x2cb, 0x2cc, 0x2cd), (0x2c6, 0x229, 0x2c7))):
        for i, v in enumerate(row):
            m.put(dx - 1 + i, j, v)
    return [row[:] for row in m.g]


def collision(g):
    """Game Freak's own collision for each metatile (most common in Emerald's Facility maps), then the tanks, the
    room's edges and the doorway's frame made solid."""
    L = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    full = {}
    cnt = {}
    for l in L:
        if not l or l.get('secondary_tileset') != 'gTileset_Facility': continue
        d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
        for i in range(len(d) // 2):
            v = struct.unpack_from('<H', d, i * 2)[0]
            cnt.setdefault(v & 0x3FF, Counter())[v >> 10] += 1
    for t, c in cnt.items():
        full[t] = c.most_common(1)[0][0]
    solid = set()
    for tx, ty in TANKS.values():
        for y in range(ty, ty + 9):
            for x in range(tx, tx + 12):
                solid.add((x, y))
    for x in range(W): solid.add((x, H - 1)); solid.add((x, 0))
    for y in range(H): solid.add((0, y)); solid.add((W - 1, y))
    out = []
    for y in range(H):
        for x in range(W):
            t = g[y][x]
            hi = full.get(t, 12)                     # unknown: walkable floor at elevation 3
            if (x, y) in solid: hi = 1
            if (x, y) == DOOR: hi = 12
            if (x, y) in ((DOOR[0] - 1, 1), (DOOR[0] + 1, 1)): hi = 1
            out.append(t | (hi << 10))
    return out


# ------------------------------------------------------------------ the Void palettes (mockup recolor.py, 'void')
def q(c): return tuple(min(248, max(0, int(round(v / 8)) * 8)) for v in c)


def void(rgb):
    r, g, b = [v / 255 for v in rgb]; h, s, v = colorsys.rgb_to_hsv(r, g, b)
    blue = 0.55 < h < 0.72 and s > 0.35
    cyan = 0.42 < h <= 0.55 and s > 0.25
    green = 0.15 < h < 0.42 and s > 0.12
    plat = 0.38 < h < 0.62 and s <= 0.35 and not (blue or cyan and s > 0.25)
    warm = (h < 0.12 or h > 0.9) and s > 0.3
    hue, acc = 0.76, 0.50
    if blue: h, s, v = hue, min(1, s * 1.2), (0.35 + 0.65 * v)
    elif cyan: h, s, v = acc, 0.55, min(1, 0.45 + 0.75 * v)
    elif plat and not cyan: h, s, v = 0.76, 0.30, 0.16 + 0.40 * v ** 1.5
    elif green: h, s, v = hue - 0.04, 0.22, 0.10 + 0.48 * v ** 1.4
    elif warm: h, s, v = 0.92, s, v
    else:
        s = 0.10 + 0.20 * s; v = 0.10 + 0.95 * v ** 1.6; h = 0.70
    return q(tuple(int(x * 255) for x in colorsys.hsv_to_rgb(h, s, min(1, v))))


def palettes():
    out = os.path.join(ROOT, 'data/tilesets/aria_bay')
    os.makedirs(out, exist_ok=True)
    for name, src in (('general', 'data/tilesets/primary/general/palettes'),
                      ('facility', 'data/tilesets/secondary/facility/palettes')):
        for i in range(16):
            ln = open(os.path.join(ROOT, src, '%02d.pal' % i)).read().split('\n')
            cols = [tuple(int(v) for v in l.split()) for l in ln[3:19] if l.strip()]
            cols = [c if k == 0 else void(c) for k, c in enumerate(cols)]
            open(os.path.join(out, '%s_%02d.pal' % (name, i)), 'w').write(
                'JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in cols))


def tileset_code():
    arr = lambda sym, name: ('\n// Project ARIA: the holding bay (Void recolour; tiles shared with Emerald)\n'
                             'const u16 ALIGNED(4) %s[][16] =\n{\n' % sym +
                             ''.join('    INCGFX_U16("data/tilesets/aria_bay/%s_%02d.pal", ".gbapal"),\n' % (name, i)
                                     for i in range(16)) + '};\n')
    p = os.path.join(ROOT, 'src/data/tilesets/graphics.h'); s = open(p).read()
    if 'gTilesetPalettes_AriaBayFacility' not in s:
        s += arr('gTilesetPalettes_AriaBayGeneral', 'general') + arr('gTilesetPalettes_AriaBayFacility', 'facility')
        open(p, 'w').write(s)
    p = os.path.join(ROOT, 'src/data/tilesets/headers.h'); s = open(p).read()
    if 'gTileset_AriaBayFacility' not in s:
        s += ('\n// Project ARIA: the holding bay. Emerald\'s General + Facility tiles, metatiles and animation, with the\n'
              '// Void recolour (docs/kanto_mockups/bay_schemes.png). Only the bay uses these.\n'
              'const struct Tileset gTileset_AriaBayGeneral =\n{\n    .isCompressed = TRUE,\n    .isSecondary = FALSE,\n'
              '    .tiles = gTilesetTiles_General,\n    .palettes = gTilesetPalettes_AriaBayGeneral,\n'
              '    .metatiles = gMetatiles_General,\n    .metatileAttributes = gMetatileAttributes_General,\n'
              '    .callback = InitTilesetAnim_General,\n};\n\n'
              'const struct Tileset gTileset_AriaBayFacility =\n{\n    .isCompressed = TRUE,\n    .isSecondary = TRUE,\n'
              '    .tiles = gTilesetTiles_Facility,\n    .palettes = gTilesetPalettes_AriaBayFacility,\n'
              '    .metatiles = gMetatiles_Facility,\n    .metatileAttributes = gMetatileAttributes_Facility,\n'
              '    .callback = NULL,\n};\n')
        open(p, 'w').write(s)


# ------------------------------------------------------------------ the map
def coord(x, y, script, var='VAR_ARIA_STORY', val='48'):
    return {"type": "trigger", "x": x, "y": y, "elevation": 3, "var": var, "var_value": val, "script": script}


def bay_map():
    g = grid()
    d = os.path.join(ROOT, 'data/layouts', MAP); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'map.bin'), 'wb').write(b''.join(struct.pack('<H', v) for v in collision(g)))
    open(os.path.join(d, 'border.bin'), 'wb').write(struct.pack('<4H', *([0x20a] * 4)))
    lp = os.path.join(ROOT, 'data/layouts/layouts.json'); L = json.load(open(lp))
    if not any(l and l.get('id') == LAYOUT for l in L['layouts']):
        i = [k for k, l in enumerate(L['layouts']) if l and l.get('id') == 'LAYOUT_FIVE_ISLAND_ROCKET_WAREHOUSE'][0]
        L['layouts'].insert(i + 1, {
            "id": LAYOUT, "name": MAP + "_Layout", "width": W, "height": H, "border_width": 2, "border_height": 2,
            "primary_tileset": "gTileset_AriaBayGeneral", "secondary_tileset": "gTileset_AriaBayFacility",
            "border_filepath": "data/layouts/%s/border.bin" % MAP,
            "blockdata_filepath": "data/layouts/%s/map.bin" % MAP, "layout_version": "emerald"})
        open(lp, 'w').write(json.dumps(L, indent=2, ensure_ascii=False) + '\n')
    gp = os.path.join(ROOT, 'data/maps/map_groups.json'); G = json.load(open(gp))
    if MAP not in G['gMapGroup_Dungeons_Frlg']:
        G['gMapGroup_Dungeons_Frlg'].append(MAP)          # at the end: no other map changes number (saves)
        open(gp, 'w').write(json.dumps(G, indent=2, ensure_ascii=False) + '\n')
    md = os.path.join(ROOT, 'data/maps', MAP); os.makedirs(md, exist_ok=True)
    objs = [obj('LOCALID_BAY_VARNELL', 'OBJ_EVENT_GFX_VARNELL', 24, 6, 'Aria_Ch12b_Varnell', 'FLAG_TEMP_11',
                'MOVEMENT_TYPE_FACE_UP'),
            obj('LOCALID_BAY_BLUE', 'OBJ_EVENT_GFX_BLUE', 22, 3, 'Aria_Ch12b_Blue', 'FLAG_TEMP_12',
                'MOVEMENT_TYPE_FACE_DOWN')]
    for name, (tx, ty) in TANKS.items():
        objs.append(obj('LOCALID_BAY_%s' % name.upper(), 'OBJ_EVENT_GFX_SPECIES(%s)' % name.upper(),
                        tx + 5, ty + 4, '0x0', '0', 'MOVEMENT_TYPE_FACE_DOWN'))
    bgs = []
    for name, (tx, ty) in TANKS.items():
        for x in range(tx + 1, tx + 11):
            bgs.append(bg(x, ty + 8, 'Aria_Ch12b_Log%s' % name))
    for x in (23, 24, 25, 26):
        bgs.append(bg(x, 17, 'Aria_Ch12b_Terminal'))
    m = {
        "id": MAPID, "name": MAP, "layout": LAYOUT,
        "music": "MUS_RG_ROCKET_HIDEOUT", "region": "REGION_KANTO", "region_map_section": "MAPSEC_FIVE_ISLAND",
        "requires_flash": False, "weather": "WEATHER_NONE", "map_type": "MAP_TYPE_INDOOR",
        "allow_cycling": False, "allow_escaping": False, "allow_running": True, "show_map_name": False,
        "floor_number": 0, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
        "object_events": objs,
        "warp_events": [{"x": DOOR[0], "y": DOOR[1], "elevation": 3, "dest_map": "MAP_FIVE_ISLAND_ROCKET_WAREHOUSE",
                         "dest_warp_id": "1"}],
        "coord_events": [], "bg_events": bgs}
    open(os.path.join(md, 'map.json'), 'w').write(json.dumps(m, indent=2, ensure_ascii=False) + '\n')
    open(os.path.join(md, 'scripts.inc'), 'w').write(
        '@ Project ARIA ch. 12 — the holding bay under Varnell\'s facility (scripts in data/scripts/aria_ch12b.inc)\n'
        '%s_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, Aria_Ch12b_BayOnTransition\n'
        '\tmap_script MAP_SCRIPT_ON_FRAME_TABLE, Aria_Ch12b_BayOnFrame\n\t.byte 0\n' % MAP)
    rep('data/event_scripts.s', '\t.include "data/maps/PokemonLeague_Vault/scripts.inc"\n',
        '\t.include "data/maps/PokemonLeague_Vault/scripts.inc"\n\t.include "data/maps/%s/scripts.inc"\n' % MAP)


def warehouse():
    p = os.path.join(ROOT, 'data/maps/FiveIsland_RocketWarehouse_Frlg/map.json'); d = json.load(open(p))
    sx, sy = STAIRS
    w = {"x": sx, "y": sy + 1, "elevation": 3, "dest_map": MAPID, "dest_warp_id": "0"}
    if not any(e['dest_map'] == MAPID for e in d['warp_events']):
        d['warp_events'].append(w)
    d['coord_events'] = [c for c in d['coord_events'] if not c['script'].startswith('Aria_Ch12b_')]
    d['coord_events'].append(coord(22, 7, 'Aria_Ch12b_Stairs'))
    open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
    rep('data/maps/FiveIsland_RocketWarehouse_Frlg/scripts.inc',
        'FiveIsland_RocketWarehouse_OnLoad::\n',
        'FiveIsland_RocketWarehouse_OnLoad::\n\tcall Aria_Ch12b_WarehouseOnLoad   @ ARIA ch. 12: the stairs\n')


# ------------------------------------------------------------------ text (DRAFT unless marked)
T = {
 # upstairs, at the office door (owner gist 2026-11-14: Blue says there was never a lower floor)
 'BlueStairs1': ["...Stairs?"],
 'BlueStairs2': ["I went through every room of this place after Rocket cleared out.",
                 "There was never a lower floor."],
 'BlueStairs3': ["Stay close."],
 # the bay
 'VarnellAlone': ["Finally... Giratina.", "I have every piece."],                       # owner line
 'BlueName': ["Varnell."],
 'VarnellTurn': ["Blue. {PLAYER}.", "You shouldn't be down here."],
 'BlueTanks': ["The tears. The readings. Every job you sent us on...", "This is what it was all for."],
 'BlueWhy': ["That's why you brought them in.",
             "You knew not to ask me, because I'd start questioning your motives."],    # owner line
 'VarnellYes': ["...Yes."],
 'BlueBreak': ["After everything you did for me...", "I can't believe you'd betray me."],  # owner line
 'VarnellSorry': ["I'm sorry, Blue. But she matters more."],                           # owner line, APPROVED
 'BlueShe': ["...Your daughter."],
 'VarnellAria': ["Aria. Her name was Aria.",
                 "Rocket took her Clefairy. She went into Pokémon Tower to get it back.",
                 "She never came out."],
 'VarnellProject': ["Project ARIA was never about the tears, Blue.", "It was always about her."],
 'VarnellWorld': ["A world without her isn't worth having."],                          # owner gist
 'VarnellAfter': ["......"],
 'BlueAfter': ["......"],
 # the tank logs (owner 2026-11-29: each tank points back; nobody explains it out loud)
 'LogDialga': ["CONTAINMENT TANK 1 - TIME",
               "Trial: one person drawn forward from another time. Lavender.",
               "Result: arrived alive. Could not be held. Returned within the hour.",
               "Needed: a hold on time itself."],
 'LogPalkia': ["CONTAINMENT TANK 2 - SPACE",
               "Trial: Silph Co. teleport pads, linked to the core.",
               "Result: every arrival a few steps from its target.",
               "Needed: control of where."],
 'LogGiratina': ["CONTAINMENT TANK 3 - THE WORLD IN BETWEEN",
                 "Trial: Seafoam. Time and place both fixed. Held for seconds, then snapped back.",
                 "Cinnabar notes: what they sent came back cold. It had been somewhere in between.",
                 "Needed: a way through. The Orb."],
 'LogHoopa': ["CONTAINMENT TANK 4 - THE RINGS",
              "The doorway itself.", "Everything else in this room is here to aim it."],
 'Terminal': ["The screen is still on. One line is typed at the bottom.", "\"Good night, Aria.\""],
}

LOGIC = r'''@ Project ARIA — ch. 12 (second part): the stairs, the holding bay, the confrontation. GENERATED by
@ tools/aria_ch12b_build.py. VAR_ARIA_STORY: 48 -> 49 stairs found -> 50 confrontation done. Lines DRAFT unless the
@ build script marks them as the owner's.

Aria_Ch12b_Return::
	return

@ ---- upstairs: the stairs in Varnell's office (FireRed Rocket Hideout B1F stairs, 3x3)
Aria_Ch12b_WarehouseOnLoad::
	goto_if_lt VAR_ARIA_STORY, 48, Aria_Ch12b_Return
	setmetatile 22, 3, 0x255, 1
	setmetatile 23, 3, 0x256, 1
	setmetatile 24, 3, 0x257, 1
	setmetatile 22, 4, 0x25D, 0
	setmetatile 23, 4, 0x25E, 1
	setmetatile 24, 4, 0x25F, 1
	setmetatile 22, 5, 0x265, 0
	setmetatile 23, 5, 0x266, 1
	setmetatile 24, 5, 0x267, 1
	return

Aria_Ch12b_Stairs::
	lockall
	fadescreen FADE_TO_BLACK
	setobjectxyperm LOCALID_WAREHOUSE_ARIA12_BLUE, 22, 8
	setobjectxy LOCALID_WAREHOUSE_ARIA12_BLUE, 22, 8
	applymovement LOCALID_WAREHOUSE_ARIA12_BLUE, Common_Movement_FaceUp
	waitmovement 0
	fadescreen FADE_FROM_BLACK
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch12b_Text_BlueStairs1, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_PLAYER, Common_Movement_FaceDown
	waitmovement 0
	msgbox Aria_Ch12b_Text_BlueStairs2, MSGBOX_DEFAULT
	msgbox Aria_Ch12b_Text_BlueStairs3, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	applymovement LOCALID_PLAYER, Common_Movement_FaceUp
	waitmovement 0
	setvar VAR_ARIA_STORY, 49
	releaseall
	end

@ ---- the bay
Aria_Ch12b_BayOnTransition::
	setflag FLAG_TEMP_11
	setflag FLAG_TEMP_12
	goto_if_lt VAR_ARIA_STORY, 49, Aria_Ch12b_Return
	goto_if_gt VAR_ARIA_STORY, 50, Aria_Ch12b_Return
	clearflag FLAG_TEMP_11
	clearflag FLAG_TEMP_12
	goto_if_ne VAR_ARIA_STORY, 49, Aria_Ch12b_BayAfter
	setvar VAR_TEMP_9, 1
	return
Aria_Ch12b_BayAfter::
	setobjectxyperm LOCALID_BAY_BLUE, 23, 6
	setobjectmovementtype LOCALID_BAY_BLUE, MOVEMENT_TYPE_FACE_RIGHT
	setobjectmovementtype LOCALID_BAY_VARNELL, MOVEMENT_TYPE_FACE_LEFT
	return

Aria_Ch12b_BayOnFrame::
	map_script_2 VAR_TEMP_9, 1, Aria_Ch12b_Confront
	.2byte 0

Aria_Ch12b_Confront::
	lockall
	setvar VAR_TEMP_9, 0
	delay 30
	applymovement LOCALID_PLAYER, Aria_Ch12b_Move_PlayerIn
	applymovement LOCALID_BAY_BLUE, Aria_Ch12b_Move_BlueIn
	waitmovement 0
	delay 30
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch12b_Text_VarnellAlone, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch12b_Text_BlueName, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_BAY_VARNELL, Common_Movement_FaceLeft
	waitmovement 0
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch12b_Text_VarnellTurn, MSGBOX_DEFAULT
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch12b_Text_BlueTanks, MSGBOX_DEFAULT
	msgbox Aria_Ch12b_Text_BlueWhy, MSGBOX_DEFAULT
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch12b_Text_VarnellYes, MSGBOX_DEFAULT
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch12b_Text_BlueBreak, MSGBOX_DEFAULT
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch12b_Text_VarnellSorry, MSGBOX_DEFAULT
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch12b_Text_BlueShe, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_BAY_VARNELL, Common_Movement_FaceUp
	waitmovement 0
	delay 30
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch12b_Text_VarnellAria, MSGBOX_DEFAULT
	closemessage
	applymovement LOCALID_BAY_VARNELL, Common_Movement_FaceLeft
	waitmovement 0
	msgbox Aria_Ch12b_Text_VarnellProject, MSGBOX_DEFAULT
	msgbox Aria_Ch12b_Text_VarnellWorld, MSGBOX_DEFAULT
	closemessage
	setspeaker SP_NAME_NONE
	setvar VAR_ARIA_STORY, 50
	releaseall
	end

Aria_Ch12b_Move_PlayerIn:
	walk_down
	walk_down
	walk_down
	walk_down
	walk_right
	face_right
	step_end

Aria_Ch12b_Move_BlueIn:
	walk_down
	walk_down
	walk_down
	walk_right
	face_right
	step_end

Aria_Ch12b_Varnell::
	lock
	setspeaker SP_NAME_VARNELL
	msgbox Aria_Ch12b_Text_VarnellAfter, MSGBOX_DEFAULT
	setspeaker SP_NAME_NONE
	release
	end

Aria_Ch12b_Blue::
	lock
	setspeaker SP_NAME_BLUE
	msgbox Aria_Ch12b_Text_BlueAfter, MSGBOX_DEFAULT
	setspeaker SP_NAME_NONE
	release
	end

Aria_Ch12b_LogDialga::
	msgbox Aria_Ch12b_Text_LogDialga, MSGBOX_SIGN
	end
Aria_Ch12b_LogPalkia::
	msgbox Aria_Ch12b_Text_LogPalkia, MSGBOX_SIGN
	end
Aria_Ch12b_LogGiratina::
	msgbox Aria_Ch12b_Text_LogGiratina, MSGBOX_SIGN
	end
Aria_Ch12b_LogHoopa::
	msgbox Aria_Ch12b_Text_LogHoopa, MSGBOX_SIGN
	end
Aria_Ch12b_Terminal::
	msgbox Aria_Ch12b_Text_Terminal, MSGBOX_SIGN
	end

'''


def write_inc():
    out = [LOGIC] + ['Aria_Ch12b_Text_%s::\n%s\n' % (k, strings(b)) for k, b in T.items()]
    open(os.path.join(ROOT, 'data/scripts/aria_ch12b.inc'), 'w').write('\n'.join(out))


if __name__ == '__main__':
    palettes(); tileset_code(); bay_map(); warehouse(); write_inc()
    rep('data/event_scripts.s', '\t.include "data/scripts/aria_ch12.inc"\n',
        '\t.include "data/scripts/aria_ch12.inc"\n\t.include "data/scripts/aria_ch12b.inc"\n')
    print('ok')
