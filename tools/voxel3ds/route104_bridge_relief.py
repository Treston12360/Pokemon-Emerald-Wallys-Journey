#!/usr/bin/env python3
"""Route 104's plank bridge over the pond, raised with a ramp at each end (relief.bin, in place).

Project QA (Brennan 2026-12-12, Route104_00: "this bridge needs to be 3D"; Route104_02: "needs to be 3D, raise it
and makle both the entrance/exit leaned upwards so you can walk up it like a ramp"). The bridge (layout 20) was drawn
flat at the pond's level. Its cells: the west leg x24-25 rows 9-17, the crossing x26-29 rows 15-17, the east leg x30-31
rows 15-21. They stand DECK px up; the north end's rows 9-10 rise from the bank (0 at its north edge) to the deck, and the
east leg's last rows 20-21 come down to the bank (0 at its south edge). Walkers stand on the relief, so they walk up.

Project QA Change 14 (Brennan 2026-12-18: "the bridge needs to be hovering over the water, no water cells should be up
with the bridge, try making the bridge hover and ramps on either end and make it look like a bridge with like rope and
posts"): the bridge itself is built board by board, with posts and ropes, by the game (voxel_mesh_builder.c
EmitPlankBridgeCell, EmitBridgeRopes); this file only says how high it stands.

usage: route104_bridge_relief.py RELIEF.bin [DECK_PX]
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT = 20


def run(*a):
    subprocess.check_call([sys.executable, os.path.join(HERE, a[0])] + [str(v) for v in a[1:]])


def ramp(a, b):
    """a square from a px at its north edge to b px at its south, level across (whole pixels, even)"""
    return ','.join(str(int(round((a + (b - a) * r / 4.0) / 2.0)) * 2) for r in range(5) for _ in range(5))


def main():
    path = sys.argv[1]
    deck = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    half = deck // 2
    for x0, x1, y0, y1 in ((24, 25, 9, 17), (26, 29, 15, 17), (30, 31, 15, 21)):
        run('add_relief_cells.py', path, LAYOUT, deck, x0, x1, y0, y1)
        for y in range(y0, y1 + 1):         # (squares that were there already keep their height above: set)
            for x in range(x0, x1 + 1):
                run('set_relief_cell.py', path, LAYOUT, '%d,%d' % (x, y), ramp(deck, deck))
    # two rows of ramp at each end, up from the bank and down to it
    for x in (24, 25):
        run('set_relief_cell.py', path, LAYOUT, '%d,9' % x, ramp(0, half))
        run('set_relief_cell.py', path, LAYOUT, '%d,10' % x, ramp(half, deck))
    for x in (30, 31):
        run('set_relief_cell.py', path, LAYOUT, '%d,20' % x, ramp(deck, half))
        run('set_relief_cell.py', path, LAYOUT, '%d,21' % x, ramp(half, 0))
    for x0, x1, y0, y1 in ((24, 25, 9, 17), (26, 29, 15, 17), (30, 31, 15, 21)):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                run('set_relief_cut.py', path, LAYOUT, '%d,%d' % (x, y), 'none', 0, 'none', 'none', 0)
    # the row south of the bridge's middle, its shadow drawn on the water: water, level
    for x in range(24, 30):
        run('set_relief_cell.py', path, LAYOUT, '%d,17' % x, ramp(0, 0))


if __name__ == '__main__':
    main()
