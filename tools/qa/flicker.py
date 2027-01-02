#!/usr/bin/env python3
"""flicker.py RUNA/shots RUNB/shots [NAME...]: two faces in one place that show in turn (Project QA - Change 14).

Shoot the same stops twice with WJPC_TEST_LIFT=0 and =48 (the world three levels higher: nothing may change). Pixels that differ although
the first face under them lies at the same place in both are two faces of one height fighting for the pixel: stripes, dashes, saw teeth
that come and go with the way the player came. For a sample of the differing pixels this lists the two nearest faces when
they lie within 0.03 of a tile of each other: how many pixels, the map's square and metatile, both faces' mesh and corner heights.
Needs the runs' dump/ and the pictures' .mvp and .mvp.origins, as whatis.py."""
import collections, glob, os, sys
import cv2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from whatis import Shot


def main():
    A, B, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    names = names or sorted(os.path.basename(f)[:-4] for f in glob.glob(A + '/*.png'))
    for n in names:
        a, b = cv2.imread('%s/%s.png' % (A, n)), cv2.imread('%s/%s.png' % (B, n))
        if a is None or b is None:
            continue
        d = np.abs(a.astype(np.int16) - b.astype(np.int16)).max(2) > 40
        share = cv2.resize(d.astype(np.float32), (120, 68), interpolation=cv2.INTER_AREA)
        ys, xs = np.nonzero(d & (cv2.resize(share, (1920, 1088), interpolation=cv2.INTER_NEAREST)[:1080] > 0.03))
        print('== %s: %d pixels differ' % (n, len(xs)))
        if not len(xs):
            continue
        rng = np.random.default_rng(1)
        pick = rng.choice(len(xs), min(len(xs), 60), replace=False)
        s = Shot('%s/%s' % (A, n))
        c, where = collections.Counter(), {}
        for k in pick:
            px, py = int(xs[k]), int(ys[k])
            h = s.hits(px + .5, py + .5, 3)
            if len(h) < 2:
                c['one face only'] += 1
                where.setdefault('one face only', (px, py))
                continue
            gap = float(np.linalg.norm(h[1][4] - h[0][4]))
            ox, oz = s.origin.get(h[0][1], next(iter(s.origin.values())))

            def face(r):
                ys2 = sorted(set(round(float(v[1]), 2) for v in r[6]))
                return '%s/%s y %s uv %.3f,%.3f #%d' % (r[1], r[2], ys2, r[5][0], r[5][1], r[3])
            key = ('%s | ' % s.where(h[0][4])) + ('TWO IN ONE PLACE' if gap < 0.03 else 'apart %.2f' % gap)
            c[key] += 1
            where.setdefault(key, (px, py, face(h[0]), face(h[1])))
        for key, v in c.most_common(14):
            print('  %3d  %s  %s' % (v, key, where[key]))


if __name__ == '__main__':
    main()
