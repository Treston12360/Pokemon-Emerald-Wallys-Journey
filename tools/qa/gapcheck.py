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


def void_mask(M, N):
    """Pixels where nothing was drawn. M: the F7 picture (cleared to magenta), N: the normal picture of the same
    frame (cleared to the map's own colour: sky outdoors, black in caves). The game's fog blends far things towards
    the clear colour and caves are darkened towards the picture edges, so magenta alone is not enough (a fogged cave
    wall turns purple in M). Where nothing is drawn, M - N is only the change of clear colour, scaled by the
    darkening: N = k * Cn and M - N = k * (Cm - Cn). So k is read from M - N, and the pixel is empty when N has
    nothing left after taking k * Cn away. A fogged wall keeps its own texture there."""
    if N is None or N.shape != M.shape:
        r_, g_, b_ = M[:, :, 0], M[:, :, 1], M[:, :, 2]
        return (r_ > 170) & (b_ > 170) & (g_ * 2 < np.minimum(r_, b_) - 20)
    Df = (M - N).astype(np.float32)
    # the clear colours, from the plainest magenta pixels: red and blue equal (a fogged wall tinted magenta keeps its
    # own colour, so red and blue differ), some green allowed (glow and haze add it: (255, 128, 255) in Fiery Path)
    r_, g_, b_ = M[:, :, 0].astype(np.int32), M[:, :, 1].astype(np.int32), M[:, :, 2].astype(np.int32)
    lo = np.minimum(r_, b_)
    cand = (lo > 60) & (np.abs(r_ - b_) * 100 <= 12 * np.maximum(r_, b_)) & (g_ * 10 < lo * 6)
    score = np.where(cand, lo - g_ // 2, -999)
    ok = cand & (score >= np.percentile(score[cand], 70) if cand.sum() else cand)
    if ok.sum() < 20:
        return np.zeros(M.shape[:2], bool)
    Cm = np.median(M[ok], axis=0).astype(np.float32)
    Cn = np.median(N[ok], axis=0).astype(np.float32)
    span = (Cm[0] - Cn[0]) + (Cm[2] - Cn[2])
    if span < 60:
        return np.zeros(M.shape[:2], bool)
    k = (Df[:, :, 0] + Df[:, :, 2]) / span
    R = N.astype(np.float32) - k[:, :, None] * Cn[None, None, :]
    E = Df - k[:, :, None] * (Cm - Cn)[None, None, :]
    dirok = np.abs(E).max(axis=2) <= 12 + 0.12 * k * np.abs(Cm - Cn).max()
    return dirok & (k > 0.12) & (np.abs(R).max(axis=2) <= 8 + 0.06 * k * Cn.max())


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
    normal = os.path.join(D, name + '.png')
    N0 = np.asarray(Image.open(normal).convert('RGB')).astype(np.int16) if os.path.exists(normal) else None
    m = void_mask(a, N0)
    lab, n = ndimage.label(m)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    holes = []
    if n:
        sizes = ndimage.sum(m, lab, range(1, n + 1))
        # how much of the clear colour each pixel shows (0 = none, about 1 = only the clear colour)
        Dk = (a[:, :, 0].astype(np.float32) - N0[:, :, 0] + a[:, :, 2] - N0[:, :, 2]) / 510.0 if N0 is not None else None
        H, W = m.shape
        for i, sl in enumerate(ndimage.find_objects(lab), 1):
            if i in edge or sizes[i - 1] < MIN:
                continue
            # A hole shows much more of the clear colour than the drawn scene round it (measured: real holes 0.33-0.40
            # against 0.08-0.19 round them). A fogged wall in a dark cave, or a piece of the empty space cut off by the
            # thresholds, shows the same amount as its surroundings (0.07/0.06, 0.99/0.99): not a hole.
            if Dk is not None:
                y0, y1 = max(0, sl[0].start - 4), min(H, sl[0].stop + 4)
                x0, x1 = max(0, sl[1].start - 4), min(W, sl[1].stop + 4)
                comp = lab[y0:y1, x0:x1] == i
                ring = ndimage.binary_dilation(comp, iterations=3) & ~comp
                if ring.any():
                    kc, kr = float(Dk[y0:y1, x0:x1][comp].mean()), float(np.median(Dk[y0:y1, x0:x1][ring]))
                    if kc - kr < 0.12 or kc < 0.15:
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
                 'edge_areas': edge_areas[:20], 'version': 3}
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
    if not (holes or [e for e in edge_areas if 200 <= e[0] < 60000]):
        os.remove(f)   # (kept when something was found, to look at again)
json.dump(res, open(OUT, 'w'), indent=0)
bad = {k: v for k, v in res.items() if v.get('hole_count')}
print('%d pictures, %d with holes' % (len(res), len(bad)))
