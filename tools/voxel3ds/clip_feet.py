#!/usr/bin/env python3
"""clip_feet.py BUILDINGS.bin LAYOUT... [--list]: fences whose foot sticks out of a cliff's edge.

The donor sinks its fences and posts a pixel into the ground. One that stands along the edge of a cliff has its front in the very plane of
the rock's face under it: the sunk pixel lay in the rock's first row, dark teeth that came and went as you walked (Project QA Change 14,
Route 121). For every model that has a placement with such a face - upright, on the line between two squares, the ground beyond it at least
a quarter of a level lower (relief.bin) - the sunk feet (0 to 1 pixel deep) come up to 1/256 of a square; its picture is cut, not
squeezed. Run again after taking models from the donor (a second run finds nothing). LAYOUT: the maps to do (numbers); houses on
a ledge have the same pixel, a straight line of their base there, which shows nothing - only fences need it: 37 (Route 121), 6 (Lilycove).
"""
import os
import struct
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from splice_buildings import parse, u16  # noqa: E402
from relief_at import cells  # noqa: E402

RELIEF = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'pc_data/voxel/relief.bin')
SINK = 1 / 256.0


def edge(c, x, y, side):
    """the middle height (pixels) of cell (x, y)'s edge on `side`: 'S' its south edge, 'N' north, 'W' west, 'E' east; 0 without relief"""
    g = c.get((x, y))
    if g is None:
        return 0.0
    i = {'S': range(20, 25), 'N': range(0, 5), 'W': range(0, 25, 5), 'E': range(4, 25, 5)}[side]
    return sum(g[k] for k in i) / 5.0


def main():
    path, only = sys.argv[1], {int(v) for v in sys.argv[2:] if v != '--list'}
    f = parse(path)
    raw = bytearray(f['raw'])
    start = f['vert_end'] - 24 * len(f['verts'])
    tris = {}
    for k, m in enumerate(f['models']):
        _, _, _, first, n, _ = struct.unpack('<BBHIII', bytes(m))
        n &= 0x7FFFFFFF
        t = []
        for a in range(first, first + n, 3):
            v = np.array([struct.unpack('<6f', bytes(f['verts'][a + j])) for j in range(3)])
            nn = np.cross(v[1, :3] - v[0, :3], v[2, :3] - v[0, :3])
            if v[:, 1].min() > -0.0626 - 1e-3 and v[:, 1].min() < -SINK - 1e-4 and v[:, 1].max() > 0.05 and abs(nn[1]) < 1e-6:
                t.append((a, v, nn))
        if t:
            tris[k] = t
    relief, hit, where = {}, set(), defaultdict(list)
    for p in f['places']:
        layout, pm, x, y = (u16(p, o) for o in (0, 2, 4, 6))
        k = u16(f['pms'][pm], 0)
        if layout not in only or k not in tris or k in hit:
            continue
        if layout not in relief:
            relief[layout] = cells(RELIEF, layout)
        c = relief[layout]
        for a, v, nn in tris[k]:
            ax = 2 if abs(nn[2]) > abs(nn[0]) else 0
            if np.ptp(v[:, ax]) > 1e-4:
                continue
            q = v[0, ax] + (y if ax == 2 else x)
            if abs(q - round(q)) > 2e-3:
                continue
            q, o = int(round(q)), int(np.floor(v[:, 2 - ax].mean() + (x if ax == 2 else y)))
            here, there = (edge(c, o, q - 1, 'S'), edge(c, o, q, 'N')) if ax == 2 else (edge(c, q - 1, o, 'E'), edge(c, q, o, 'W'))
            if abs(here - there) >= 4 or (ax == 2 and c.get((o, q)) and edge(c, o, q, 'N') - edge(c, o, q, 'S') >= 12):
                hit.add(k)
                where[k].append((layout, x, y))
                break
    n = 0
    for k in sorted(hit):
        for a, v, nn in tris[k]:
            e1, e2 = v[1, :3] - v[0, :3], v[2, :3] - v[0, :3]
            m = np.array([e1, e2]).T
            for j in range(3):
                if v[j, 1] >= -SINK - 1e-4:
                    continue
                q = v[j, :3].copy()
                q[1] = -SINK
                st = np.linalg.lstsq(m, q - v[0, :3], rcond=None)[0]
                uv = v[0, 3:5] + st[0] * (v[1, 3:5] - v[0, 3:5]) + st[1] * (v[2, 3:5] - v[0, 3:5])
                struct.pack_into('<f', raw, start + 24 * (a + j) + 4, q[1])
                struct.pack_into('<2f', raw, start + 24 * (a + j) + 12, *uv)
                n += 1
    print('%d models with sunk feet at a cliff\'s edge, %d corners' % (len(hit), n))
    if '--list' in sys.argv:
        for k in sorted(hit):
            print(' model', k, where[k])
    elif n:
        open(path, 'wb').write(raw)


if __name__ == '__main__':
    main()
