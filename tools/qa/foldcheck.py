#!/usr/bin/env python3
"""usage: foldcheck.py PICTURE.png [PICTURE.png ...] [--min 300]

Project QA (Brennan 2026-11-30 12:59, Route 122's mountain: "These are still sticking out like pillars"). Ground that
folds back over itself: the 3D view lays a point h px up h/16 rows further south, so ground dropping toward the camera
by more than 16 px over a row turns over, and its underside - unlit, near black - shows under the shelf as a dark box
beside a "pillar". (Reading it off the mesh does not work: the builder's own winding is not consistent enough to tell
an underside by its normal.) So this reads the game's pictures: every patch of near-black (brightness < 60 of 255)
pixels of at least --min pixels, away from the picture's edges, is reported with its box. Daylight outdoor pictures
still have some (the dark side of a sea rock, a doorway), so run it on the same view before and after a change: on
Route 122 the release build has 12 such patches (rocks in the sea), the 11:49 mountain 18 (6 folds), the 12:59 one 12.
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def main():
    args = sys.argv[1:]
    minpx = 300
    if '--min' in args:
        i = args.index('--min')
        minpx = int(args[i + 1])
        del args[i:i + 2]
    total = 0
    for p in args:
        a = np.asarray(Image.open(p).convert('RGB')).astype(np.int16)
        lum = (a[:, :, 0] * 3 + a[:, :, 1] * 6 + a[:, :, 2]) / 10
        m = nd.binary_opening(lum < 60, np.ones((3, 3)))
        lab, n = nd.label(m)
        found = []
        for i, sl in enumerate(nd.find_objects(lab)):
            size = int((lab[sl] == i + 1).sum())
            h, w = m.shape
            if size >= minpx and sl[0].start > 2 and sl[1].start > 2 and sl[0].stop < h - 2 and sl[1].stop < w - 2:
                found.append((size, sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
        total += len(found)
        print(f'{p}: {len(found)} black patch(es)' + ''.join(
            f'\n  {s} px at x {x0}-{x1} y {y0}-{y1}' for s, x0, y0, x1, y1 in sorted(found, reverse=True)[:10]))
    print(f'total {total}')


if __name__ == '__main__':
    main()
