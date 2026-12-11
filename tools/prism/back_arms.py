#!/usr/bin/env python3
"""Project Prism: the hanging arm on the Black-White back pictures' first pose (standing), and Calem's arm gap.

usage: python3 -I tools/prism/back_arms.py REPO [SHEET.png]
  Run after tools/prism/outfit_backs.py (which writes pc_data/prism/backs/p~<outfit>.png) and before
  tools/prism/back_layers.py. Writes frame 1 of p~calem, p~hilbert, p~hilda, p~nate, p~rosa. It always starts from the
  pictures as outfit_backs.py made them, kept in graphics/prism/sources/backs_before_arms/ (copied there on its first
  run; after outfit_backs.py makes them again, delete that folder so the new ones are kept instead).

Brennan 2026-12-09 21:42 (day-40 review): Hilbert, Hilda, Nate, Rosa "There is no arms. They need arms"; Calem
"White showing in between characters arms". 22:28 (day-41): "The arms don't look like calems. They are either a black
line separating or off of the body ... Use calems for reference but find the originals first." 2026-12-10 06:06:
"Relook through the GitHub for help on the arm problem" - the original sheets are now in
graphics/prism/sources/back_sheets/.

- The arms are the artists' own: the Black/White (Barubary) and Black 2/White 2 (redblueyellow) sheets keep the
  standing pose's arm as loose pieces beside the poses (outfit_backs.py leaves loose pieces out). Hilbert and Hilda:
  an upper-arm piece and a forearm-with-fist piece; Nate and Rosa: one whole hanging arm.
- Where they go: Tebited15's Calem is Hilbert's standing pose with that arm put together, so Hilbert's pieces were
  fitted to Calem's arm (shape and outline): the upper arm's top row 3 rows under the shoulder (the first body row
  below the hair: row 48 on all four), its top right corner on the body's side; the forearm's top row on the upper
  arm's bottom row, its top right corner one pixel left of the upper arm's bottom right. The same rules put the
  other three's pieces on.
- In front of the body, so the upper arm's top sits in the shoulder (Brennan 2026-12-10 07:23, day-43 boxes on
  Hilbert's and Hilda's shoulders: "The arm is behind the shirt. Needs to be in the pocket where the shoulder would
  be."; on Rosa's: "Arm is off of body needs to be in the arm socket to look normal"; "Look at the other outfits to
  match how the arms are supposed to be placed" - Calem's arm comes out of his shoulder, in front). Rosa's is in
  front of her twin tails too.
- Calem: the white closed in between his arm and his body was the sheet's background - see-through.
- A piece's pixels left of the frame's left edge are cut off, as the sheets' own poses are (Hilbert's forearm by 2
  columns, Nate's arm by 1).
"""
import os
import sys
from collections import Counter

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = sys.argv[1]
SHEET = sys.argv[2] if len(sys.argv) > 2 else None
BACKS = os.path.join(REPO, 'pc_data/prism/backs')
SHEETS = os.path.join(REPO, 'graphics/prism/sources/back_sheets')


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def frame_w(stem):
    for line in open(os.path.join(BACKS, 'index.txt')):
        p = line.split()
        if p and p[0] == stem:
            return int(p[1])
    raise SystemExit('no ' + stem)


# outfit: sheet, panel column and row, grid width, the pieces (the panel's loose parts right of x=180, numbered in the
# order they are found: top to bottom, then left to right), the colours the arm goes in front of
ARMS = {
    'hilbert': ('bw_trainers_back_barubary.png', 0, 0, 0, [2, 1], ()),
    'hilda': ('bw_trainers_back_barubary.png', 1, 0, 0, [2, 1], ()),
    'nate': ('b2w2_trainers_back_redblueyellow.png', 0, 0, 2, [2], ()),
    'rosa': ('b2w2_trainers_back_redblueyellow.png', 1, 0, 2, [2], ('403030', '282020', '584040', '302020')),
}
ARM_TOP = 51         # the upper arm's top row: 3 below the shoulder, the first body row under the hair - row 48 on all
                     # four pictures (Hilbert's pieces fitted to Calem's arm: top at 51)


def panel(sheet, px, py, grid):
    im = np.array(Image.open(os.path.join(SHEETS, sheet)).convert('RGB'))
    x0, y0 = grid + px * (256 + grid), grid + py * (128 + grid)
    return im[y0:y0 + 128, x0:x0 + 256]


def loose_parts(p, right=180):
    p = p.astype(int)
    bg = np.array(Counter(map(tuple, p.reshape(-1, 3))).most_common(1)[0][0])
    fg = np.abs(p - bg).sum(-1) > 0
    fg[:, :right] = False
    lab, n = ndimage.label(fg, structure=np.ones((3, 3)))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        m = lab[sl] == i + 1
        if m.sum() < 15:
            continue
        a = np.zeros(m.shape + (4,), np.uint8)
        a[..., :3] = p[sl]
        a[..., 3] = m * 255
        out.append(a)
    return out


def top_right(a):
    m = a[..., 3] > 0
    for y in range(m.shape[0]):
        xs = np.nonzero(m[y])[0]
        if len(xs):
            return y, int(xs.max())


def bottom_right(a):
    m = a[..., 3] > 0
    for y in range(m.shape[0] - 1, -1, -1):
        xs = np.nonzero(m[y])[0]
        if len(xs):
            return y, int(xs.max())


def side(f, y, hair):
    """the body's left side on row y: its first pixel that is neither hair nor dark (an outline), and the outline
    just left of it (Rosa: past her twin tail, which hangs apart from her body)"""
    for x in range(f.shape[1]):
        c = tuple(int(v) for v in f[y, x, :3])
        if f[y, x, 3] and c not in hair and max(c) >= 64:
            while x > 0 and f[y, x - 1, 3] and max(f[y, x - 1, :3]) < 64:
                x -= 1
            return x


def put(out, a, X, Y, front):
    m = a[..., 3] > 0
    H, W = out.shape[:2]
    n = 0
    for (y, x) in zip(*np.nonzero(m)):
        yy, xx = y + Y, x + X
        if 0 <= yy < H and 0 <= xx < W:
            out[yy, xx] = a[y, x]           # in front of the body: its top in the shoulder (day-43 boxes)
            n += 1
    return n


def add_arm(f, stem):
    sheet, px, py, grid, ids, front = ARMS[stem]
    front = {hx(h) for h in front}
    parts = loose_parts(panel(sheet, px, py, grid))
    pieces = [parts[i] for i in ids]
    out = f.copy()
    Y = ARM_TOP
    ty, tx = top_right(pieces[0])
    X = side(f, Y + ty, front) - tx
    n = put(out, pieces[0], X, Y, front)
    where = [(X, Y)]
    if len(pieces) > 1:
        by, bx = bottom_right(pieces[0])
        fty, ftx = top_right(pieces[1])
        X2, Y2 = X + bx - 1 - ftx, Y + by - fty
        n += put(out, pieces[1], X2, Y2, front)
        where.append((X2, Y2))
    return out, n, where


def fix_calem(a):
    """the white closed in between his arm and his body (only pure white; his shirt is f8f8f0) - see-through"""
    m = (a[..., 3] > 0) & np.all(a[..., :3] == np.array((255, 255, 255), np.uint8), -1)
    a[m] = 0
    return int(m.sum())


def main():
    stems = ['calem', 'hilbert', 'hilda', 'nate', 'rosa']
    keep = os.path.join(REPO, 'graphics/prism/sources/backs_before_arms')
    os.makedirs(keep, exist_ok=True)
    before, imgs = {}, {}
    for st in stems:
        k = os.path.join(keep, 'p~%s.png' % st)
        if not os.path.exists(k):
            Image.open(os.path.join(BACKS, 'p~%s.png' % st)).save(k)
        before[st] = np.array(Image.open(k).convert('RGBA'))
        imgs[st] = before[st].copy()
    fw = frame_w('p~calem')
    print('calem: white made see-through', fix_calem(imgs['calem'][:, :fw]))
    for st in ('hilbert', 'hilda', 'nate', 'rosa'):
        fw = frame_w('p~' + st)
        out, n, where = add_arm(imgs[st][:, :fw], st)
        imgs[st][:, :fw] = out
        print(st, 'arm pixels', n, 'pieces at', where)
    for st in stems:
        Image.fromarray(imgs[st]).save(os.path.join(BACKS, 'p~%s.png' % st))
    if SHEET:
        K = 4
        rows = []
        for st in stems:
            fw = frame_w('p~' + st)
            b, a = before[st][:, :fw], imgs[st][:, :fw]
            row = Image.new('RGBA', (2 * fw * K + 20, a.shape[0] * K), (120, 200, 160, 255))
            row.alpha_composite(Image.fromarray(b).resize((fw * K, b.shape[0] * K), Image.NEAREST), (0, 0))
            row.alpha_composite(Image.fromarray(a).resize((fw * K, a.shape[0] * K), Image.NEAREST), (fw * K + 20, 0))
            rows.append(row)
        S = Image.new('RGBA', (max(r.width for r in rows), sum(r.height + 10 for r in rows)), (255, 255, 255, 255))
        y = 0
        for r in rows:
            S.alpha_composite(r, (0, y))
            y += r.height + 10
        S.save(SHEET)


if __name__ == '__main__':
    main()
