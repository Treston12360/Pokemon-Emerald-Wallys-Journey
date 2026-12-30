#!/usr/bin/env python3
"""The heights of Faraway Island's shore (layout 402): faraway_relief.py RELIEF.bin [OUT.bin] [--report]

Brennan, Change 13: "needs to be 3D" (the stairs at the wood's edge, a flat plate on a cliff), "needs fixed here" (the rocks east of
them). The generated heights had left the wood at the sea's level with the terraces standing round it like a wall, and the island's long
west and east sides flat. Worked out again as the caves are (cave_levels.py): a drawn cliff is one level, and so the wood is the island's
top, five over the sea - by the stairs, by the cliffs to the south and by the five cliffs side by side in the west alike. The pier (one
over the sea, drawn) lies on the water here and the west beach with it, as before: the whole island stands a level lower than drawn."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cave_levels as cl  # noqa: E402
import drop_relief_cuts  # noqa: E402
from splice_relief import parse  # noqa: E402

LID = 402
PIER = set(range(0x055, 0x060)) | {0x285} | set(range(0x353, 0x358)) | {0x35B, 0x35C, 0x35D}      # (stands for itself: a deck)
TILES = dict(FRONT={0x07C, 0x0A9, 0x0AF, 0x0CF}, WEST={0x073}, EAST={0x075}, SW={0x07B}, SE={0x07D}, CSW={0x089}, CSE={0x074},
             BACK=set(), BACKW=set(), BACKE=set(), INNER=set(), RISE=set(), RISEW=set(), RISEE=set(), DECK=PIER, MACHINE=set())
SEA = {0x170, 0x171, 0x172, 0x180, 0x181, 0x189, 0x190, 0x192, 0x198, 0x19A, 0x15A, 0x15B, 0x29F, 0x150, 0x151, 0x158, 0x159}
FLOORS = {(2, 33): 1, (9, 33): 2, (8, 25): 3, (12, 29): 3, (10, 22): 4, (15, 13): 5}     # a square of each: levels over the sea


class Shore(cl.Solver):
    def walked(self, x, y):
        return self.mt(x, y) in (0x071, 0x358, 0x0E1) or self.mt(x, y) in SEA or self.wood(x, y)

    def wood(self, x, y):
        m = self.mt(x, y)
        return m < 0x20 or 0x0C6 <= m <= 0x0DA and m != 0x0CF or m in (0x307, 0x30F, 0x317)


def main():
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    s = Shore(LID, a[0], TILES)
    s.ground = []
    pins = {s.v(x, y, 0): 0 for y in range(s.h) for x in range(s.w) if s.mt(x, y) in SEA}
    pins.update({s.v(x, y, 0): h for (x, y), h in FLOORS.items()})
    names = {}
    for v, h in pins.items():
        assert names.setdefault(s.find(v), h) == h, (v // 4 % s.w, v // 4 // s.w, h)
    s.run(pins)
    new = {(x, y): [0] * 25 if s.mt(x, y) in PIER else [max(0, v - 16) for v in s.lattice(x, y)] for y in range(s.h) for x in range(s.w)}
    if '--report' in sys.argv:
        for y in range(s.h):
            print('%2d ' % y + ' '.join('%7s' % ('%g' % (new[x, y][12] / 16) if min(new[x, y]) == max(new[x, y]) else '%g/%g' % (
                round(new[x, y][0] / 16, 1), round(new[x, y][24] / 16, 1))) for x in range(s.w)))
        print('off a whole level:', [(round(v, 2)) for v in s.off.values() if abs(v - round(v)) > .1])
    out = a[1] if len(a) > 1 else a[0]
    cl.write(a[0], LID, new, out)
    # the generated faces' own records (where the ground runs on under a cell) were for the old heights: a flat square stood out of a
    # cliff. The two of the wooded island's coast in the east stay.
    old = ['%d,%d' % (c[2], c[3]) for c in parse(out)['cells'] if c[0] | c[1] << 8 == LID and not (c[2] == 31 and c[3] in (31, 32))]
    if old:
        sys.argv = ['drop_relief_cuts.py', out, str(LID)] + old
        drop_relief_cuts.main()


if __name__ == '__main__':
    main()
