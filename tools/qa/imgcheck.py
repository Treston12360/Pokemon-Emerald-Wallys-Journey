#!/usr/bin/env python3
"""usage: imgcheck.py SHOTS_DIR OUT_JSON

Project QA, picture checks. Everything found here is SUSPECTED: it comes from colours only, and a person decides
from the close-up whether it is a defect. Per normal picture (NAME.jpg or NAME.png, not gap pictures):
- blown: patches where all three colours are at the top (>= 250) - light or glow so strong the texture is gone.
- crushed: patches of pure black (<= 6) that do not touch the picture edge - indoors the void round a room is black
  and touches the edge (expected); black enclosed by the scene may be a missing face or a lighting hole.
- flat: areas of 3+ touching 24x24 blocks with almost no variation that are not black, white or calm water - a texture that may be missing or
  stretched. (Text boxes and the sky can trip this; it is a pointer, not a verdict.)
Only patches of at least MIN_PX pixels are kept. Close-ups NAME.susK.png for the largest few."""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

D, OUT = sys.argv[1], sys.argv[2]
MIN_BLOWN, MIN_BLACK, CROPS = 400, 150, 2
res = json.load(open(OUT)) if os.path.exists(OUT) else {}


def comps(mask, minpx, drop_edge):
    lab, n = ndimage.label(mask)
    if not n:
        return []
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0} if drop_edge else set()
    sizes = ndimage.sum(mask, lab, range(1, n + 1))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if i in edge or sizes[i - 1] < minpx:
            continue
        out.append([int(sizes[i - 1]), sl[1].start, sl[0].start, sl[1].stop, sl[0].stop])
    return sorted(out, reverse=True)


for f in sorted(glob.glob(os.path.join(D, '*.jpg')) + glob.glob(os.path.join(D, '*[0-9].png'))):
    name = os.path.basename(f).rsplit('.', 1)[0]
    if '.hole' in name or '.edge' in name or '.sus' in name or '.gap' in name or name in res:
        continue
    im = Image.open(f).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    # message boxes and menus are large near-rectangular white areas (a map script talking when the picture was
    # taken): not light. Glow along walls is thin, so it fills little of its box.
    blown = [b for b in comps((a >= 250).all(axis=2), MIN_BLOWN, False)
             if not (b[0] > 20000 and b[0] > 0.5 * (b[3] - b[1]) * (b[4] - b[2]))
             and not (b[4] <= a.shape[0] * 0.2 and b[3] <= a.shape[1] * 0.4)]   # the map-name sign's white letters (top left)
    black = comps((a <= 6).all(axis=2), MIN_BLACK, True)
    # flat blocks
    h, w = a.shape[0] // 24 * 24, a.shape[1] // 24 * 24
    blk = a[:h, :w].reshape(h // 24, 24, w // 24, 24, 3)
    sd = blk.std(axis=(1, 3)).max(axis=2)
    mean = blk.mean(axis=(1, 3))
    r_, g_, b_ = mean[..., 0], mean[..., 1], mean[..., 2]
    water = (g_ > r_ + 35) & (b_ > r_ + 35)          # calm water (cyan/blue) is smooth on purpose
    flat = (sd < 1.2) & (mean.max(axis=2) > 12) & (mean.min(axis=2) < 243) & ~water
    flatlist = [[int(x * 24), int(y * 24)] for y, x in zip(*np.nonzero(flat))]
    fl = [[c[0] * 576, c[1] * 24, c[2] * 24, c[3] * 24, c[4] * 24] for c in comps(flat, 3, True)]   # (touching the edge: sky or void)
    res[name] = {'blown': blown[:20], 'blown_px': int(sum(b[0] for b in blown)), 'black': black[:20],
                 'black_px': int(sum(b[0] for b in black)), 'flat_blocks': len(flatlist), 'flat': flatlist[:40],
                 'flat_areas': fl[:20]}
    k = 0
    for kind, lst in (('blown', blown), ('black', black), ('flat', fl)):
        for px, x0, y0, x1, y1 in lst[:CROPS]:
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            half = max(60, (x1 - x0) // 2 + 30, (y1 - y0) // 2 + 30)
            box = (max(0, cx - half), max(0, cy - half), min(im.width, cx + half), min(im.height, cy + half))
            c = im.crop(box)
            s = max(1, min(4, 480 // max(1, c.width)))
            c.resize((c.width * s, c.height * s), Image.NEAREST).save(os.path.join(D, '%s.sus%d_%s.png' % (name, k, kind)))
            k += 1
json.dump(res, open(OUT, 'w'), indent=0)
print('%d pictures; blown in %d, enclosed black in %d, flat areas in %d' % (
    len(res), sum(1 for v in res.values() if v['blown']), sum(1 for v in res.values() if v['black']),
    sum(1 for v in res.values() if v.get('flat_areas'))))
