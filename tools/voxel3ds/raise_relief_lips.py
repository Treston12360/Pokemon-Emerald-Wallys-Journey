#!/usr/bin/env python3
"""Raise relief lips - a cell's west or east lattice column dropped 16 px or more under the column next to it, the
column beyond that level with it (the cave generator's way to end a rock's top at its east or west edge: the last
quarter of the cell a steep strip down to the floor beside). Seen from the camera that strip is a slanted band of the
rock's drawing smeared sideways - Brennan's "weird slope" / "should not be sloped" boxes (Project QA Change 12:
Meteor Falls 1F 2R, Artisan Cave B1F, Shoal Cave...). The edge column is raised to the column next to it, so the rock's
top runs to the cell's edge; the step down to the floor beside is then an upright wall, which the renderer draws
(EmitReliefStitch's west edges, voxel_mesh_builder.c, its drawing a tile per 16 px).

usage: raise_relief_lips.py RELIEF.bin OUT.bin [LAYOUT_ID ...] [--all] [--dry]
  LAYOUT_IDs: only those; --all: every layout with no cut records (caves: a layout with cut records walls its rock
  with EmitCliffWalls and is left alone)
Format (VXL4): src/platform/voxel3d/voxel_relief.c; 27-byte records (x, y, 25 heights) - 52-byte (depth) records skipped.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_relief import parse


def sb(v):
    return v - 256 if v >= 128 else v


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src, dst = args[0], args[1]
    only = {int(a) for a in args[2:]}
    dry = '--dry' in sys.argv
    if '--all' in sys.argv:
        cut = {struct.unpack_from('<H', c, 0)[0] for c in parse(src)['cells']}
        only = {lid for lid, r, d in parse(src)['rows'] if lid not in cut}
    b = bytearray(open(src, 'rb').read())
    n = struct.unpack_from('<H', b, 4)[0]
    total = 0
    for j in range(n):
        lid, cells, w, h, off = struct.unpack_from('<HHHHI', b, 8 + 14 * j)
        if lid not in only or (w & 0x4000):
            continue
        unit = 2 if h & 0x4000 else 1
        pts = 0
        for k in range(cells):
            o = off + k * 27 + 2
            g = [sb(b[o + i]) * unit for i in range(25)]
            for e, i1, i2 in ((4, 3, 2), (0, 1, 2)):
                for r in range(5):
                    drop = g[r * 5 + i1] - g[r * 5 + e]
                    if drop >= 16 and abs(g[r * 5 + i2] - g[r * 5 + i1]) <= 2:
                        if not dry:
                            b[o + r * 5 + e] = (g[r * 5 + i1] // unit) & 0xFF
                        pts += 1
        if pts:
            print('layout', lid, pts, 'points')
            total += pts
    print('total', total)
    if not dry:
        open(dst, 'wb').write(b)


if __name__ == '__main__':
    main()
