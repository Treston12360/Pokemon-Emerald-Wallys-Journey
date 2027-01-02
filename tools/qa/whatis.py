#!/usr/bin/env python3
"""What is drawn at a pixel of a test picture: whatis.py RUN/shots/NAME px,py [px,py ...] [-n HITS] [--box x0,y0,x1,y1]

For each pixel (of the picture as saved) the faces along the camera's line, nearest first: the map and its cell, the
height, the metatile there, which mesh it is in (terrain page 0-3, trees, models, belt = the land past the maps' edges),
the texture place, and the face's three corners (x, height, row) in the map's cells. --box samples a grid of pixels in the box and counts
the nearest faces' maps, cells and meshes instead (what a red box is about). Needs the run's dump/ (run3d.sh:
WJPC_DUMP_TERRAIN_ALL) and the picture's .mvp, .mvp.origins and .belt; the trees past the maps' edges with
WJPC_DUMP_BELT_TREES=trees.bin."""
import glob
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def maps():
    g = json.load(open(os.path.join(ROOT, 'data/maps/map_groups.json')))
    lay = {l['id']: l for l in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'] if 'id' in l}
    out = {}
    for i, gn in enumerate(g['group_order']):
        for n, m in enumerate(g[gn]):
            out['%d_%d' % (i, n)] = (m, lay)
    return out


_maps, _grid = None, {}


def info(key):
    global _maps
    if _maps is None:
        _maps = maps()
    if key not in _grid:
        name, lay = _maps[key]
        L = lay[json.load(open(os.path.join(ROOT, 'data/maps', name, 'map.json')))['layout']]
        d = open(os.path.join(ROOT, L['blockdata_filepath']), 'rb').read()
        _grid[key] = (name, L['width'], L['height'], np.frombuffer(d, '<u2').reshape(L['height'], L['width']))
    return _grid[key]


class Shot:
    def __init__(self, base):
        from PIL import Image
        self.W, self.H = Image.open(base + '.png').size
        M = np.array(struct.unpack('<20f', open(base + '.mvp', 'rb').read(80))[:16]).reshape(4, 4).T
        self.M, self.inv = M, np.linalg.inv(M)
        run = os.path.dirname(os.path.dirname(os.path.abspath(base)))
        self.src = []
        for line in open(base + '.mvp.origins'):
            f = line.split()
            if len(f) < 4:
                continue
            key, ox, oz = '%s_%s' % (f[0], f[1]), float(f[2]), float(f[3])
            for p in sorted(glob.glob('%s/dump/%s.*' % (run, key))):
                kind = p.rsplit('.', 1)[1]
                if kind == 'origin':
                    continue
                self.add(p, key, kind, ox, oz)
        if os.path.exists(base + '.belt'):
            self.add(base + '.belt', 'belt', 'belt', 0.0, 0.0)
        if os.path.exists(base + '.trees'):  # (a run with WJPC_DUMP_BELT_TREES=trees.bin: count + vertices, each assembly)
            d = open(base + '.trees', 'rb').read()
            at, last = 0, b''
            while at + 4 <= len(d):
                n = struct.unpack_from('<I', d, at)[0]
                last = d[at + 4:at + 4 + 24 * n]
                at += 4 + 24 * n
            self.add(np.frombuffer(last, np.float32), 'belt', 'belttrees', 0.0, 0.0)
        self.origin = {}
        for line in open(base + '.mvp.origins'):
            f = line.split()
            if len(f) >= 4:
                self.origin['%s_%s' % (f[0], f[1])] = (int(f[2]), int(f[3]))

    def add(self, path, key, kind, ox, oz):
        t = path if isinstance(path, np.ndarray) else np.fromfile(path, np.float32)
        t = t[:len(t) // 18 * 18].reshape(-1, 3, 6)
        if len(t) == 0:
            return
        P = t[:, :, :3].astype(np.float64).copy()
        P[:, :, 0] += ox
        P[:, :, 2] += oz
        self.src.append((key, kind, P, t))

    def ray(self, px, py):
        nx, ny = px / self.W * 2 - 1, 1 - py / self.H * 2
        ny = py / self.H * 2 - 1
        a = self.inv @ [nx, ny, -1, 1]
        b = self.inv @ [nx, ny, 1, 1]
        a, b = a[:3] / a[3], b[:3] / b[3]
        return a, b - a

    def hits(self, px, py, n=4):
        a, d = self.ray(px, py)
        res = []
        for key, kind, P, t in self.src:
            e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]
            h = np.cross(d, e2)
            det = (e1 * h).sum(1)
            ok = np.abs(det) > 1e-12
            iv = np.where(ok, 1 / np.where(ok, det, 1), 0)
            s = a - P[:, 0]
            u = (s * h).sum(1) * iv
            q = np.cross(s, e1)
            v = (q * d).sum(1) * iv
            tt = (q * e2).sum(1) * iv
            for i in np.where(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 0))[0]:
                w = 1 - u[i] - v[i]
                uv = w * t[i, 0, 3:5] + u[i] * t[i, 1, 3:5] + v[i] * t[i, 2, 3:5]
                res.append((tt[i], key, kind, int(i), a + d * tt[i], uv, P[i], float(t[i, 0, 5])))
        res.sort(key=lambda r: r[0])
        return res[:n]

    def where(self, p):
        """The map and cell a world point belongs to: ground h tiles high stands h tiles further south (z - h)."""
        z = p[2] - p[1]
        for key, (ox, oz) in self.origin.items():
            name, w, h, g = info(key)
            cx, cz = int(np.floor(p[0] - ox)), int(np.floor(z - oz))
            if 0 <= cx < w and 0 <= cz < h:
                return '%s (%d,%d) mt %03X' % (name, cx, cz, g[cz, cx] & 0x3FF)
        ox, oz = next(iter(self.origin.values()))
        key = next(iter(self.origin))
        return 'past %s (%d,%d)' % (info(key)[0], int(np.floor(p[0] - ox)), int(np.floor(z - oz)))


def main():
    a = sys.argv[1:]
    n = 4
    if '-n' in a:
        k = a.index('-n')
        n = int(a[k + 1])
        del a[k:k + 2]
    box = None
    if '--box' in a:
        k = a.index('--box')
        box = [float(v) for v in a[k + 1].split(',')]
        del a[k:k + 2]
    s = Shot(a[0][:-4] if a[0].endswith('.png') else a[0])
    if box:
        from collections import Counter
        c = Counter()
        x0, y0, x1, y1 = box
        if max(box) <= 1.0:
            x0, x1, y0, y1 = x0 * s.W, (x0 + x1) * s.W, y0 * s.H, (y0 + y1) * s.H
        for i in range(12):
            for j in range(8):
                r = s.hits(x0 + (x1 - x0) * (i + .5) / 12, y0 + (y1 - y0) * (j + .5) / 8, 1)
                if r:
                    _, key, kind, i2, p, uv, P, sh = r[0]
                    c[(kind, s.where(p), 'h %.1f' % p[1])] += 1
                else:
                    c[('nothing', '', '')] += 1
        for k2, v in c.most_common(40):
            print(v, *k2)
        return
    for q in a[1:]:
        px, py = (float(v) for v in q.split(','))
        print('pixel %g,%g' % (px, py))
        rs = s.hits(px, py, n)
        if not rs:
            print('   nothing drawn there')
        for tt, key, kind, i, p, uv, P, sh in rs:
            ox, oz = s.origin.get(key, next(iter(s.origin.values())))
            c = ' '.join('(%.2f,%.2f,%.2f)' % (v[0] - ox, v[1], v[2] - v[1] - oz) for v in P)
            print('   %-7s %-7s #%d  %s  at (%.2f, h %.2f, %.2f)  uv %.3f %.3f shade %.2f  tri %s'
                  % (key, kind, i, s.where(p), p[0] - ox, p[1], p[2] - p[1] - oz, uv[0], uv[1], sh, c))


if __name__ == '__main__':
    main()
