#!/usr/bin/env python3
"""Route 114's plank bridge over the river, raised with a ramp at each end (relief.bin, in place).

Project QA Change 13 (Brennan, Change 12 Route114_02 #1: "try making the bridge 3D by raising it and a ramp"), as
Route 104's (route104_bridge_relief.py). The bridge (layout 30) runs north-south, x19-22, rows 21-33, drawn flat at
the river's level (the layout's relief all 32 px there). Its rows 22-32 stand DECK px over that; row 21 rises from
the bank (32 at its north edge) to the deck, row 33 comes down to the bank (32 at its south edge). Its sides are the
deck's own planks (0x293). Walkers stand on the relief, so they walk up.

usage: route114_bridge_relief.py RELIEF.bin [DECK_PX]
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUT = 30
BASE = 32


def run(*a):
    subprocess.check_call([sys.executable, os.path.join(HERE, a[0])] + [str(v) for v in a[1:]])


def main():
    path = sys.argv[1]
    deck = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    flat = ','.join(str(BASE + deck) for _ in range(25))
    up = ','.join(str(BASE + deck * r // 4 // 2 * 2) for r in range(5) for _ in range(5))
    down = ','.join(str(BASE + deck * (4 - r) // 4 // 2 * 2) for r in range(5) for _ in range(5))
    for x in range(19, 23):
        run('set_relief_cell.py', path, LAYOUT, '%d,21' % x, up)
        for y in range(22, 33):
            run('set_relief_cell.py', path, LAYOUT, '%d,%d' % (x, y), flat)
        run('set_relief_cell.py', path, LAYOUT, '%d,33' % x, down)
        for y in range(21, 34):
            run('set_relief_cut.py', path, LAYOUT, '%d,%d' % (x, y), 'none', 0, 'none', '0x293', 0)


if __name__ == '__main__':
    main()
