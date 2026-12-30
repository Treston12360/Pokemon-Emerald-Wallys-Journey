#!/usr/bin/env python3
"""The ground laid under a terrace's rim is the floor of the terrace behind it, not that terrace's own rim.

plain_ground.py RELIEF.bin [OUT.bin] [--list (only list)] [--where (the cut squares changed)]
A cut record's `ground` (voxel_relief.h) is the metatile that runs on, flat at `foot`, under a rim standing over it: it shows
through the notches of the rim's drawn edge. Where the terrace behind is one square deep, the generator took that square's own
drawing - a rim itself, with the sea or the grass behind it along its top - and thin blue (Routes 124-131) or green lines
(Route 119, Ever Grande City, Route 112) ran along the rims in front. Such a ground becomes the rock's plain floor. Records
that carry the flank north of them on (GOES_ON) keep theirs: there the metatile is that flank. Project QA Change 14."""
import json
import os
import struct
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from splice_relief import parse  # noqa: E402

GOES_ON = 2 << 8
GOES_ON_FACE = 32 << 8
# the side a back corner goes on as (`wall` of a GOES_ON_FACE record): over rock, grass, sand, the sea as the corner is - the sea's own
# side (its shore along its foot) under a corner over rock stood as a few blue points beside it (Routes 127/128)
FLANK = {0x06B: 0x073, 0x06D: 0x075, 0x068: 0x070, 0x06A: 0x072, 0x080: 0x088, 0x082: 0x08A, 0x172: 0x17A, 0x175: 0x17A, 0x174: 0x17C,
         0x176: 0x17C, 0x33B: 0x17A, 0x33D: 0x17C}
SIDES = {0x070, 0x072, 0x073, 0x075, 0x088, 0x08A, 0x17A, 0x17C}
DRAWN = {0x06B: 0x071, 0x06C: 0x071, 0x06D: 0x071, 0x094: 0x071, 0x2A8: 0x2B1, 0x2A9: 0x2B1, 0x2AA: 0x2B1}
FACES = {0x070, 0x072, 0x073, 0x074, 0x075, 0x078, 0x079, 0x07A, 0x07B, 0x07C, 0x07D, 0x088, 0x089, 0x08A, 0x0A9, 0x0EE, 0x17A, 0x17C, 0x17D, 0x17E, 0x182, 0x184}
RIMS = {m: 0x071 for m in (0x069, 0x06C, 0x081, 0x0B4, 0x173, 0x17B, 0x157, 0x068, 0x06B, 0x080, 0x15E, 0x172, 0x175,
                           0x06A, 0x06D, 0x082, 0x15F, 0x174, 0x176, 0x0BE, 0x0BF)}
MOSSDEEP = dict([(m, 0x071) for m in (0x33B, 0x33C, 0x33D, 0x33E, 0x202, 0x203)] +
                [(m, 0x2B1) for m in (0x2A8, 0x2A9, 0x2AA, 0x2AB, 0x2AC, 0x2AD, 0x338, 0x339, 0x33A)])


def main():
    from relief_at import ROOT, cells as heights
    a = [q for q in sys.argv[1:] if not q.startswith('--')]
    lay = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    b = bytearray(open(a[0], 'rb').read())
    cells = parse(a[0])['cells']
    start = bytes(b).index(cells[0] + cells[1] + cells[2])
    recs = [struct.unpack_from('<HBBHhHHH', c, 0) for c in cells]
    own = {r[:3]: r for r in recs}
    maps, done, left, seen = {}, Counter(), [], {}
    for i, (lid, x, y, var, foot, ground, wall, sides) in enumerate(recs):
        l = lay[lid - 1]
        if 'id' not in l or l['primary_tileset'] != 'gTileset_General':
            continue
        name = l['name'].replace('_Layout', '')
        side = FLANK.get(ground) if sides & GOES_ON_FACE else None
        if side is not None and wall in SIDES and wall != side:
            done[(name, 'side %03X under %03X' % (wall, ground), '%03X' % side)] += 1
            struct.pack_into('<H', b, start + 14 * i + 10, side)
        rims = {**RIMS, **MOSSDEEP} if l['secondary_tileset'] == 'gTileset_Mossdeep' else RIMS
        if sides & GOES_ON or ground not in rims:
            continue
        if lid not in maps:
            d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
            maps[lid] = heights(a[0], lid), [v & 0x3FF for v in struct.unpack('<%dH' % (len(d) // 2), d)], l['width'], l['height']
        h, m, w, tall = maps[lid]
        # (a rim drawn with rock behind it stands on rock, wherever the generator found its ground)
        to = DRAWN.get(m[y * w + x]) if var != 0xFFFF else None
        # the rim it was taken from, straight behind first; its top is the floor, what stands behind it is that rim's own ground
        for dx, dy in [] if to else [(0, -1), (-1, -1), (1, -1), (-1, 0), (1, 0), (0, 0), (0, 1), (-1, 1), (1, 1), (0, -2), (0, -3), (-2, 0), (2, 0)]:
            u, v = x + dx, y + dy
            if not (0 <= u < w and 0 <= v < tall) or m[v * w + u] != ground:
                continue
            g = h.get((u, v)) or [0] * 25
            r = own.get((lid, u, v))
            if any(abs(q - foot) <= 4 for q in g[20:25]) and min(abs(q - foot) for q in g[20:25]) < min(abs(q - foot) for q in g[:5]) + (min(g) == max(g)):
                to = rims[ground]
            elif r and r[5] < 0xFFFE and r[5] not in rims and r[5] not in FACES:
                to = r[5]
            if to is not None:
                break
        if to is None:
            left.append((name, x, y, '%03X' % m[y * w + x], 'foot %d ground %03X' % (foot, ground)))
            continue
        done[(name, '%03X' % ground, '%03X' % to)] += 1
        if var != 0xFFFF:
            seen.setdefault(name, []).append((x, y))
        struct.pack_into('<H', b, start + 14 * i + 8, to)
    for k, n in sorted(done.items()):
        print(k[0], k[1], '->', k[2], n)
    print(sum(done.values()), 'grounds;', len(left), 'left as they are:', left if '--list' in sys.argv else '')
    if '--where' in sys.argv:
        for k, v in seen.items():
            print(k, v)
    if '--list' not in sys.argv:
        open(a[1] if len(a) > 1 else a[0], 'wb').write(b)


if __name__ == '__main__':
    main()
