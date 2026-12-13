# split a back-sheet panel (3 assembled poses on the left, loose parts on the right) into its 3 poses
import sys
import numpy as np
from collections import Counter
from scipy import ndimage
from PIL import Image

def panel_poses(p, right=210):
    p = p.astype(int)
    bg = np.array(Counter(map(tuple, p.reshape(-1, 3))).most_common(1)[0][0])
    fg = np.abs(p - bg).sum(-1) > 0
    fg[:, right:] = False
    col = fg.sum(0)
    xs = np.nonzero(col)[0]
    x0, x1 = xs.min(), xs.max() + 1
    # two cuts: the emptiest columns around one third and two thirds of the span
    cuts = []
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
        # keep the pose itself: the biggest piece and whatever touches it (2 pixels apart at most); a loose part
        # lying near it on the sheet goes
        g, gn = ndimage.label(ndimage.binary_dilation(m, iterations=2), structure=np.ones((3, 3)))
        if gn > 1:
            sizes = ndimage.sum(m, g, range(1, gn + 1))
            m &= g == (1 + int(np.argmax(sizes)))
        ys, xs2 = np.nonzero(m)
        rgba = np.zeros(p.shape[:2] + (4,), np.uint8)
        rgba[..., :3] = p
        rgba[..., 3] = m * 255
        out.append(Image.fromarray(rgba))
    return out, cuts, bg
