#!/usr/bin/env python3
"""A quick picture of .glb models as the game's camera sees them (no Blender, no game): preview.py OUT.png A.glb [B.glb ...]
[--floor MAP:METATILE] [--turn DEG] [--pitch DEG] [--zoom N]    pitch: the camera's angle down (the game's 50)"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glb_to_game import read_glb, shades  # noqa: E402


def draw(tris, uvs, pic, w, h, pitch=50.0, turn=0.0, zoom=14, floor=None, size=None):
    """orthographic, from the south, `pitch` degrees down; zoom: screen pixels to a game pixel"""
    sh, _ = shades(tris)
    P = tris * 16.0
    tex = np.asarray(pic.convert('RGBA')).astype(np.float32)
    faces = [(P, uvs, sh, tex)]
    if floor is not None:
        q, u, s = [], [], []
        for cy in range(-1, h + 1):
            for cx in range(-1, w + 1):
                a, b, c, d = [(16 * (cx + i), 0.0, 16 * (cy + j)) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]
                ua, ub, uc, ud = (0, 0), (16, 0), (16, 16), (0, 16)
                q += [(a, b, c), (a, c, d)]
                u += [(ua, ub, uc), (ua, uc, ud)]
                s += [(1, 1, 1), (1, 1, 1)]
        faces.insert(0, (np.array(q, float), np.array(u, float), np.array(s, float), np.asarray(floor.convert('RGBA')).astype(np.float32)))
    W, H = size or (int((16 * w + 28) * zoom), int((16 * h + 40) * zoom))
    img = np.zeros((H, W, 3), np.float32) + 24
    zb = np.full((H, W), -1e9)
    a, t = math.radians(pitch), math.radians(turn)
    ox, oz = 8.0 * w, 8.0 * h
    for P, U, S, T in faces:
        x = (P[..., 0] - ox) * math.cos(t) + (P[..., 2] - oz) * math.sin(t)
        z = -(P[..., 0] - ox) * math.sin(t) + (P[..., 2] - oz) * math.cos(t)
        y = P[..., 1]
        sx = W / 2 + x * zoom
        sy = H * 0.62 + (z * math.sin(a) - y * math.cos(a)) * zoom
        dep = z * math.cos(a) + y * math.sin(a)
        for k in range(len(P)):
            X, Y, D = sx[k], sy[k], dep[k]
            x0, x1 = max(int(X.min()), 0), min(int(X.max()) + 1, W - 1)
            y0, y1 = max(int(Y.min()), 0), min(int(Y.max()) + 1, H - 1)
            den = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
            if x1 < x0 or y1 < y0 or abs(den) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
            l0 = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / den
            l1 = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / den
            l2 = 1 - l0 - l1
            d = l0 * D[0] + l1 * D[1] + l2 * D[2]
            m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (d > zb[y0:y1 + 1, x0:x1 + 1])
            if not m.any():
                continue
            u = (l0 * U[k][0][0] + l1 * U[k][1][0] + l2 * U[k][2][0])
            v = (l0 * U[k][0][1] + l1 * U[k][1][1] + l2 * U[k][2][1])
            c = T[np.clip(np.floor(v).astype(int), 0, T.shape[0] - 1), np.clip(np.floor(u).astype(int), 0, T.shape[1] - 1)]
            m &= c[..., 3] > 127
            s = (l0 * S[k][0] + l1 * S[k][1] + l2 * S[k][2])[..., None]
            img[y0:y1 + 1, x0:x1 + 1][m] = (c[..., :3] * s)[m]
            zb[y0:y1 + 1, x0:x1 + 1][m] = d[m]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def main():
    a = sys.argv[1:]

    def opt(n, d):
        if n in a:
            i = a.index(n)
            v = a[i + 1]
            del a[i:i + 2]
            return v
        return d
    floor, turn, pitch, zoom = opt('--floor', None), float(opt('--turn', 0)), float(opt('--pitch', 50)), int(opt('--zoom', 10))
    fl = None
    if floor:
        from wjkit import Art
        m, mt = floor.split(':')
        fl = Art(m).tile(int(mt, 16))
    out, ims = a[0], []
    for p in a[1:]:
        if not p.endswith('.glb'):
            p = os.path.join(HERE, 'props', p + '.glb')
        t, u, pic, ex = read_glb(p)
        w, h = (int(v) for v in ex.get('wj_cells', (1, 1)))
        im = draw(t, u, pic, w, h, pitch, turn, zoom, fl)
        ImageDraw.Draw(im).text((4, 4), os.path.basename(p)[:-4], fill='white')
        ims.append(im)
    W = max(sum(i.width for i in ims[k:k + 6]) for k in range(0, len(ims), 6))
    rows = [ims[k:k + 6] for k in range(0, len(ims), 6)]
    H = sum(max(i.height for i in r) for r in rows)
    S = Image.new('RGB', (W, H))
    y = 0
    for r in rows:
        x = 0
        for i in r:
            S.paste(i, (x, y))
            x += i.width
        y += max(i.height for i in r)
    S.save(out)


if __name__ == '__main__':
    main()
