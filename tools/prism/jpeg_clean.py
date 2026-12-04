#!/usr/bin/env python3
"""Clean pixel-art frames out of a JPEG (Project Prism, Brennan 2026-12-04, day-11 answer 4: "you convert them into
PNGs so they can be useable").

A JPEG blurs every pixel into its neighbours and adds thousands of in-between colours. For each frame (a box on the
JPEG): drop the background (pixels close to the background colour), take one sample per art pixel (the median of each
SxS block when the art is drawn at Sx, at the block phase where the blocks are most even), then snap every colour to a
small palette found over all the frames of that person together (k-means), so all frames share the same colours.

Used as a library by people_ow.py (JPEG sources) and runnable to preview:
    python3 -I tools/prism/jpeg_clean.py JPEG SCALE BG_R,BG_G,BG_B COLOURS x0,y0,x1,y1 [x0,y0,x1,y1 ...] OUT.png
"""
import sys
import numpy as np
from PIL import Image


def _blocks(a, s, ox, oy):
    h, w = (a.shape[0] - oy) // s, (a.shape[1] - ox) // s
    b = a[oy:oy + h * s, ox:ox + w * s].reshape(h, s, w, s, 3).transpose(0, 2, 1, 3, 4).reshape(h, w, s * s, 3)
    return b


def resample(a, s):
    """Non-whole scale (a picture enlarged e.g. 1.5x before it was saved): one sample at each art pixel's centre,
    at the phase where rebuilding the picture from those samples matches it best."""
    best = None
    for py in np.arange(0, s, 0.25):
        for px in np.arange(0, s, 0.25):
            h, w = int((a.shape[0] - py) / s), int((a.shape[1] - px) / s)
            ys = (py + (np.arange(h) + 0.5) * s).astype(int)
            xs = (px + (np.arange(w) + 0.5) * s).astype(int)
            small = a[ys][:, xs]
            yy = np.clip(((np.arange(a.shape[0]) - py) / s).astype(int), 0, h - 1)
            xx = np.clip(((np.arange(a.shape[1]) - px) / s).astype(int), 0, w - 1)
            e = np.abs(small[yy][:, xx] - a).mean()
            if best is None or e < best[0]:
                best = (e, small)
    return best[1]


def downsample(a, s):
    """a: HxWx3 float. Returns the 1x image at the phase where SxS blocks vary least."""
    if s == 1:
        return a
    if s != int(s):
        return resample(a, s)
    s = int(s)
    best = None
    for oy in range(s):
        for ox in range(s):
            b = _blocks(a, s, ox, oy)
            v = b.std(axis=2).mean()
            if best is None or v < best[0]:
                best = (v, np.median(b, axis=2))
    return best[1]


def kmeans(px, k, iters=25, seed=1):
    rng = np.random.default_rng(seed)
    # start from spread-out picks (k-means++)
    c = [px[rng.integers(len(px))]]
    for _ in range(1, k):
        d = np.min(((px[:, None, :] - np.array(c)[None]) ** 2).sum(-1), axis=1)
        c.append(px[rng.choice(len(px), p=d / d.sum())])
    c = np.array(c)
    for _ in range(iters):
        lab = ((px[:, None, :] - c[None]) ** 2).sum(-1).argmin(1)
        for j in range(k):
            if (lab == j).any():
                c[j] = px[lab == j].mean(0)
    return c


def clean(jpeg, boxes, scale, bg, colours, bg_dist=48, dark=60, halo=0, halo_lum=170):
    """Returns a list of RGBA PIL images, one per box, at 1x, sharing one palette of `colours` colours."""
    im = np.asarray(Image.open(jpeg).convert('RGB')).astype(float)
    bgs = np.array(bg if isinstance(bg[0], (tuple, list)) else [bg], float)   # one or more background colours
    outs = []
    for x0, y0, x1, y1 in boxes:
        a = downsample(im[y0:y1, x0:x1], scale)
        mask = np.min(np.sqrt(((a[:, :, None, :] - bgs[None, None]) ** 2).sum(-1)), axis=2) > bg_dist
        for _ in range(halo):   # JPEG ringing: light pixels on the edge, next to the background, are background
            lum = a.mean(-1)
            pad = np.pad(mask, 1)
            edge = ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
            mask = mask & ~(edge & (lum > halo_lum))
        pad = np.pad(mask, 1)   # lone pixels (noise from a neighbouring cell) with no neighbour are background
        mask = mask & (pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:])
        outs.append((a, mask))
    px = np.concatenate([a[m] for a, m in outs])
    pal = kmeans(px, colours)
    pal[pal.sum(1) < dark * 3] = np.array([16, 16, 24.])       # near-black outlines: one outline colour
    res = []
    for a, m in outs:
        lab = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1).argmin(-1)
        rgb = pal[lab].round().clip(0, 255).astype(np.uint8)
        rgba = np.dstack([rgb, (m * 255).astype(np.uint8)])
        res.append(Image.fromarray(rgba, 'RGBA'))
    return res


def main():
    jpeg, scale, bg, k = sys.argv[1], float(sys.argv[2]), tuple(map(int, sys.argv[3].split(','))), int(sys.argv[4])
    boxes = [tuple(map(int, b.split(','))) for b in sys.argv[5:-1]]
    fr = clean(jpeg, boxes, scale, bg, k)
    w = sum(f.width for f in fr)
    h = max(f.height for f in fr)
    out = Image.new('RGBA', (w, h))
    x = 0
    for f in fr:
        out.paste(f, (x, 0))
        x += f.width
    out.save(sys.argv[-1])


if __name__ == '__main__':
    main()
