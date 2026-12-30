#!/usr/bin/env python3
"""Brennan 2026-11-22 13:37 list B1 (Rusturf Tunnel: "The small rocks scattered across the tunnel floor ... are still
flat 2D ground textures - convert them into proper 3D rock models"): the drawn rocks' own pixels as cards in
voxel/trees.rgba5551, for voxel_tree.c's rock mounds (VoxelTree_EmitInstance: a mound of the card's columns, as the
Rock Smash rocks are - voxel_entities.c EmitMound - on the plain ground VoxelTree_GroundMetatile names).

Cards, 16x16 each, row 112: x 64 Rusturf 0x203 (an olive rock on the floor), 80 0x204 (olive rocks), 96 0x205 (a grey
rock on the rock tops), 112 0x206 (grey rocks). A rock pixel is one where the metatile's top layer is drawn over its
ground (the whole drawing differs from its ground layer alone). Rusturf's colours toned as voxel_gl.c CaveToneDown
tones its atlas (45% to grey, 88% bright).

usage: add_rock_cards.py TREES.rgba5551 [--only-new] (rewritten in place; needs 3ds_port/scripts)
"""
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '3ds_port', 'scripts'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_tree_cards import tex, pack  # noqa: E402

CARDS = [('LAYOUT_RUSTURF_TUNNEL', 0x203, 64, True), ('LAYOUT_RUSTURF_TUNNEL', 0x204, 80, True),
         ('LAYOUT_RUSTURF_TUNNEL', 0x205, 96, True), ('LAYOUT_RUSTURF_TUNNEL', 0x206, 112, True)]
# Brennan 2026-11-22 (C7): the four rocks by Fallarbor's Contest Hall (Fallarbor 0x223, a mossy boulder on the soil),
# card at (16, 48), not toned. Written with --only-new (the Rusturf cards already there).
# (2026-11-26: it was at (0, 32), and 0x20E below at (16, 32) - rows 32-35 there are the bottom of the large tree's
# crown card, which must stay clear: the rocks' tops showed under every large crown where the ground dips. Moved.)
CARDS_ROW = {('LAYOUT_FALLARBOR_TOWN', 0x223): 48}
CARDS += [('LAYOUT_FALLARBOR_TOWN', 0x223, 16, False)]
# C9: Meteor Falls' floor rocks 0x20E at (64, 48), 0x20F at (0, 48) (0x21F, the same rocks on the darker floor, uses
# 0x20F's card)
CARDS_ROW.update({('LAYOUT_METEOR_FALLS_1F_1R', 0x20E): 48, ('LAYOUT_METEOR_FALLS_1F_1R', 0x20F): 48})
CARDS += [('LAYOUT_METEOR_FALLS_1F_1R', 0x20E, 64, False), ('LAYOUT_METEOR_FALLS_1F_1R', 0x20F, 0, False)]
# Project QA 2026-12-03 (Brennan's Hoenn 3D review: Safari Zone North "pebble ricks are 2D, needs to be 3D"; Route 113
# "the small rocks/boulders are 2D, needs to be 3D"): the General's small rock on the sand 0x0E2 (every map that has it)
# at (192, 48); Route 113's (the Fallarbor tileset's) ash-covered boulder 0x219 at (208, 48) and rock pile 0x21A at
# (224, 48). (Not 128-191 x 0-47: kanto-port's Kanto tree card is there.) Written with --only-new.
CARDS_ROW.update({('LAYOUT_SAFARI_ZONE_NORTH', 0x0E2): 48, ('LAYOUT_ROUTE113', 0x219): 48, ('LAYOUT_ROUTE113', 0x21A): 48})
CARDS += [('LAYOUT_SAFARI_ZONE_NORTH', 0x0E2, 192, False), ('LAYOUT_ROUTE113', 0x219, 208, False),
          ('LAYOUT_ROUTE113', 0x21A, 224, False)]

# Project QA 2026-12-03 (Brennan on the fixes page, Shoal Cave's ice room: "Rocks need to be 3D"): its ice rocks, 0x37D
# (one rock) at (160, 48) and 0x37E (a cluster) at (176, 48), the Cave tileset's (only this room has them). They are
# drawn on the bottom layer with the ice, no top layer: a rock pixel is one of the rock's own colours (ROCK_COLOURS:
# its dark blue outlines and white) or enclosed by them. Written with --only-new.
ICE = 'LAYOUT_SHOAL_CAVE_LOW_TIDE_ICE_ROOM'
CARDS_ROW.update({(ICE, 0x37D): 48, (ICE, 0x37E): 48})
CARDS += [(ICE, 0x37D, 160, False), (ICE, 0x37E, 176, False)]
# Project QA - Change 13 (Brennan, Mirage Tower 3F: "rocks should be 3D"): the Mirage Tower tileset's boulder 0x202 at
# (128, 80) and rock cluster 0x203 at (144, 80) (drawn on the top layer over the sand). Written with --only-new.
MIRAGE = 'LAYOUT_MIRAGE_TOWER_3F'
CARDS_ROW.update({(MIRAGE, 0x202): 80, (MIRAGE, 0x203): 80})
CARDS += [(MIRAGE, 0x202, 128, False), (MIRAGE, 0x203, 144, False)]
# (Brennan, Shoal Cave high tide inner room: "these all should be 3D"): the Cave tileset's dark rock 0x205 on the sand
# (Shoal Cave, Victory Road) at (160, 80), drawn on the bottom layer: its own colours (black, the dark reds, the
# highlight) and what they enclose.
SHOAL = 'LAYOUT_SHOAL_CAVE_HIGH_TIDE_INNER_ROOM'
CARDS_ROW.update({(SHOAL, 0x205): 80})
CARDS += [(SHOAL, 0x205, 160, False)]
# (and its pale stones by the tide pools, 0x35B, drawn on the top layer: at (176, 80))
CARDS_ROW.update({(SHOAL, 0x35B): 80})
CARDS += [(SHOAL, 0x35B, 176, False)]
# Project QA Change 14 (Brennan, Sky Pillar's top: five boxes on its rocks, "needs to be 3D"): the Pacifidlog tileset's rock
# 0x20F at (192, 80) - 0x207 is the same rock on the dark row under the wall, 0x2AD at the north rail - and its rubble 0x21F at
# (208, 80) (0x217 on the dark row). Sky Pillar's five floors have them too. Written with --only-new.
SKY = 'LAYOUT_SKY_PILLAR_TOP'
CARDS_ROW.update({(SKY, 0x20F): 80, (SKY, 0x21F): 80})
CARDS += [(SKY, 0x20F, 192, False), (SKY, 0x21F, 208, False)]
ROCK_COLOURS = {(ICE, 0x37D): {(0, 115, 222), (57, 148, 246), (106, 180, 255), (255, 255, 255)},
                (ICE, 0x37E): {(0, 115, 222), (57, 148, 246), (106, 180, 255), (255, 255, 255)},
                (SHOAL, 0x205): {(0, 0, 0), (82, 41, 49), (115, 74, 57), (255, 230, 156)}}


def slot_free(d, x0, y0):
    return all(struct.unpack_from('<H', d, 2 * tex(x, y))[0] & 1 == 0 for y in range(y0, y0 + 16)
               for x in range(x0, x0 + 16))


# Brennan 2026-11-23 06:28 (Meteor Falls' 3D rocks came out darker than the drawing): "brighter them to darker grey"
# - its cards' colours lifted BRIGHT x (still a grey darker than the floor). Applied as the cards are written.
BRIGHT = {('LAYOUT_METEOR_FALLS_1F_1R', 0x20E): 1.3, ('LAYOUT_METEOR_FALLS_1F_1R', 0x20F): 1.3,
          # (the ice rocks: as mounds their sides - the drawing's mid blue - face the camera and the white tops are
          # foreshortened; lifted so they read as the white rocks of the 2D drawing)
          ('LAYOUT_SHOAL_CAVE_LOW_TIDE_ICE_ROOM', 0x37D): -0.35, ('LAYOUT_SHOAL_CAVE_LOW_TIDE_ICE_ROOM', 0x37E): -0.35}


def bright(c, k):
    # (k < 0: -k of the way to white, the hue kept - the ice rocks; multiplied, their blue went teal)
    if k < 0:
        return tuple(min(255, int(round(v + (255 - v) * -k))) for v in c)
    return tuple(min(255, int(round(v * k))) for v in c)


def tone(c):
    r, g, b = c
    y = 0.299 * r + 0.587 * g + 0.114 * b
    return tuple(max(0, min(255, int(round((v + (y - v) * 0.45) * 0.88)))) for v in (r, g, b))


def main():
    try:
        from voxel_building import LayoutArt
    except ImportError:             # (without the 3DS port's scripts: this repo's own tileset files, metatile_art.py)
        import json
        import re
        import metatile_art

        class LayoutArt:
            def __init__(self, layout):
                l = [q for q in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'] if q.get('id') == layout][0]
                self.sets = [re.sub(r'(?<!^)(?=[A-Z])', '_', l[k].replace('gTileset_', '')).lower()
                             for k in ('primary_tileset', 'secondary_tileset')]

            def cell_image(self, m, layers=(0, 1)):
                return metatile_art.metatile_image(self.sets[0], self.sets[1], m, layers)
    path = sys.argv[1]
    d = bytearray(open(path, 'rb').read())
    only_new = '--only-new' in sys.argv
    # --redo LAYOUT:HEX[,LAYOUT:HEX]: write just these cards again over their slots
    only = None
    if '--redo' in sys.argv:
        only = {(a.split(':')[0], int(a.split(':')[1], 16)) for a in sys.argv[sys.argv.index('--redo') + 1].split(',')}
        for (lay, mm) in only:
            x0 = [c[2] for c in CARDS if c[0] == lay and c[1] == mm][0]
            y0 = CARDS_ROW.get((lay, mm), 112)
            for yy in range(y0, y0 + 16):
                for xx in range(x0, x0 + 16):
                    struct.pack_into('<H', d, 2 * tex(xx, yy), 0)
    for layout, m, x0, toned in CARDS:
        y0 = CARDS_ROW.get((layout, m), 112)
        if only and (layout, m) not in only:
            continue
        if only_new and ((layout, m) not in CARDS_ROW or not slot_free(d, x0, CARDS_ROW[(layout, m)])):
            continue
        assert all(struct.unpack_from('<H', d, 2 * tex(x, y))[0] & 1 == 0 for y in range(y0, y0 + 16)
                   for x in range(x0, x0 + 16)), 'slot %d,%d not free' % (x0, y0)
        a = LayoutArt(layout)
        base = a.cell_image(m, layers=(0,)).convert('RGB')
        full = a.cell_image(m).convert('RGB')
        if (layout, m) in ROCK_COLOURS:
            drawn = {(x, y) for y in range(16) for x in range(16) if full.getpixel((x, y)) in ROCK_COLOURS[(layout, m)]}
        else:
            drawn = {(x, y) for y in range(16) for x in range(16) if full.getpixel((x, y)) != base.getpixel((x, y))}
        # the rock's own holes (its highlights are the ground's colour, drawn through it) are rock too: only what the
        # card's edge reaches without crossing the rock is ground
        out, todo = set(), [(x, y) for x in range(-1, 17) for y in (-1, 16)] + [(x, y) for y in range(16) for x in (-1, 16)]
        while todo:
            q = todo.pop()
            if q in out or q in drawn or not (-1 <= q[0] <= 16 and -1 <= q[1] <= 16):
                continue
            out.add(q)
            todo += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
        for y in range(16):
            for x in range(16):
                c = full.getpixel((x, y))
                rock = (x, y) not in out
                c = tone(c) if toned else bright(c, BRIGHT.get((layout, m), 1.0))
                struct.pack_into('<H', d, 2 * tex(x0 + x, y0 + y), pack(c if rock else None))
    open(path, 'wb').write(d)
    print('%d rock cards written' % len(CARDS))


if __name__ == '__main__':
    main()
