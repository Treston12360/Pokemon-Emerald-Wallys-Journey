#!/usr/bin/env python3
"""usage: stretchcheck.py PICTURE.png [...] [--min 40]

Project QA (Brennan 2026-11-30 21:53: woods' hillsides past the maps drawn as a flat, stretched 2D tree picture -
"a common problem around the region"). A drawing laid on a steep slope is stretched along the slope: its pixels
repeat down the screen in runs, where pixel art never repeats a pixel more than the zoom does. Each 12x12 block is
scored: its columns' change down the screen against their change across. Stretched art changes across (the
drawing's columns) but hardly down it. Blocks of real detail, flat colour (sky, sea, snow) and the GBA picture's
own text are skipped. Clusters of at least --min stretched blocks are reported with their box.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd


def main():
    args = sys.argv[1:]
    minb = 40
    if '--min' in args:
        i = args.index('--min'); minb = int(args[i + 1]); del args[i:i + 2]
    total = 0
    for p in args:
        a = np.asarray(Image.open(p).convert('L')).astype(np.float32)
        H, W = a.shape
        B = 12
        h, w = H // B, W // B
        blk = a[:h * B, :w * B].reshape(h, B, w, B).transpose(0, 2, 1, 3)
        dy = np.abs(np.diff(blk, axis=2)).mean(axis=(2, 3))
        dx = np.abs(np.diff(blk, axis=3)).mean(axis=(2, 3))
        bad = (dx > 6) & (dy < dx * 0.25)
        lab, n = nd.label(nd.binary_closing(bad, np.ones((2, 2))))
        found = []
        for k, sl in enumerate(nd.find_objects(lab)):
            c = int((lab[sl] == k + 1).sum())
            if c >= minb:
                found.append((c, sl[1].start * B, sl[0].start * B, sl[1].stop * B, sl[0].stop * B))
        total += len(found)
        print(f'{p}: {len(found)} stretched area(s)' + ''.join(
            f'\n  {c} blocks at x {x0}-{x1} y {y0}-{y1}' for c, x0, y0, x1, y1 in sorted(found, reverse=True)[:8]))
    print(f'total {total}')


if __name__ == '__main__':
    main()
