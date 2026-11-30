#!/usr/bin/env python3
"""usage: gapcheck.py SHOTS_DIR OUT_JSON [MIN_PX]

Project QA, rendered-picture gap test at full resolution. For every NAME.gap.png (taken with F7 on: the game clears
to magenta, so magenta shows wherever nothing at all was drawn) it finds the magenta areas that do NOT touch the
picture's edge. Magenta touching the edge is open sky outdoors or the void round a room indoors (expected); magenta
enclosed inside the scene is a hole: sky or void showing through ground, a wall or a seam (in normal play it shows
as a sky-coloured or black line, dot or hole).

A hole is CONFIRMED as "nothing was drawn at these pixels" (exact, from the picture); whether it is a defect a
player would notice is for a person to judge from the close-up. Writes OUT_JSON {shot: {magenta, holes: [[px,
x0, y0, x1, y1], ...]}} and close-ups NAME.holeK.png (a wider view with the hole in a red box, then the normal
picture and the gap picture side by side, up to 4x)
for the largest holes. Deletes the .gap.png after reading it (6 MB each)."""
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

D, OUT = sys.argv[1], sys.argv[2]
MIN = int(sys.argv[3]) if len(sys.argv) > 3 else 1
CROPS = 3
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
for f in sorted(glob.glob(os.path.join(D, '*.gap.png'))):
    name = os.path.basename(f)[:-len('.gap.png')]
    try:
        a = np.asarray(Image.open(f).convert('RGB')).astype(np.int16)
    except Exception as e:  # noqa: BLE001
        res[name] = {'error': str(e)}
        continue
    # F7's magenta comes out about (255, 35, 255) after the game's haze/grade (measured 2026-11-29, Route 114): strong
    # red and blue, little green. (A first version wanted green < 30 and missed almost all of it.)
    r_, g_, b_ = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    # In caves and dark rooms the game darkens the picture towards its edges, and the magenta with it, down to about
    # (44, 0, 45) (measured 2026-11-29, Granite Cave): so magenta is followed by its hue (red = blue, no green), not
    # its brightness, or the void beyond a cave wall looks enclosed and is counted as a hole.
    mx = np.maximum(r_, b_)
    m = (r_ > 24) & (b_ > 24) & (g_ * 3 < np.minimum(r_, b_)) & (np.abs(r_ - b_) * 10 < mx * 3)
    # a region counts only if it has a pixel that can only be the test's magenta: bright magenta, or dim magenta with
    # no green at all (purple flowers or dusk light match the hue but never these)
    seed = ((r_ > 170) & (b_ > 170) & (g_ * 2 < np.minimum(r_, b_) - 20)) | ((g_ <= 3) & (r_ >= 40) & (b_ >= 40) & (np.abs(r_ - b_) * 10 < mx * 3))
    lab0, n0 = ndimage.label(m)
    if n0:
        keep = ndimage.maximum(seed, lab0, range(1, n0 + 1))
        m = np.isin(lab0, np.nonzero(keep)[0] + 1)
    lab, n = ndimage.label(m)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    holes = []
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            if i in edge or sizes[i - 1] < MIN:
                continue
            holes.append([int(sizes[i - 1]), sl[1].start, sl[0].start, sl[1].stop, sl[0].stop])
    holes.sort(reverse=True)
    edge_areas = []
    if n:
        objs = ndimage.find_objects(lab)
        for i in edge:
            sl = objs[i - 1]
            edge_areas.append([int(sizes[i - 1]), sl[1].start, sl[0].start, sl[1].stop, sl[0].stop])
        edge_areas.sort(reverse=True)
    res[name] = {'magenta': int(m.sum()), 'edge_magenta': int(sum(ndimage.sum(m, lab, list(edge)))) if edge else 0,
                 'holes': holes[:200], 'hole_count': len(holes), 'hole_px': int(sum(h[0] for h in holes)),
                 'edge_areas': edge_areas[:20], 'version': 2}
    normal = os.path.join(D, name + '.png')
    shown = holes[:CROPS] + [e for e in edge_areas[:1] if e[0] >= 200]
    if shown and os.path.exists(normal):
        nim = Image.open(normal).convert('RGB')
        gim = Image.fromarray(a.astype(np.uint8))
        for k, (px, x0, y0, x1, y1) in enumerate(shown):
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            half = max(40, (x1 - x0), (y1 - y0))
            box = (max(0, cx - half), max(0, cy - half), min(nim.width, cx + half), min(nim.height, cy + half))
            scale = max(1, min(4, 480 // max(1, box[2] - box[0])))
            c1 = nim.crop(box).resize(((box[2] - box[0]) * scale, (box[3] - box[1]) * scale), Image.NEAREST)
            c2 = gim.crop(box).resize(c1.size, Image.NEAREST)
            # wider view (where it is): 320 px round it at 2x, the hole outlined in red
            wb = (max(0, cx - 160), max(0, cy - 120), min(nim.width, cx + 160), min(nim.height, cy + 120))
            c3 = nim.crop(wb).resize(((wb[2] - wb[0]) * 2, (wb[3] - wb[1]) * 2), Image.NEAREST)
            d = ImageDraw.Draw(c3)
            d.rectangle(((x0 - 4 - wb[0]) * 2, (y0 - 4 - wb[1]) * 2, (x1 + 4 - wb[0]) * 2, (y1 + 4 - wb[1]) * 2),
                        outline=(255, 0, 0), width=3)
            side = Image.new('RGB', (c1.width * 2 + 8 + 8 + c3.width, max(c1.height, c3.height)), (255, 255, 255))
            side.paste(c3, (0, 0))
            side.paste(c1, (c3.width + 8, 0))
            side.paste(c2, (c3.width + 8 + c1.width + 8, 0))
            side.save(os.path.join(D, '%s.%s%d.png' % (name, 'hole' if k < len(holes[:CROPS]) else 'edge', k)))
    os.remove(f)
json.dump(res, open(OUT, 'w'), indent=0)
bad = {k: v for k, v in res.items() if v.get('hole_count')}
print('%d pictures, %d with holes' % (len(res), len(bad)))
