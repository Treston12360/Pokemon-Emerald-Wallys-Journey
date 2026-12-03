#!/usr/bin/env python3
"""Project Prism P5: Black-White back pictures for the player's outfits -> pc_data/prism/backs/p~<outfit>.png.

usage: python3 -I tools/prism/outfit_backs.py BACKS_DIR OUT_DIR
  BACKS_DIR  the back-picture sheets Brennan sent 2026-12-02 (on the work machine /home/claude/prism_src/backs):
             b2w2_trainers_back_redblueyellow.png - Pokemon Black 2/White 2 "Trainers (Back)", ripped by redblueyellow
             (The Spriters Resource; "No credit needed."): 256x128 panels in a 2-column grid (2-pixel teal lines), each
             with the trainer's three assembled poses on the left (standing, ball raised, throw) and loose parts on the
             right.
  OUT_DIR    p~<outfit>.png: the three poses side by side on one canvas each (the frames prism_bw.c shows in step
             with the game's own frames: PlayerBack()), + index.txt lines (stem, frame width, height, 3 frames, 0 ms).

Each pose is cut out of its panel as it is (its pixels untouched; the panel's plain background made see-through; a
loose part lying next to a pose left out). The poses keep their height in the panel (the panel's bottom edge is where
the DS's text box cuts them off) and are lined up on the middle of their bottom row (where the legs leave the
picture), so the body stays in place as the arm moves.
"""
import os
import sys
from collections import Counter

import numpy as np
from PIL import Image
from scipy import ndimage

B2W2 = 'b2w2_trainers_back_redblueyellow.png'
# outfit -> (sheet, panel row, panel column)
PICKS = {'nate': (B2W2, 0, 0), 'rosa': (B2W2, 0, 1)}


def panel(sheet, r, c):
    a = np.array(Image.open(sheet).convert('RGB'))
    x0, y0 = 2 + c * 258, 2 + r * 130
    return a[y0:y0 + 128, x0:x0 + 256]


def panel_poses(p, right=210):
    p = p.astype(int)
    bg = np.array(Counter(map(tuple, p.reshape(-1, 3))).most_common(1)[0][0])
    fg = np.abs(p - bg).sum(-1) > 0
    fg[:, right:] = False
    col = fg.sum(0)
    xs = np.nonzero(col)[0]
    x0, x1 = xs.min(), xs.max() + 1
    cuts = []   # the emptiest columns around one and two thirds of the span
    for t in (1 / 3, 2 / 3):
        c = int(x0 + (x1 - x0) * t)
        lo, hi = c - (x1 - x0) // 6, c + (x1 - x0) // 6
        cuts.append(lo + int(np.argmin(col[lo:hi])))
    lab, n = ndimage.label(fg, structure=np.ones((3, 3)))
    seg = np.zeros(n + 1, int)
    for i, sl in enumerate(ndimage.find_objects(lab)):
        ys, xs2 = np.nonzero(lab[sl] == i + 1)
        cx = xs2.mean() + sl[1].start
        seg[i + 1] = 0 if cx < cuts[0] else (1 if cx < cuts[1] else 2)
    out = []
    for s in range(3):
        m = (lab > 0) & (seg[lab] == s)
        g, gn = ndimage.label(ndimage.binary_dilation(m, iterations=2), structure=np.ones((3, 3)))
        if gn > 1:   # the pose itself: the biggest piece and what lies within 2 pixels of it
            sizes = ndimage.sum(m, g, range(1, gn + 1))
            m &= g == (1 + int(np.argmax(sizes)))
        rgba = np.zeros(p.shape[:2] + (4,), np.uint8)
        rgba[..., :3] = p
        rgba[..., 3] = m * 255
        out.append(rgba)
    return out


def strip(poses):
    """the poses on one canvas each, lined up on the middle of their bottom row"""
    mids, boxes = [], []
    for a in poses:
        ys, xs = np.nonzero(a[..., 3])
        bottom = xs[ys == ys.max()]
        mids.append((bottom.min() + bottom.max() + 1) / 2.0)
        boxes.append((xs.min(), xs.max() + 1))
    left = max(m - b[0] for m, b in zip(mids, boxes))
    right = max(b[1] - m for m, b in zip(mids, boxes))
    w = int(np.ceil(left + right)) + 2
    h = poses[0].shape[0]
    out = np.zeros((h, w * len(poses), 4), np.uint8)
    for i, (a, m, b) in enumerate(zip(poses, mids, boxes)):
        dx = int(round(left - m)) + 1 + i * w
        out[:, dx + b[0]:dx + b[1]] = a[:, b[0]:b[1]]
    return Image.fromarray(out), w, h


def main(src, out):
    os.makedirs(out, exist_ok=True)
    idx = []
    for name, (sheet, r, c) in sorted(PICKS.items()):
        im, w, h = strip(panel_poses(panel(os.path.join(src, sheet), r, c)))
        stem = 'p~' + name
        im.save(os.path.join(out, stem + '.png'))
        idx.append('%s %d %d 3 0 0 0' % (stem, w, h))
        print(stem, w, h)
    with open(os.path.join(out, 'index.txt'), 'w') as f:
        f.write('\n'.join(sorted(idx)) + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:3])
