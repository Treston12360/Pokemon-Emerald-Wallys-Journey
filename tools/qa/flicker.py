#!/usr/bin/env python3
"""usage: flicker.py SHOTS_DIR [--min 20] [--out OUT_DIR]

Project QA (Brennan 2026-11-30 09:52: "2D blinking trees ... flickering through the ground" - still pictures never
show flicker). Flicker test for z-fighting and surfaces that swap places as the camera moves.

Input: groups of four pictures NAME_f0..f3.png taken with the test camera (qacam) at offsets A, A+e, A, A+e (e a few
thousandths of a tile), everything else frozen (qastill 1). A pixel flickers when it changes between A and A+e and
comes back exactly when the camera comes back (f0 = f2 and f1 = f3, f0 != f1). Things that move with time (falling
leaves, people walking) do not come back, so they are not counted. Thin one-pixel edge shimmer (a sub-pixel camera
move shifts every edge a little) is removed with a 2x2 opening; what is left is an AREA that changes: two surfaces at
the same depth, or a surface poking through another. Each cluster of at least --min such pixels is reported with its
place in the picture; --out writes a marked copy (magenta) per group.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.int16)


def check(base, minpx, out):
    f = [load(f'{base}_f{k}.png') for k in range(4)]
    diff = lambda a, b: np.abs(a - b).sum(2) > 48
    flick = diff(f[0], f[1]) & ~diff(f[0], f[2]) & ~diff(f[1], f[3])
    core = nd.binary_opening(flick, np.ones((2, 2)))
    lab, n = nd.label(nd.binary_dilation(core, np.ones((7, 7))))
    found = []
    if n:
        sizes = nd.sum(core, lab, range(1, n + 1))
        objs = nd.find_objects(lab)
        for i, s in enumerate(sizes):
            if s >= minpx:
                sl = objs[i]
                found.append((int(s), sl[1].start, sl[0].start, sl[1].stop, sl[0].stop))
    found.sort(key=lambda t: -t[0])
    if out and found:
        o = (f[0] * 0.55).astype(np.uint8)
        o[core] = (255, 0, 255)
        Image.fromarray(o).save(os.path.join(out, os.path.basename(base) + '.flicker.png'))
    return found


def main():
    d = sys.argv[1]
    minpx = int(sys.argv[sys.argv.index('--min') + 1]) if '--min' in sys.argv else 20
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    if out:
        os.makedirs(out, exist_ok=True)
    bases = sorted({p[:-7] for p in glob.glob(os.path.join(d, '*_f0.png'))})
    total = 0
    for b in bases:
        if not all(os.path.exists(f'{b}_f{k}.png') for k in range(4)):
            continue
        found = check(b, minpx, out)
        total += len(found)
        print(f'{os.path.basename(b)}: {len(found)} flicker area(s)' +
              ''.join(f'\n  {s} px at x {x0}-{x1} y {y0}-{y1}' for s, x0, y0, x1, y1 in found[:12]))
    print(f'total {total}')


if __name__ == '__main__':
    main()
