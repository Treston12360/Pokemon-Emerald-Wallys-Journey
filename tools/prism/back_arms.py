#!/usr/bin/env python3
"""Project Prism: arms for the Black-White back pictures' first frame (standing), and Calem's arm gap.

usage: python3 -I tools/prism/back_arms.py REPO [SHEET.png]
  Run after tools/prism/outfit_backs.py (which writes pc_data/prism/backs/p~<outfit>.png) and before
  tools/prism/back_layers.py. Writes frame 1 of p~calem, p~hilbert, p~hilda, p~nate, p~rosa. It always starts from the
  pictures as outfit_backs.py made them, kept in graphics/prism/sources/backs_before_arms/ (copied there on its first
  run; after outfit_backs.py makes them again, delete that folder so the new ones are kept instead).

Brennan 2026-12-09 21:42 (day-40 review, boxes on the back pictures' first frame): Hilbert, Hilda, Nate, Rosa "There is
no arms. They need arms"; Calem "White showing in between characters arms".

- Calem (Tebited15's sheet): the space between his hanging arm and his body is the sheet's white background, closed in
  by the arm, so it was not taken off with the rest - it is made see-through.
- The others: the Black/White and Black 2/White 2 back sheets keep the arms as separate pieces beside the poses, and
  outfit_backs.py leaves loose pieces out, so the standing pose has none (Rosa's goes in front of her twin tails, or it would hardly show). Those sheets are not on this machine, so the
  arm comes from Tebited15's Calem, who stands in Hilbert's exact pose with his left arm hanging: his arm (shoulder to
  fist) is cut out, sized to each body (shoulder to waist), put beside the body's left side and given the outfit's own
  colours - the sleeve where they have sleeves (Hilbert long, Nate short, Rosa to the elbow, Hilda none), skin below,
  Nate's and Hilda's dark wristband. It goes behind the body and hair (only where the picture is empty).
"""
import os
import sys

import numpy as np
from PIL import Image

REPO = sys.argv[1]
SHEET = sys.argv[2] if len(sys.argv) > 2 else None
BACKS = os.path.join(REPO, 'pc_data/prism/backs')


def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def frame_w(stem):
    for line in open(os.path.join(BACKS, 'index.txt')):
        p = line.split()
        if p and p[0] == stem:
            return int(p[1])
    raise SystemExit('no ' + stem)


WHITE = hx('ffffff')
# Calem's arm: rows 47-111 of his first frame, left of the white gap / his trousers (344f72)
CALEM_SHOULDER, CALEM_WAIST, CALEM_EDGE_ROW = 46, 94, 70
CUFF_ROWS = range(90, 98)               # his jacket cuff (in his rows)
ELBOW = 80                              # his elbow row
OUTLINE = {hx(h) for h in ('202020', '383830', 'a0a0a0', '505050')}
SLEEVE = {hx('5a7aab'): 'main', hx('5888a0'): 'light', hx('285880'): 'dark', hx('203850'): 'darker',
          hx('122843'): 'darker'}
SKIN = {hx('f8d8b0'): 'main', hx('b0a098'): 'dark', hx('806860'): 'darker'}

# each outfit: shoulder row, waist row, the row its side is measured on, sleeve colours (or None), how far the sleeve
# goes ('all', 'elbow' or 'short'), skin colours, wristband colours (or None), outline, hair colours its side skips
TARGETS = {
    'hilbert': dict(shoulder=46, waist=94, sleeve={'main': '78c0e0', 'light': '5888a0', 'dark': '285880', 'darker': '203850'},
                    reach='all', skin={'main': 'f8d8b0', 'dark': 'b0a098', 'darker': '806860'},
                    band=None, outline='202020', hair=()),
    'nate': dict(shoulder=46, waist=90, sleeve={'main': '386098', 'light': '3080b0', 'dark': '284860', 'darker': '202830'},
                 reach='short', skin={'main': 'f8d0b8', 'dark': 'c09890', 'darker': '705850'},
                 band={'main': '383030', 'light': '383030', 'dark': '101010', 'darker': '101010'}, outline='101010', hair=()),
    'hilda': dict(shoulder=50, waist=90, sleeve=None, reach=None,
                  skin={'main': 'f8d8c0', 'dark': 'e0b8a0', 'darker': 'a08070'},
                  band={'main': '384040', 'light': '384040', 'dark': '080808', 'darker': '080808'}, outline='080808',
                  hair=('403028', '604830', 'b8a8a0', '989088')),
    'rosa': dict(shoulder=50, waist=84, sleeve={'main': 'b8c8e0', 'light': 'b8c8e0', 'dark': '90a0b8', 'darker': '707068'},
                 reach='elbow', skin={'main': 'f8d8c0', 'dark': 'c0a090', 'darker': '684840'},
                 band=None, outline='101010', hair=('403030', '282020'), over_hair=True),
}


def calem_arm(a):
    """(y, x, colour) of his arm in his own frame, and the column of his body's side on CALEM_EDGE_ROW"""
    pts = []
    for y in range(47, 112):
        row = a[y]
        right = 17 if y < 65 else None
        if right is None:                     # (white before fix_calem, see-through after: the same either way)
            x0 = next((x for x in range(a.shape[1]) if row[x, 3]), 0)
            for x in range(x0, 24):            # (rows where the arm still meets the body: no gap -> 17)
                if not row[x, 3] or tuple(row[x, :3]) in (WHITE, hx('344f72')):
                    right = x
                    break
        if right is None:
            right = 17
        for x in range(right):
            if row[x, 3] and tuple(row[x, :3]) not in (hx('f8f8f0'), hx('c8c0a8'), WHITE):
                pts.append((y, x, tuple(int(v) for v in row[x, :3])))
    r = a[CALEM_EDGE_ROW]
    x0 = next(x for x in range(a.shape[1]) if r[x, 3])
    gap = next(x for x in range(x0, a.shape[1]) if not r[x, 3] or tuple(r[x, :3]) == WHITE)
    edge = next(x for x in range(gap, a.shape[1]) if r[x, 3] and tuple(r[x, :3]) != WHITE)
    return pts, edge


def fix_calem(a):
    """the white closed in between his arm and his body (only pure white; his shirt is f8f8f0) - see-through"""
    m = (a[..., 3] > 0) & np.all(a[..., :3] == np.array(WHITE, np.uint8), -1)
    a[m] = 0
    return int(m.sum())


def side(a, row, hair):
    for x in range(a.shape[1]):
        if a[row, x, 3] and '%02x%02x%02x' % tuple(a[row, x, :3]) not in hair:
            return x
    return None


def add_arm(a, pts, edge, t):
    s = (t['waist'] - t['shoulder']) / float(CALEM_WAIST - CALEM_SHOULDER)
    ref = t['shoulder'] + int(round((CALEM_EDGE_ROW - CALEM_SHOULDER) * s))
    tx = side(a, ref, set(t['hair']))
    out = a.copy()
    H, W = a.shape[:2]
    # his arm sized by s (nearest), its side gap kept (3 pixels at the reference row)
    dx = tx - int(round(edge * s)) + 2
    cols = {}
    for (y, x, c) in pts:
        Y = t['shoulder'] + int(round((y - CALEM_SHOULDER) * s))
        X = int(round(x * s)) + dx
        cols.setdefault((Y, X), (y, c))
    # fill the gaps nearest sizing leaves (s < 1 only drops pixels; s = 1 keeps them all)
    placed = 0
    for (Y, X), (y, c) in cols.items():
        if not (0 <= Y < H and 0 <= X < W):
            continue
        if a[Y, X, 3] and not (t.get('over_hair') and '%02x%02x%02x' % tuple(a[Y, X, :3]) in t['hair']):
            continue                            # behind the body (and hair, but Rosa's: her tails hang behind it)
        if c in OUTLINE:
            new = hx(t['outline'])
        elif c in SKIN:
            new = hx(t['skin'][SKIN[c]])
        elif c in SLEEVE:
            shade = SLEEVE[c]
            if y in CUFF_ROWS and t['band']:
                new = hx(t['band'][shade])
            elif y in CUFF_ROWS and t['reach'] == 'all':
                new = hx(t['sleeve'][shade])
            elif t['sleeve'] and (t['reach'] == 'all' or (t['reach'] == 'short' and y < ELBOW - 6) or
                                  (t['reach'] == 'elbow' and y < ELBOW + 2)):
                new = hx(t['sleeve'][shade])
            else:
                new = hx(t['skin'][{'main': 'main', 'light': 'main', 'dark': 'dark', 'darker': 'darker'}[shade]])
        else:
            continue
        out[Y, X, :3] = new
        out[Y, X, 3] = 255
        placed += 1
    # its own outline where it meets the background (sizing it down drops some of his outline pixels)
    new = np.any(a != out, -1)
    ol = np.array(hx(t['outline']), np.uint8)
    edge_px = []
    for (Y, X) in np.argwhere(new):
        for (dy, dx2) in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = (Y + dy, X + dx2)
            if not (0 <= q[0] < H and 0 <= q[1] < W) or out[q[0], q[1], 3] == 0 or (
                    not new[q] and '%02x%02x%02x' % tuple(out[q][:3]) in t['hair']):
                edge_px.append((Y, X))
                break
    for (Y, X) in edge_px:
        out[Y, X, :3] = ol
    return out, placed


def main():
    stems = ['calem', 'hilbert', 'hilda', 'nate', 'rosa']
    keep = os.path.join(REPO, 'graphics/prism/sources/backs_before_arms')
    os.makedirs(keep, exist_ok=True)
    imgs = {}
    for st in stems:
        k = os.path.join(keep, 'p~%s.png' % st)
        if not os.path.exists(k):
            Image.open(os.path.join(BACKS, 'p~%s.png' % st)).save(k)
        imgs[st] = np.array(Image.open(k).convert('RGBA'))
    cw = frame_w('p~calem')
    calem1 = imgs['calem'][:, :cw].copy()
    pts, edge = calem_arm(calem1)
    print('calem arm', len(pts), 'pixels, side at', edge)
    n = fix_calem(imgs['calem'][:, :cw])
    print('calem: white made see-through', n)
    for st in ('hilbert', 'hilda', 'nate', 'rosa'):
        fw = frame_w('p~' + st)
        f1 = imgs[st][:, :fw]
        t = TARGETS[st]
        out, placed = add_arm(f1, pts, edge, t)   # (only on empty pixels: a second run adds nothing)
        imgs[st][:, :fw] = out
        print(st, 'arm pixels', placed)
    before = {st: np.array(Image.open(os.path.join(keep, 'p~%s.png' % st)).convert('RGBA')) for st in stems}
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
