#!/usr/bin/env python3
"""Project ARIA K7: draft a FireRed cave room's rock heights for typing in by hand (owner 2026-12-10: "By hand" -
as Emerald 3DS typed Meteor Falls' and Rusturf Tunnel's into assets/voxel/relief_fixes.json, not read by the
mountain reader).

usage: kanto_cave_levels.py LAYOUT_ID [--json | --overlay OUT.png]
       (run with 3ds_port/scripts on PYTHONPATH: it reads the room through voxel_building.LayoutArt)

FireRed draws a cave's rock ridges on the upper layer over the floor: their tops light, their south faces a dark
band one cell tall at the foot of each ridge. In the GBA's projection (v = z - y) a ridge LEVEL px high stands
one cell south of where its top is drawn, so a column's run of rock cells from row r0 down to its face's row r1
stands raised over rows r0+1..r1, its face the drop at row r1's south edge. This prints that draft as a map
(one character a cell: '.' the floor, a hex digit the level / 16) for reading against the room's drawing;
--json prints it as relief_fixes.json "cells" ({"x,y": {"level": px}}) once it is right. The rock is told by its
colours (ROCK / FACE: the cave tileset's, normal palette), a cell rock when its upper layer covers half of it with
them; a run of rock with no face at its foot (a pile of stones on the floor) stays down.
"""
import json
import sys

LEVEL = 16
# the hand corrections, room by room, read against the drawing (--overlay): metatiles that are not ridges (piles of
# stones on the floor), metatiles set to a level wherever they are ("level_of": the black outside the chambers, as
# high as the room's belt - a cave carved out of the rock, as Rusturf Tunnel's belt), rectangles raised (x0, y0, x1,
# y1 inclusive, level) or set down (level 0)
HAND = {
    "LAYOUT_MT_MOON_B1F": {
        "not_rock": {0x282, 0x283, 0x29f, 0x2a7},   # the stone piles
        "level_of": {0x2f2: LEVEL},                 # the black round the chambers: the rock they are cut in
        "whole": True,                              # the walls' first rows too: the rock goes on north of them
        "set": [(3, 2, 3, 2, LEVEL), (43, 20, 43, 20, LEVEL),     # ladders drawn on the walls' faces (their warps
                (13, 15, 14, 15, LEVEL), (21, 1, 22, 1, LEVEL),   # the cell under), faces that drip
                # the walls' tops drawn on the lower layer (the rock the drafter reads is the upper's)
                (2, 1, 6, 1, LEVEL), (16, 0, 26, 0, LEVEL), (36, 0, 46, 0, LEVEL), (7, 14, 23, 14, LEVEL),
                (41, 19, 44, 19, LEVEL), (24, 32, 40, 32, LEVEL)],
    },
    "LAYOUT_MT_MOON_1F": {
        "not_rock": {0x282, 0x283, 0x29f, 0x2a7},   # the stone piles
        "set": [(0, 39, 47, 39, LEVEL),             # the room's south wall: its top drawn on row 38
                (0, 2, 1, 38, LEVEL),               # its west wall, down to the south wall (no face of its own)
                (46, 2, 47, 38, LEVEL),             # its east wall, the same
                (2, 20, 10, 21, LEVEL),             # the ridge at rows 19-21 whose face drips (row 22's puddle)
                (24, 30, 29, 31, LEVEL)],           # the ridge at rows 29-31, the same
    },
}
ROCK = {(205, 180, 156), (189, 148, 139), (148, 115, 106), (115, 65, 74), (82, 49, 65), (238, 213, 189),
        (172, 131, 123), (222, 197, 172)}
FACE = {(115, 65, 74), (82, 49, 65), (148, 115, 106)}


def cell_kind(la, x, y, not_rock=()):
    """'rock', 'face' (rock whose dark face colours are most of it) or None."""
    m = la.metatile(x, y)
    if m in not_rock:
        return None
    hi = la.subtiles(m, 1)
    rock = low_face = 0
    for q in range(4):
        for k in range(64):
            rgb, index = hi[q][k]
            if not index:
                continue
            rgb = tuple(rgb)
            if rgb in ROCK:
                rock += 1
                low_face += q >= 2 and rgb in FACE
    if rock < 128:
        return None
    # a face: its lower half three quarters the face's dark colours (the band, its corners with them - 298/29a
    # 105-113 of 128 - not a ridge's rounded side, 290/292 65-88)
    return 'face' if low_face >= 96 else 'rock'


def draft(lid):
    import voxel_building as vb
    la = vb.LayoutArt(lid)
    hand = HAND.get(lid, {})
    kinds = [[cell_kind(la, x, y, hand.get("not_rock", ())) for x in range(la.w)] for y in range(la.h)]
    levels = [[0] * la.w for _ in range(la.h)]
    for x in range(la.w):
        y = 0
        while y < la.h:
            if kinds[y][x] is None:
                y += 1
                continue
            # a stretch of rock down the column, cut after each face (a ridge's foot; another ridge or the room's
            # wall may go on under it)
            r0 = y
            while y < la.h and kinds[y][x] is not None and (y == r0 or kinds[y - 1][x] != 'face'):
                y += 1
            r1 = y - 1
            if kinds[r1][x] == 'face' or r1 == la.h - 1:
                # raised from the row after its first (its top drawn a row north of where it stands) to its face;
                # a face alone (its top past the room's edge, or one cell of rock) is its own cell
                for r in range(r0 if hand.get("whole") else min(r0 + 1, r1), r1 + 1):
                    levels[r][x] = LEVEL
    for y in range(la.h):
        for x in range(la.w):
            if la.metatile(x, y) in hand.get("level_of", {}):
                levels[y][x] = hand["level_of"][la.metatile(x, y)]
    for (x0, y0, x1, y1, level) in hand.get("set", ()):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                levels[y][x] = level
    return la, kinds, levels


def overlay(lid, out):
    """The room's drawing with its raised cells tinted, to check the draft against."""
    import voxel_building as vb
    from PIL import Image, ImageDraw
    la, kinds, levels = draft(lid)
    im = Image.new('RGB', (la.w * 16, la.h * 16))
    px = im.load()
    for y in range(la.h):
        for x in range(la.w):
            m = la.metatile(x, y)
            for layer in (0, 1):
                st = la.subtiles(m, layer)
                for q in range(4):
                    for k in range(64):
                        rgb, index = st[q][k]
                        if index or layer == 0:
                            px[x * 16 + (q & 1) * 8 + k % 8, y * 16 + (q >> 1) * 8 + k // 8] = tuple(rgb)
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(la.h):
        for x in range(la.w):
            if levels[y][x]:
                d.rectangle((x * 16, y * 16, x * 16 + 15, y * 16 + 15), fill=(0, 120, 255, 90))
    im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    im.resize((im.width * 2, im.height * 2), Image.NEAREST).save(out)


def main():
    lid = sys.argv[1]
    if '--overlay' in sys.argv:
        overlay(lid, sys.argv[sys.argv.index('--overlay') + 1])
        return
    la, kinds, levels = draft(lid)
    if '--json' in sys.argv:
        print(json.dumps({"%d,%d" % (x, y): {"level": levels[y][x]}
                          for y in range(la.h) for x in range(la.w) if levels[y][x]}, indent=None))
        return
    print('    ' + ''.join(str(x % 10) for x in range(la.w)))
    for y in range(la.h):
        row = ''
        for x in range(la.w):
            if levels[y][x]:
                row += '%x' % (levels[y][x] // 16)
            elif kinds[y][x] == 'face':
                row += 'v'
            elif kinds[y][x] == 'rock':
                row += '^'
            else:
                row += '.'
        print('%3d %s' % (y, row))


if __name__ == '__main__':
    main()
