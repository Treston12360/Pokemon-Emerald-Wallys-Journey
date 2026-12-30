#!/usr/bin/env python3
"""The heights of an outdoor rock map on the General's cliffs, worked out from what the map draws (cave_levels.py's way).

usage: cliff_levels.py RELIEF.bin LAYOUT [--out FILE] [--feet] [--report] [--keep x0,y0,x1,y1 ...] [--only x0,y0,x1,y1 ...] [--where PX]
                       [--anchor X,Y] [--pin X,Y,PX ...]
                       [--as X,Y,MT ...] [--floor PX]

Every cliff tile of the General set says how much higher one side is than the other: 079 07C 0A9 091 a front face, 070 073 a
slope up to the east, 072 075 one down to the east, 078 07B / 07A 07D a platform's front corners, 089 / 074 the inner corners,
068 06B / 06A 06D its back corners, 069 0BE 0BF 002 0D3 0D4 a floor with a rim along its north edge. Least squares over all of
them, with the floors people walk on level and on whole levels, gives every square's height at once - no ridge comes out half
a level high because the count round the other way missed one. The square --anchor (without one: the largest walked floor)
keeps the height it had. --pin X,Y,PX: that square level at PX pixels (rock nobody stands on, at a corner the drawing leaves open).
--floor PX: nothing lower than that (the sea's level). --as X,Y,MT: read that square as if tile MT (hex) were drawn there (a boulder's foot used as a cliff's corner).
The feet of the cut records of the squares it changes (where the ground runs on under a face or behind a rim) go to the lowest
point of their square and of the edges round it (--feet: of every record of the map).
A square a model stands on (a boulder) keeps its heights.
Made for Mt. Pyre outside (Project QA Change 14, Brennan on its east ridges: "heights are very wrong on this section",
"heights need fixed").
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cave_levels as C  # noqa: E402
from relief_at import cells, layout_number  # noqa: E402
from splice_relief import parse  # noqa: E402
from collections import Counter  # noqa: E402
import struct  # noqa: E402

# over grass, rock, sand, shallow water and the sea
C.FRONT = {0x079, 0x07C, 0x0A9, 0x091, 0x09F, 0x0A7, 0x0AF, 0x0CF, 0x1A0, 0x1A8}
C.WEST = {0x070, 0x073, 0x088, 0x0EE, 0x166, 0x17A}
C.EAST = {0x072, 0x075, 0x08A, 0x167, 0x17C, 0x18F}
C.BACK = {0x069, 0x06C, 0x081, 0x0B4, 0x002, 0x0BE, 0x0BF, 0x157, 0x173, 0x17B, 0x0D3, 0x0D4}
C.BACKW, C.BACKE = {0x068, 0x06B, 0x080, 0x093, 0x0A3, 0x15E, 0x172, 0x175}, {0x06A, 0x06D, 0x082, 0x094, 0x0A4, 0x15F, 0x174, 0x176}
C.INNER = set()
# the same shapes a town's own tile set draws again: (front, west, east, back, north-west, north-east, south-west, south-east)
OWN = {'gTileset_Facility': ((0x328, 0x329), (0x33A, 0x33B), (0x33D,), (), (), (), (0x33C,), ()),     # (Mt. Pyre's red path)
       'gTileset_Mossdeep': ((0x349, 0x2B9), (0x340, 0x2B0), (0x342, 0x2B2), (0x33C, 0x33E, 0x339, 0x2AC, 0x2A9), (0x33B, 0x202, 0x338, 0x2AB, 0x2A8),
                             (0x33D, 0x203, 0x33A, 0x2AD, 0x2AA), (0x348, 0x2B8), (0x34A, 0x2BA))}
C.SW, C.SE = {0x078, 0x07B, 0x090, 0x09B, 0x0AB, 0x16E, 0x17D, 0x182}, {0x07A, 0x07D, 0x092, 0x09C, 0x0AC, 0x16F, 0x17E, 0x184}
C.CSW, C.CSE = {0x089}, {0x074}
C.DECK = set()
C.FACE = C.FRONT | C.WEST | C.EAST | C.BACKW | C.BACKE | C.SW | C.SE | C.CSW | C.CSE


class Cliffs(C.Solver):
    anchor = None
    pins = []
    read_as = []
    low = None
    standing = set()

    def lattice(self, x, y):
        if (x, y) in self.standing:
            return self.old.get((x, y), [0] * 25)
        g = super().lattice(x, y)
        return g if self.low is None else [max(v, self.low) for v in g]

    def build(self):
        import json
        l = json.load(open(os.path.join(C.ROOT, 'data/layouts/layouts.json')))['layouts'][self.lid - 1]
        for name, more in zip(('FRONT', 'WEST', 'EAST', 'BACK', 'BACKW', 'BACKE', 'SW', 'SE'), OWN.get(l['secondary_tileset'], ())):
            setattr(C, name, getattr(C, name) | set(more))
            if name != 'BACK':
                C.FACE |= set(more)
        # (a square a model stands on - a boulder - is the floor under it, and keeps what it has)
        for x, y in models(self.lid):
            if 0 <= x < self.w and 0 <= y < self.h:
                self.m[y * self.w + x] = 0x071
                self.standing.add((x, y))
        for x, y, m in self.read_as:
            self.m[y * self.w + x] = m
        super().build()
        size = Counter(self.find(self.v(x, y, 0)) for y in range(self.h) for x in range(self.w) if self.walked(x, y))
        most = self.find(self.v(self.anchor[0], self.anchor[1], 0)) if self.anchor else size.most_common(1)[0][0]
        self.ground = [self.v(x, y, 0) for y in range(self.h) for x in range(self.w)
                       if self.walked(x, y) and self.find(self.v(x, y, 0)) == most]

    def solve(self, fixed):
        for x, y, px in self.pins:
            for k in range(4):
                fixed.setdefault(self.find(self.v(x, y, k)), px / 16.0)
        return super().solve(fixed)


def models(lid):
    """the squares of a map models stand on (buildings.bin)"""
    from splice_buildings import parse as parse_buildings, u16
    f = parse_buildings(os.path.join(C.ROOT, 'pc_data/voxel/buildings.bin'))
    out = set()
    for p in f['places']:
        if u16(p, 0) == lid:
            m = f['models'][u16(f['pms'][u16(p, 2)], 0)]
            x, y = struct.unpack_from('<hh', p, 4)
            out |= {(x + i, y + j) for i in range(m[0]) for j in range(m[1])}
    return out


def feet(path, lid, before):
    """the feet of the cut records of every square whose heights are not what they were (`before`: the map's squares; None:
    all): the lowest of its own points and of the edges round it - behind a rim that is the ground behind it"""
    p = parse(path)
    g = cells(path, lid)
    n, new = 0, [bytearray(c) for c in p['cells']]
    flat = [0] * 25
    for c in new:
        l, x, y, var, foot = struct.unpack_from('<HBBHh', c, 0)
        if l == lid and (before is None or list(g.get((x, y), flat)) != list(before.get((x, y), flat))):
            low = min(g.get((x, y), flat))
            for dx, dy, edge in ((0, -1, range(20, 25)), (0, 1, range(0, 5)), (-1, 0, range(4, 25, 5)), (1, 0, range(0, 25, 5))):
                low = min([low] + [g.get((x + dx, y + dy), flat)[k] for k in edge])
            n += low != foot
            struct.pack_into('<h', c, 6, low)
    blob = bytearray(open(path, 'rb').read())
    # (the records are written where they stood: same count, same place)
    at = struct.unpack_from('<I', blob, len(blob) - 8)[0] + 4
    at += sum(len(v) for v in p['variants'])
    for c in new:
        blob[at:at + len(c)] = c
        at += len(c)
    open(path, 'wb').write(blob)
    print('%d feet moved' % n)


if __name__ == '__main__':
    if '--anchor' in sys.argv:
        i = sys.argv.index('--anchor')
        Cliffs.anchor = [int(v) for v in sys.argv[i + 1].split(',')]
        del sys.argv[i:i + 2]
    if '--floor' in sys.argv:
        i = sys.argv.index('--floor')
        Cliffs.low = int(sys.argv[i + 1])
        del sys.argv[i:i + 2]
    while '--pin' in sys.argv:
        i = sys.argv.index('--pin')
        Cliffs.pins.append([int(v) for v in sys.argv[i + 1].split(',')])
        del sys.argv[i:i + 2]
    while '--as' in sys.argv:
        i = sys.argv.index('--as')
        x, y, m = sys.argv[i + 1].split(',')
        Cliffs.read_as.append((int(x), int(y), int(m, 16)))
        del sys.argv[i:i + 2]
    C.Solver = Cliffs
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    name = [v for i, v in enumerate(sys.argv[1:], 1) if not v.startswith('--') and sys.argv[i - 1] not in ('--out', '--keep', '--only', '--where')][1]
    path = [v for i, v in enumerate(sys.argv[1:], 1) if not v.startswith('--') and sys.argv[i - 1] not in ('--out', '--keep', '--only', '--where')][0]
    before = cells(path, layout_number(name))
    if '--feet' in sys.argv:
        sys.argv.remove('--feet')
        before = None
    C.main()
    if out:
        feet(out, layout_number(name), before)
