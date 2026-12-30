#!/usr/bin/env python3
"""List the cut records of a map (relief.bin): list_relief_cuts.py LAYOUT [x0 y0 x1 y1] [--file RELIEF.bin]

Per cell: its metatile, the cut variant (its own drawing cut out; '-' whole), foot (px: where the ground runs on under it),
the ground and wall metatiles and the sides bits (voxel_relief.h). LAYOUT: name without _Layout, or its number."""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from relief_at import layout_number, metatiles, ROOT  # noqa: E402
from splice_relief import parse  # noqa: E402

a = sys.argv[1:]
path = os.path.join(ROOT, 'pc_data/voxel/relief.bin')
if '--file' in a:
    i = a.index('--file')
    path = a[i + 1]
    del a[i:i + 2]
lid = layout_number(a[0])
w, h, m = metatiles(lid)
x0, y0, x1, y1 = (int(v) for v in a[1:5]) if len(a) > 4 else (0, 0, w - 1, h - 1)
n = lambda v: '-' if v >= 0xFFFE else '%03X' % v
for c in parse(path)['cells']:
    l, x, y, var, foot, ground, wall, sides = struct.unpack_from('<HBBHhHHH', c, 0)
    if l == lid and x0 <= x <= x1 and y0 <= y <= y1:
        print('%3d,%-3d mt %03X  variant %5s foot %4d ground %s wall %s sides %04X' % (
            x, y, m[y * w + x], '-' if var == 0xFFFF else var, foot, n(ground), n(wall), sides))
