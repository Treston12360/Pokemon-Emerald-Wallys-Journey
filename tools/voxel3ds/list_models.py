#!/usr/bin/env python3
"""What models stand in a part of a map: list_models.py LAYOUT [x0 y0 x1 y1] [--faces] [--in BUILDINGS.bin]

One line a placement: its number, its model, the cell it starts at and its size in cells, how many triangles, and from where to where it
goes (the map's tiles; height last), its page and the metatile drawn under it. --faces: every plane of it, with the part of the page
its picture comes from (pixels; add the page model's own place, which is printed) and how bright it is.
LAYOUT: a number or a map's name without _Layout. (Project QA Change 14: to see what an old piece of furniture is made of before a
part of it is taken out - glb_to_game.py, "without" - or all of it replaced.)
"""
import json
import os
import struct
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from splice_buildings import parse, u16  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))


def number(name):
    if name.isdigit():
        return int(name)
    for i, l in enumerate(json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']):
        if l and l['name'].replace('_Layout', '') == name:
            return i + 1
    raise SystemExit('no layout ' + name)


def main():
    a = sys.argv[1:]
    path = os.path.join(ROOT, 'pc_data/voxel/buildings.bin')
    if '--in' in a:
        path = a[a.index('--in') + 1]
        del a[a.index('--in'):a.index('--in') + 2]
    faces = '--faces' in a
    a = [v for v in a if v != '--faces']
    lid = number(a[0])
    x0, y0, x1, y1 = map(int, a[1:5]) if len(a) >= 5 else (0, 0, 999, 999)
    f = parse(path)
    conds = defaultdict(list)
    for c in f['conds']:
        conds[u16(c, 0)].append(bytes(c[2:]).hex())
    for i, p in enumerate(f['places']):
        if u16(p, 0) != lid:
            continue
        pm = f['pms'][u16(p, 2)]
        k, page = u16(pm, 0), u16(pm, 2)
        ox, oy = struct.unpack_from('<hh', pm, 4)
        w, h, _, first, n, at = struct.unpack('<BBHIII', bytes(f['models'][k]))
        n &= 0x7FFFFFFF
        x, y = u16(p, 4), u16(p, 6)
        if x > x1 or y > y1 or x + w - 1 < x0 or y + h - 1 < y0:
            continue
        V = np.array([struct.unpack('<6f', bytes(v)) for v in f['verts'][first:first + n]]).reshape(-1, 3, 6)
        lo, hi = V.reshape(-1, 6).min(0), V.reshape(-1, 6).max(0)
        print('#%d model %d at %d,%d size %dx%d, %d triangles: x %.2f..%.2f z %.2f..%.2f h %.2f..%.2f  page %d (%d,%d) ground %03X patches %d%s'
              % (i, k, x, y, w, h, len(V), x + lo[0], x + hi[0], y + lo[2], y + hi[2], lo[1], hi[1], page, ox, oy, u16(p, 8),
                 u16(p, 10) // 6, '  when ' + ','.join(conds[i]) if i in conds else ''))
        if not faces:
            continue
        D = defaultdict(list)
        for t in V:
            nn = np.cross(t[1, :3] - t[0, :3], t[2, :3] - t[0, :3])
            ar = np.linalg.norm(nn)
            nn = nn / max(ar, 1e-9)
            D[tuple(np.round(nn, 2) + 0.0) + (round(float(nn @ (t[0, :3] + [x, 0, y])), 2) + 0.0,)].append(t)
        for q, ts in sorted(D.items(), key=lambda v: (v[0][1] < .5, v[0][2] < .5, v[0])):
            T = np.array(ts).reshape(-1, 6)
            print('    looks (%.2f %.2f %.2f) %3d: x %.3f..%.3f z %.3f..%.3f h %.3f..%.3f  picture %.1f..%.1f, %.1f..%.1f  light %s'
                  % (*q[:3], len(ts), x + T[:, 0].min(), x + T[:, 0].max(), y + T[:, 2].min(), y + T[:, 2].max(), T[:, 1].min(), T[:, 1].max(),
                     T[:, 3].min(), T[:, 3].max(), T[:, 4].min(), T[:, 4].max(), sorted({round(float(v), 2) for v in T[:, 5]})))


if __name__ == '__main__':
    main()
