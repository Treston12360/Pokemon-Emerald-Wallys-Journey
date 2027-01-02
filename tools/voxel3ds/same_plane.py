#!/usr/bin/env python3
"""same_plane.py [BUILDINGS.bin] [--layout N[,N]] [--min POINTS]: faces of two different models that lie in one plane, over each other.

Which of the two a pixel shows is chance and changes with every step of the camera: a dark polygon on a post's side (the end of the
wall that runs into it), dashes, stripes. Project QA Change 14, found on the Aqua Hideout's lower floor. Points every 1/8 tile are
compared; a pair counts where the two pictures differ there. Two pieces standing side by side (one's end on the other's) do not. Faces to the north are left out (nobody sees them), and so are pairs of which
one is drawn only while the other is not (the same square with "when" records). Prints, a layout: the plane, both models with
their placements' squares, the box they share and how many points differ.
"""
import json
import os
import struct
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from splice_buildings import parse, u16  # noqa: E402

STEP = 8


def page_texels(f, p):
    w, h = u16(f['pages'][p], 0), u16(f['pages'][p], 2) & 0x7FFF
    t = np.frombuffer(bytes(f['texels'][p])[:w * h * 2], '<u2')
    ys, xs = np.mgrid[0:h, 0:w]
    i = ((ys // 8) * (w // 8) + xs // 8) * 64 + ((xs & 1) | ((ys & 1) << 1) | ((xs & 2) << 1) | ((ys & 2) << 2) | ((xs & 4) << 2) | ((ys & 4) << 3))
    return t[i]


def points(t, ax):
    """grid points inside the triangle t (3 x 6, world), with their u and v"""
    a, b = [c for c in range(3) if c != ax]
    p = t[:, [a, b]].astype(np.float64)
    d = (p[1, 1] - p[2, 1]) * (p[0, 0] - p[2, 0]) + (p[2, 0] - p[1, 0]) * (p[0, 1] - p[2, 1])
    if abs(d) < 1e-9:
        return
    lo, hi = np.floor(p.min(0) * STEP).astype(int), np.ceil(p.max(0) * STEP).astype(int)
    for i in range(lo[0], hi[0]):
        for j in range(lo[1], hi[1]):
            x, y = (i + 0.5) / STEP, (j + 0.5) / STEP
            l1 = ((p[1, 1] - p[2, 1]) * (x - p[2, 0]) + (p[2, 0] - p[1, 0]) * (y - p[2, 1])) / d
            l2 = ((p[2, 1] - p[0, 1]) * (x - p[2, 0]) + (p[0, 0] - p[2, 0]) * (y - p[2, 1])) / d
            l3 = 1 - l1 - l2
            if min(l1, l2, l3) < -1e-6:
                continue
            yield (i, j), l1 * t[0, 3] + l2 * t[1, 3] + l3 * t[2, 3], l1 * t[0, 4] + l2 * t[1, 4] + l3 * t[2, 4]


def main():
    a = sys.argv[1:]
    only, least = None, 3
    if '--layout' in a:
        i = a.index('--layout')
        only = {int(v) for v in a[i + 1].split(',')}
        del a[i:i + 2]
    if '--min' in a:
        i = a.index('--min')
        least = int(a[i + 1])
        del a[i:i + 2]
    f = parse(a[0] if a else ROOT + '/pc_data/voxel/buildings.bin')
    names = [(l or {}).get('name', '?').replace('_Layout', '') for l in json.load(open(ROOT + '/data/layouts/layouts.json'))['layouts']]
    conds = defaultdict(set)
    for c in f['conds']:
        conds[u16(c, 0)].add(bytes(c[2:]))
    V = np.array([struct.unpack('<6f', bytes(v)) for v in f['verts']], np.float32).reshape(-1, 6)
    per = defaultdict(list)
    for i, p in enumerate(f['places']):
        per[u16(p, 0)].append(i)
    tex, total = {}, 0
    for lid, pl in sorted(per.items()):
        if only and lid not in only:
            continue
        planes = defaultdict(list)
        for i in pl:
            q = f['places'][i]
            pm = f['pms'][u16(q, 2)]
            k, page = u16(pm, 0), u16(pm, 2)
            off = struct.unpack_from('<hh', pm, 4)
            first, n = struct.unpack('<BBHIII', bytes(f['models'][k]))[3:5]
            n &= 0x7FFFFFFF
            T = V[first:first + n].reshape(-1, 3, 6).copy()
            T[:, :, 0] += u16(q, 4)
            T[:, :, 2] += u16(q, 6)
            for t in T:
                for ax in range(3):
                    if np.ptp(t[:, ax]) < 1e-4:
                        break
                else:
                    continue
                if ax == 2 and abs(t[0, 5] - 0.66) < 0.02:
                    continue
                planes[(ax, int(round(float(t[0, ax]) * 256)))].append((i, k, page, off, t))
        for (ax, c), fs in sorted(planes.items()):
            if len({g[0] for g in fs}) < 2:
                continue
            seen = defaultdict(dict)
            for i, k, page, off, t in fs:
                for at, u, v in points(t, ax):
                    if page not in tex:
                        tex[page] = page_texels(f, page)
                    x, y = int(np.floor(u + off[0])), int(np.floor(v + off[1]))
                    m = tex[page]
                    s = int(m[y, x]) if 0 <= y < m.shape[0] and 0 <= x < m.shape[1] else 0
                    if s & 0x0001 or s & 0x8000:
                        seen[at][i] = (s, float(t[0, 5]), k)
            pairs = defaultdict(list)
            for at, m in seen.items():
                ids = sorted(m)
                for g in range(len(ids)):
                    for h in range(g + 1, len(ids)):
                        A, B = m[ids[g]], m[ids[h]]
                        # (side by side, one's east end on the other's west end: both hidden)
                        if ax == 0 and abs(A[1] - B[1]) > 0.02 and {round(A[1], 2), round(B[1], 2)} == {0.8, 0.72}:
                            continue
                        if A[:2] != B[:2]:
                            pairs[(ids[g], ids[h])].append(at)
            for (g, h), at in sorted(pairs.items()):
                if len(at) < least or (conds[g] != conds[h] and conds[g] and conds[h]):
                    continue
                P, Q = f['places'][g], f['places'][h]
                A = np.array(at)
                o = [n for n in range(3) if n != ax]
                box = ' '.join('%s %.2f..%.2f' % ('xhz'[o[n]], A[:, n].min() / STEP, (A[:, n].max() + 1) / STEP) for n in range(2))
                print('%3d %-34s %s=%.3f  model %d at %d,%d%s / model %d at %d,%d%s: %d points differ, %s'
                      % (lid, names[lid - 1], 'xhz'[ax], c / 256, u16(f['pms'][u16(P, 2)], 0), u16(P, 4), u16(P, 6), ' (when)' if conds[g] else '',
                         u16(f['pms'][u16(Q, 2)], 0), u16(Q, 4), u16(Q, 6), ' (when)' if conds[h] else '', len(at), box))
                total += 1
    print(total, 'pairs')


if __name__ == '__main__':
    main()
