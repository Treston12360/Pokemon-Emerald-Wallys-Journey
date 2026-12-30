#!/usr/bin/env python3
"""The ridge east of the lava in the Magma Hideout's 4F (layout 341, x 22-30, rows 15-22): magma_ridge_relief.py RELIEF.bin [OUT.bin]

Run after cave_levels.py on that map. The drawing contradicts itself there: four cliffs up from the lava, three down on the other side,
and the ground south of it, one cliff over the floor everywhere else, runs onto its top without a step. The least squares left it in
jagged shreds. Laid by hand: its top three levels up at the north end, falling evenly to the ground in the south; on its west side the
four cliffs share the height, on its east side the three, each where it is drawn (a row each of STEPS: how far up the top's height the
rock stands at the squares' edges x 22 to 31). Session of 2026-12-30 (Project QA Change 14)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cave_levels import NW_, NE_, SE_, SW_, Solver, write  # noqa: E402

TOP = {15: 48, 16: 48, 17: 48, 18: 44, 19: 40, 20: 36, 21: 31, 22: 27, 23: 23}      # the top's height (px) at each row's north edge
W = [0, .25, .5, .75]                                                              # x 22, 23, 24, 25
STEPS = {15: W + [.75, .75, .33, 0, 0, 0], 16: W + [1, .67, .33, .33, 0, 0], 17: W + [1, .67, .67, .33, 0, 0],
         18: W + [1, 1, .67, .33, 0, 0], 19: W + [1, 1, .67, .33, 0, 0], 20: W + [1, 1, .67, .33, .33, 0],
         21: W + [1, 1, .67, .67, .33, 0], 22: [1] * 7 + [.67, .33, 0]}


def main():
    path = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else path
    s = Solver(341, path)
    s.run()
    for y, row in STEPS.items():
        for x in range(22, 31):
            for k, dx, south in ((NW_, 0, 0), (NE_, 1, 0), (SW_, 0, 1), (SE_, 1, 1)):
                f = row[x - 22 + dx]
                s.X[s.find(s.v(x, y, k))] = f * TOP[y + south] / 16.0
    new = {(x, y): s.lattice(x, y) for y in [14] + list(STEPS) for x in range(22, 31)}      # (row 14: it shares row 15's edge)
    write(path, 341, new, out)
    print('%d squares -> %s' % (len(new), out))


if __name__ == '__main__':
    main()
