#!/usr/bin/env python3
"""edge_columns.py BUILDINGS.bin [--list]: side walls that read their picture exactly between two columns (or rows) of it.

The donor's boulders have low upright sides drawn with one column of the picture: the same u at every corner, a whole number - the line
between the rock's last column and the clear one beside it. Which of the two a pixel gets is chance: dark strips and holes on
the left side of every boulder, others with every step of the camera (Project QA Change 14, found on Route 111). Such a face
reads half a pixel further in, on the side where the picture is there (the clearer of the two otherwise). Same for rows.
Run again after taking models from the donor; a face once moved is left alone.
"""
import os
import struct
import sys
from collections import Counter

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, u16  # noqa: E402


def alphas(f, p):
    w, h = u16(f['pages'][p], 0), u16(f['pages'][p], 2) & 0x7FFF
    t = np.frombuffer(bytes(f['texels'][p])[:w * h * 2], '<u2')
    ys, xs = np.mgrid[0:h, 0:w]
    i = ((ys // 8) * (w // 8) + xs // 8) * 64 + ((xs & 1) | ((ys & 1) << 1) | ((xs & 2) << 1) | ((ys & 2) << 2)
                                                 | ((xs & 4) << 2) | ((ys & 4) << 3))
    return (t[i] & 1).astype(np.float32)


def main():
    path = sys.argv[1]
    f = parse(path)
    raw = bytearray(f['raw'])
    start = f['vert_end'] - 24 * len(f['verts'])
    at = {}
    for pm in f['pms']:
        at.setdefault(u16(pm, 0), (u16(pm, 2),) + struct.unpack_from('<hh', pm, 4))
    A, done, models, first_col = {}, 0, Counter(), Counter()
    for k, m in enumerate(f['models']):
        if k not in at:
            continue
        _, _, _, first, n, _ = struct.unpack('<BBHIII', bytes(m))
        n &= 0x7FFFFFFF
        page, ox, oy = at[k]
        for t in range(first, first + n, 3):
            v = np.array([struct.unpack('<6f', bytes(f['verts'][t + j])) for j in range(3)])
            for c in (3, 4):                    # u, then v
                q, o = v[0, c], 7 - c
                if np.ptp(v[:, c]) > 1e-5 or abs(q - round(q)) > 1e-4 or np.ptp(v[:, o]) < 1e-5:
                    continue
                if page not in A:
                    A[page] = alphas(f, page)
                a = A[page]
                lo, hi = int(np.floor(v[:, o].min() + 1e-4)), int(np.ceil(v[:, o].max() - 1e-4))
                r = int(round(q))
                side = []
                for s in (r - 1, r):            # the column before the line and the one after it
                    x, y = (ox + s, slice(oy + lo, oy + hi)) if c == 3 else (slice(ox + lo, ox + hi), oy + s)
                    inside = 0 <= (x if c == 3 else y) < a.shape[1 if c == 3 else 0]
                    side.append(float(a[y, x].mean()) if inside and a[y, x].size else 0.0)
                nn = np.cross(v[1, :3] - v[0, :3], v[2, :3] - v[0, :3])
                before = side[0] > side[1] or (side[0] == side[1] and nn[0 if c == 3 else 2] > 0)
                new = r - 0.5 if before else r + 0.5
                for j in range(3):
                    struct.pack_into('<f', raw, start + 24 * (t + j) + 4 * c, new)
                done += 1
                models[k] += 1
                first_col['clear beside it' if min(side) < 0.99 <= max(side) else 'both drawn' if min(side) >= 0.99 else 'both partly clear'] += 1
    used = Counter(u16(f['pms'][u16(p, 2)], 0) for p in f['places'])
    print('%d faces of %d models (%d placements): %s' % (done, len(models), sum(used[k] for k in models), dict(first_col)))
    if '--list' not in sys.argv and done:
        open(path, 'wb').write(raw)


if __name__ == '__main__':
    main()
