#!/usr/bin/env python3
"""Where the houses' furniture stands (props_houses.py): furniture_places.py [--base BUILDINGS.bin] > places_furniture.json

Looks through every room with the houses' tiles (GenericBuilding) for the five pieces, in all the wall papers they are drawn on, and
writes a place for each: the old model of that piece goes (looked up in BUILDINGS.bin as it was before: git's own copy if none is
given), the floor under it is the map's own drawing."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from metatile_art import ROOT  # noqa: E402
from splice_buildings import parse, u16  # noqa: E402

# the bottom row of each piece in the different rooms (wall papers, floors), and the row over it when it is only as high as two
PIECES = {
    'house_cabinet': ['296,297', '2CE,2CF', '376,377', '3C2,3C3', '30E,30F'],
    'house_shelf': ['27E,27F', '2B6,2B7', '389,38A'],
    'house_shelf_green': ['2D8,2D9'],
    'house_chest': ['289,28A', '2C1,2C2', '374,375', '3C4,3C5'],
    'house_drawer_green': ['271', '2A9', '351', '3B1'],
    'house_drawer_brown': ['270', '2A8', '350', '3B0', '2D5'],
}


RAISED = (64, 67, 74, 102, 119, 122, 244, 299)
SHADED = (0x221, 0x240, 0x2F3, 0x2F4, 0x2D6)
BEIGE, MATS = (0x296, 0x27E, 0x289, 0x271, 0x270), (0x2CE, 0x2B6, 0x2C1, 0x2A9, 0x2A8)


def main():
    a = sys.argv[1:]
    base = a[a.index('--base') + 1] if '--base' in a else os.path.join(ROOT, 'pc_data/voxel/buildings.bin')
    f = parse(base)
    old = {}
    for p in f['places']:
        m = f['models'][u16(f['pms'][u16(p, 2)], 0)]
        old.setdefault(u16(p, 0), []).append((u16(p, 4), u16(p, 6), m[0], m[1]))
    out = []
    ls = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    for i, l in enumerate(ls):
        if not l or l.get('secondary_tileset') != 'gTileset_GenericBuilding':
            continue
        d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
        w, h = l['width'], l['height']
        m = [v & 0x3FF for v in struct.unpack('<%dH' % (w * h), d[:2 * w * h])]
        for name, rows in PIECES.items():
            for row in rows:
                r = [int(v, 16) for v in row.split(',')]
                for y in range(2, h):
                    for x in range(w - len(r) + 1):
                        if m[y * w + x:y * w + x + len(r)] != r:
                            continue
                        gone = sorted({q for q in old.get(i + 1, []) if q[0] >= x and q[0] + q[2] <= x + len(r) and q[1] >= y - 2
                                       and q[1] + q[3] == y + 1 and q[3] <= 3})
                        # (under the beige wall paper the row along the wall is drawn without its painted shadow - 0x224 as
                        # 0x223, voxel_mesh_builder.c - so is the floor before the furniture
                        # - and so are the mats, 0x221 as 0x229)
                        fl = [0x223 if r[0] in BEIGE else 0x229 if r[0] in MATS else v for v in r]
                        e = {'prop': name, 'map': l['name'].replace('_Layout', ''), 'at': [[x, y - 2]], 'ground': '%03X' % fl[0],
                             'floors': {'%d,2' % k: '%03X' % v for k, v in enumerate(fl)}}
                        if gone:
                            e['drop'] = [list(q) for q in gone]
                        out.append(e)
    # the striped table (its old floor stays)
    for i, l in enumerate(ls):
        if not l or l.get('secondary_tileset') != 'gTileset_GenericBuilding':
            continue
        w, h = l['width'], l['height']
        d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
        m = [v & 0x3FF for v in struct.unpack('<%dH' % (w * h), d[:2 * w * h])]
        at = [[x, y - 1] for y in range(1, h) for x in range(w - 1) if m[y * w + x:y * w + x + 2] in ([0x254, 0x255], [0x372, 0x373], [0x3B2, 0x3B3])]
        if at:
            out.append({'prop': 'house_table_striped', 'map': l['name'].replace('_Layout', ''), 'at': at, 'drop': [q + [2, 2] for q in at]})
    # the orange chairs in the rooms places_houses.json does not have (that one: Rustboro, already in)
    for i, l in enumerate(ls):
        if not l or l.get('secondary_tileset') != 'gTileset_GenericBuilding':
            continue
        w, h = l['width'], l['height']
        d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
        m = [v & 0x3FF for v in struct.unpack('<%dH' % (w * h), d[:2 * w * h])]
        for name, mts in (('chair_w', (0x22B, 0x2DD, 0x2E1)), ('chair_e', (0x22C, 0x2DE, 0x2E2))):
            at = [[x, y] for y in range(h) for x in range(w) if m[y * w + x] in mts]
            if at:
                out.append({'prop': name, 'map': l['name'].replace('_Layout', ''), 'at': at, 'drop': '*'})
    # the rooms with a floor of mats. The row along the back wall and the column along the left one are drawn in shadow (0x221), and so
    # are the mats under a television or a post; the game draws 0x221 light now, but what the old models brought with them as their
    # floor stayed dark, in patches. And where the floor is raised (raised_floors.py) thin green lines ran through the bare floor by the
    # door along the side walls, where those walls' own ground - mats - showed between their patches (Brennan: "weird green lines").
    for i, l in enumerate(ls):
        if not l or l.get('secondary_tileset') != 'gTileset_GenericBuilding' or not old.get(i + 1):
            continue
        w, h = l['width'], l['height']
        d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
        m = [v & 0x3FF for v in struct.unpack('<%dH' % (w * h), d[:2 * w * h])]
        if 0x229 not in m:
            continue
        up = [6] if i + 1 in RAISED else []
        wall = max(old[i + 1], key=lambda q: q[2] * q[3])
        lay = []
        for y in range(2, h):
            x = 0
            while x < w:
                n = x
                while n < w and m[y * w + n] in SHADED:
                    n += 1
                if n > x:
                    lay.append([x, y, n, y + 1, '229'] + ([.036] + up if up else []))
                x = max(n, x + 1)
        if up:
            edge = [y for y in range(h) if m[y * w] in (0x318, 0x320)][0]
            lay += [[x, z0, x + 1.03 - .03 * (x > 1), z1, mt] for x in (0, w - 1.03)
                    for z0, z1, mt in ((edge + .45, edge + 1, '318'), (edge + 1, h - .05, '31B'))]
        if lay:
            out.append({'map': l['name'].replace('_Layout', ''), 'onto': [list(wall)], 'lay': lay})
    print('[\n ' + ',\n '.join(json.dumps(e) for e in out) + '\n]')


if __name__ == '__main__':
    main()
