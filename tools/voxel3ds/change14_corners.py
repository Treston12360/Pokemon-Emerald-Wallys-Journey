#!/usr/bin/env python3
"""Project QA Change 14, the last look over the review's own pictures (2026-12-30): squares whose heights the generators had
folded wrongly at a corner, set by hand in one go. In place; running it again changes nothing.

usage: change14_corners.py RELIEF.bin

- Meteor Falls 1F (125): where two cliff faces meet, the square between them was one leaning plane - shards of floor and dark
  triangles stuck out beside the stairs and by the crystals. A corner that stands out is the lower of its two faces, a corner
  that lies in is the higher one. The face under the way out (rows 24 to 28) in one line.
- Magma Hideout 4F (341): the lava pool's corners lay 1 to 8 px askew under the lava's own drawing (dark streaks on it).
- Mt. Pyre's summit (303): the ground run on behind its north edge was a square of the wrong tile set (cyan specks).
- Route 119 (35), the south log bridge: the river and the banks go on under the deck.
- Route 120 (36), the two ledges by the long grass (Fortree's 203 to 20C): their tops went up and down by 2 px from point to
  point, blocks of dark grass behind them. A level lip with an upright back and upright ends.
- Route 118 (34), the ledge by the shore in the map's last row: it ended in a step 6 px tall, a stub of ledge over the one that
  goes on past the edge.
- Route 111 (27, 392), the ledge before Trainer Hill: its rounded east end was a slope to the south with a step in it, a bent pale
  square beside the way in. It falls away to the east now, and its lower square to the east and the south, as Route 105's.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1]


def run(tool, *a):
    r = subprocess.run([sys.executable, os.path.join(HERE, tool), P] + [str(v) for v in a], capture_output=True, text=True)
    if r.returncode:
        sys.exit('%s %s: %s' % (tool, a, r.stderr.strip().split('\n')[-1]))


def cell(layout, x, y, f):
    """f(row, column) of the 5 x 5 points, px; kept even, as the file's unit is 2 px on some maps"""
    run('set_relief_cell.py', layout, '%d,%d' % (x, y), ','.join(str(2 * int(round(f(r, c) / 2.0))) for r in range(5) for c in range(5)))


def rows(layout, x, y, v):
    run('set_relief_cell.py', layout, '%d,%d' % (x, y), ','.join(map(str, v)))


def cut(layout, x, y, foot, ground, wall, sides):
    run('set_relief_cut.py', layout, '%d,%d' % (x, y), 'none', foot, ground, wall, sides)


def flat(h):
    return lambda r, c: h


def south(hi):
    return lambda r, c: hi - 4 * r


def east(hi):
    return lambda r, c: hi - 4 * c


def west(lo):
    return lambda r, c: lo + 4 * c


# --- Meteor Falls 1F
M = 125
in_se = lambda hi: (lambda r, c: max(hi - 4 * r, hi - 4 * c))        # noqa: E731  faces south and east meet, the corner lies in
out_se = lambda hi: (lambda r, c: min(hi - 4 * r, hi - 4 * c))       # noqa: E731  ... stands out
in_sw = lambda hi: (lambda r, c: max(hi - 4 * r, hi - 16 + 4 * c))   # noqa: E731
out_sw = lambda hi: (lambda r, c: min(hi - 4 * r, hi - 16 + 4 * c))  # noqa: E731
cell(M, 1, 17, flat(16))
cell(M, 1, 18, in_se(16))
cut(M, 1, 18, 0, '0x201', '0x244', '0x04FF')
cell(M, 23, 20, in_sw(16))
cell(M, 22, 20, out_sw(16))
cell(M, 24, 22, out_sw(32))
cell(M, 23, 23, out_sw(16))
for y in (19, 20, 21):
    cell(M, 24, y, west(16))
cell(M, 23, 22, west(0))
cell(M, 24, 23, south(16))
for y in range(24, 29):
    for x in (23, 24):
        cell(M, x, y, south(-16 * (y - 24)))
cut(M, 2, 23, 0, 'none', '0x244', '0x04FF')
cell(M, 1, 28, flat(-32))
cell(M, 1, 29, in_se(-32))
cut(M, 1, 29, -48, '0x229', '0x244', '0x04FF')
cell(M, 1, 30, east(-32))
cell(M, 1, 31, out_se(-32))
cut(M, 1, 31, -48, '0x229', '0x244', '0x04FF')
cell(M, 2, 30, flat(-48))
cell(M, 2, 31, in_se(-48))
cut(M, 2, 31, -64, '0x229', '0x244', '0x04FF')
cell(M, 3, 31, south(-48))
cut(M, 3, 31, -64, '0x229', '0x244', '0x04FF')
cell(M, 1, 32, south(-48))
cell(M, 2, 32, out_se(-48))
cell(M, 3, 32, flat(-64))
cell(M, 1, 33, in_se(-64))
cut(M, 1, 33, -80, '0x229', '0x244', '0x04FF')
cell(M, 2, 33, south(-64))
cell(M, 3, 33, south(-64))
for y in range(34, 39):
    cell(M, 1, y, east(-64))
cut(M, 1, 34, -80, 'none', '0x244', '0x04FF')
cell(M, 1, 39, out_se(-64))
cell(M, 2, 34, flat(-80))
cut(M, 2, 34, -86, '0x229', '0x244', '0x04FF')
cell(M, 2, 35, lambda r, c: -80 - 2 * r * c / 4.0)
cell(M, 2, 36, lambda r, c: -80 - 2 * c)
cell(M, 2, 37, lambda r, c: -80 + (-8 - 2 * r) * c / 4.0)
cell(M, 2, 38, east(-80))
cell(M, 2, 39, east(-80))

# --- Magma Hideout 4F
for y in (17, 18, 19):
    cell(341, 21, y, flat(0))
rows(341, 11, 16, [8, 6, 4, 2, 0, 7, 5, 4, 2, 0, 6, 5, 3, 2, 0, 5, 4, 3, 1, 0, 4, 3, 2, 1, 0])
rows(341, 11, 17, [4, 3, 2, 1, 0, 3, 2, 2, 1, 0, 2, 2, 1, 1, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0])
rows(341, 10, 16, [16, 14, 12, 10, 8, 16, 14, 12, 9, 7, 16, 14, 11, 9, 6, 16, 13, 11, 8, 5, 16, 13, 10, 7, 4])
rows(341, 10, 17, [16, 13, 10, 7, 4, 16, 13, 10, 6, 3, 16, 13, 9, 6, 2, 16, 12, 9, 5, 1, 16, 12, 8, 4, 0])

# --- Mt. Pyre's summit
cut(303, 29, 1, 0, 'none', '0x079', '0x00FF')
cut(303, 30, 2, 0, 'none', 'none', '0x00FF')
for x, y in ((29, 2), (29, 3), (30, 3)):
    cut(303, x, y, 0, '0x071', 'none', '0x00FF')

# --- Route 119, the south log bridge (VOXEL_RELIEF_GOES_ON_SOUTH where a bank slopes on south of the deck)
for x in (21, 22, 23):
    for y in (84, 85):
        run('set_relief_cut_ground.py', 35, '%d,%d' % (x, y), '0x206')
cut(35, 7, 85, 32, '0x075', '0x07C', '0x44FF')
cut(35, 9, 85, 16, '0x072', '0x07C', '0x44FF')
cut(35, 20, 84, 0, '0x206', 'none', '0x0200')
cut(35, 24, 84, 0, '0x206', 'none', '0x0200')
cut(35, 20, 85, 0, '0x206', '0x07C', '0x44FF')
cut(35, 24, 85, 0, '0x206', '0x07C', '0x44FF')
cut(35, 32, 85, 16, '0x070', '0x07C', '0x44FF')
cut(35, 33, 85, 16, '0x071', '0x07C', '0x44FF')

# --- Route 120, the two ledges by the long grass
p = [54, 54, 54, 52, 48]
cell(36, 22, 59, lambda r, c: p[r])
cell(36, 23, 59, lambda r, c: p[r])
cell(36, 21, 59, lambda r, c: max(p[r], p[c]))
for y in (60, 61, 62):
    cell(36, 21, y, lambda r, c: p[c])
cell(36, 21, 63, lambda r, c: min(p[r], p[c]))
cell(36, 20, 63, lambda r, c: p[r])
for y in (59, 60, 61, 62):
    cut(36, 21, y, 48, 'none', '0x07C', '0x00FF')
cell(36, 34, 61, lambda r, c: p[r])
cell(36, 38, 61, lambda r, c: p[r])
for x in (35, 36, 37):
    cell(36, x, 61, lambda r, c: p[r])
# --- Route 118, the ledge by the shore in the last row: the ledge past the edge lies level, so this one comes down to it
rows(34, 57, 19, [6, 6, 6, 6, 0, 0, 4, 6, 4, 0, 0, 4, 6, 4, 0, 0, 2, 4, 2, 0, 0, 0, 0, 0, 0])

# --- Route 111 (and 392, without the Mirage Tower), the ledge before Trainer Hill: its rounded east end
for m in (27, 392):
    cell(m, 34, 111, east(32))
    cell(m, 34, 112, lambda r, c: min(south(32)(r, c), east(32)(r, c)))
print('done')
