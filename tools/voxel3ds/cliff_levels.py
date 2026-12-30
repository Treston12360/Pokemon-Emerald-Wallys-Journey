#!/usr/bin/env python3
"""The heights of an outdoor rock map on the General's cliffs, worked out from what the map draws (cave_levels.py's way).

usage: cliff_levels.py RELIEF.bin LAYOUT [--out FILE] [--report] [--keep x0,y0,x1,y1 ...] [--anchor X,Y] [--pin X,Y,PX ...]
                       [--as X,Y,MT ...] [--floor PX]

Every cliff tile of the General set says how much higher one side is than the other: 079 07C 0A9 091 a front face, 070 073 a
slope up to the east, 072 075 one down to the east, 078 07B / 07A 07D a platform's front corners, 089 / 074 the inner corners,
068 06B / 06A 06D its back corners, 069 0BE 0BF 002 0D3 0D4 a floor with a rim along its north edge. Least squares over all of
them, with the floors people walk on level and on whole levels, gives every square's height at once - no ridge comes out half
a level high because the count round the other way missed one. The square --anchor (without one: the largest walked floor)
keeps the height it had. --pin X,Y,PX: that square level at PX pixels (rock nobody stands on, at a corner the drawing leaves open).
--floor PX: nothing lower than that (the sea's level). --as X,Y,MT: read that square as if tile MT (hex) were drawn there (a boulder's foot used as a cliff's corner).
The feet of the map's cut records (where the ground runs on under a face) go to the lowest point of their square.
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

C.FRONT = {0x079, 0x07C, 0x0A9, 0x091, 0x09F, 0x0A7, 0x0AF, 0x0CF, 0x328, 0x329}
C.WEST = {0x070, 0x073, 0x33A, 0x33B}
C.EAST = {0x072, 0x075, 0x33D}
C.BACK = {0x069, 0x002, 0x0BE, 0x0BF, 0x0D3, 0x0D4}
C.BACKW, C.BACKE = {0x068, 0x06B}, {0x06A, 0x06D}
C.INNER = set()
C.SW, C.SE = {0x078, 0x07B, 0x33C}, {0x07A, 0x07D}
C.CSW, C.CSE = {0x089}, {0x074}
C.DECK = set()
C.FACE = C.FRONT | C.WEST | C.EAST | C.BACKW | C.BACKE | C.SW | C.SE | C.CSW | C.CSE


class Cliffs(C.Solver):
    anchor = None
    pins = []
    read_as = []
    low = None

    def lattice(self, x, y):
        g = super().lattice(x, y)
        return g if self.low is None else [max(v, self.low) for v in g]

    def build(self):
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


def feet(path, lid):
    p = parse(path)
    g = cells(path, lid)
    n, new = 0, [bytearray(c) for c in p['cells']]
    for c in new:
        l, x, y, var, foot = struct.unpack_from('<HBBHh', c, 0)
        if l == lid:
            low = min(g.get((x, y), [0]))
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
    name = [v for i, v in enumerate(sys.argv[1:], 1) if not v.startswith('--') and sys.argv[i - 1] not in ('--out', '--keep')][1]
    C.main()
    if out:
        feet(out, layout_number(name))
