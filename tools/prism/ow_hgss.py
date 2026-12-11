#!/usr/bin/env python3
"""Project Prism: Ethan's and Lyra's Black-White overworld outfits from Dazz's HeartGold/SoulSilver rips.

usage: python3 -I tools/prism/ow_hgss.py REPO [CHECK.png]

Brennan 2026-12-06 (day-20 review, question 2 "A"): "Lyra and Ethan are the protagonist for Heartgold/soulsilver for
costumes in outfit case." - the two sheets Brennan sent on 2026-12-04 (Dazz, The Spriters Resource, "Credit Not
Required"; graphics/prism/sources/sheets/15_From_Brennan_day19/ethan_hgss_dazz.png, lyra_hgss_dazz.png) give the
walking, running, bike, surfing, field move (Poke Ball throw) and fishing frames. The sheet places them in loose
groups; each group is a box on the sheet (REGIONS) whose rows are cut where the background shows through (frames
that touch are split at their narrowest column).

Writes graphics/prism/ow/<outfit>/{normal,mach_bike,surfing,field_move,fishing}.png (full colour, the game's frame
order: S, N, W, S step 1, S step 2, N 1, N 2, W 1, W 2; fishing West, North, South x4 in 64x64) and one palette per
strip (the 15 stand-in colours, like tools/prism/ow_diegowt.py), and the empty P-mode game pictures that
tools/pc/hicolor.py fills.
Placement: 32x32 frames with the head centred at x=16 and the feet on row 29, like the other outfits; fishing:
64x64 with the head at x=32 and the feet on row 62 (the rod reaches out around them).
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

REPO = sys.argv[1]
CHECK = sys.argv[2] if len(sys.argv) > 2 else None
SRC = os.path.join(REPO, 'graphics/prism/sources/sheets/15_From_Brennan_day19')
OUT = os.path.join(REPO, 'graphics/prism/ow')

# sheet boxes (x0, y0, x1, y1). Rows: walk/run S, W, N, E (3 frames); surf one row S, W, N, E (sitting); fishing rows
# N, W, S, E (4 frames, rod out to cast); bike1: S on its own, S pedalling, W on its own, W pedalling (+2 more);
# bike2: the same for N; hm: the Poke Ball throw facing S (4 frames)
REGIONS = {
    'lyra': {'walk': (0, 0, 100, 122), 'run': (115, 0, 215, 122), 'surf': (218, 0, 332, 32), 'fish': (338, 0, 475, 140),
             'bike1': (0, 125, 160, 245), 'bike2': (0, 245, 160, 370), 'hm': (160, 300, 300, 340)},
    'ethan': {'walk': (0, 0, 75, 115), 'run': (88, 0, 160, 115), 'surf': (180, 0, 268, 30), 'fish': (280, 0, 411, 128),
              'bike1': (0, 120, 150, 235), 'bike2': (0, 235, 150, 350), 'hm': (170, 265, 300, 300)},
}


def segment(a, bg, reg, pitch=29):
    """rows of frame boxes inside reg"""
    x0, y0, x1, y1 = reg
    m = (a[y0:y1, x0:x1] != bg).any(2)
    rows = m.any(1)
    bands, y = [], 0
    while y < len(rows):
        if rows[y]:
            s = y
            while y < len(rows) and rows[y]:
                y += 1
            if y - s >= 12:
                bands.append((s, y))
        else:
            y += 1
    out = []
    for s, e in bands:
        cols = m[s:e].any(0)
        runs, x = [], 0
        while x < len(cols):
            if cols[x]:
                q = x
                while x < len(cols) and cols[x]:
                    x += 1
                if x - q >= 4:
                    runs.append((q, x))
            else:
                x += 1
        merged = []
        for r in runs:                                       # a rod piece cut off from its frame joins it again
            if merged and r[0] - merged[-1][1] <= 1 and (r[1] - r[0] < 8 or merged[-1][1] - merged[-1][0] < 8):
                merged[-1] = (merged[-1][0], r[1])
            else:
                merged.append(r)
        fr = []
        for q, x in merged:
            n = max(1, round((x - q) / pitch)) if x - q > 40 else 1
            cnt = m[s:e, q:x].sum(0)
            cuts = [q]
            for k in range(1, n):
                t = q + round(k * (x - q) / n)
                cuts.append(min(range(t - 4, t + 5), key=lambda c: cnt[c - q]))
            cuts.append(x)
            for k in range(n):
                fr.append((x0 + cuts[k], y0 + s, x0 + cuts[k + 1], y0 + e))
        out.append(fr)
    return out


def cut(img, bg, box):
    c = img.crop(box).convert('RGBA')
    px = c.load()
    for y in range(c.height):
        for x in range(c.width):
            if px[x, y][:3] == bg:
                px[x, y] = (0, 0, 0, 0)
    return c


def head(c):
    """(top row, centre column) of the head: the first row at least 6 pixels wide (a rod is 1-2), centre of the
    columns used in the 8 rows from there by 3 or more pixels"""
    a = np.array(c)[:, :, 3] > 0
    top = next(y for y in range(a.shape[0]) if a[y].sum() >= 6)
    col = a[top:top + 8].sum(0)
    xs = np.nonzero(col >= 3)[0]
    return top, (xs[0] + xs[-1] + 1) / 2.0


def place(c, size, cx, feet, bottom):
    """frame c into a size x size picture: head centre at cx, the frame's feet row (bottom) on row feet"""
    t, hx = head(c)
    f = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    f.paste(c, (int(round(cx - hx)), feet - bottom), c)
    return f


def stand_first(frames):
    """[stand, step 1, step 2]: the stand frame is the one most like the others (the two steps differ most)"""
    a = [np.array(f).astype(int) for f in frames]
    d = [sum(np.abs(a[i] - a[j]).sum() for j in range(len(a)) if j != i) for i in range(len(a))]
    s = int(np.argmin(d))
    rest = [i for i in range(len(a)) if i != s]
    if len(rest) > 2:                                        # (Ethan's bike rows have 4: keep the two most unlike)
        rest = max(((i, j) for i in rest for j in rest if i < j), key=lambda p: np.abs(a[p[0]] - a[p[1]]).sum())
    return [frames[s], frames[rest[0]], frames[rest[1]]]


def strip(frames, size=32):
    im = Image.new('RGBA', (size * len(frames), size), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        im.paste(f, (i * size, 0))
    return im


def pick_palette(count):
    """the same 15 stand-in colours rule as tools/prism/ow_diegowt.py"""
    cols = sorted(count, key=lambda c: -count[c])
    if len(cols) <= 15:
        return cols
    pal = [cols[0]]
    near = {c: sum((a - b) ** 2 for a, b in zip(c, cols[0])) for c in cols}
    while len(pal) < 15:
        c = max(cols, key=lambda c: count[c] * near[c])
        pal.append(c)
        for q in cols:
            near[q] = min(near[q], sum((a - b) ** 2 for a, b in zip(q, c)))
    return pal


def build(name):
    img = Image.open(os.path.join(SRC, name + '_hgss_dazz.png')).convert('RGB')
    a = np.array(img)
    bg = tuple(int(v) for v in a[0, 0])
    R = {k: segment(a, np.array(bg), v) for k, v in REGIONS[name].items()}
    C = {k: [[cut(img, bg, b) for b in row] for row in rows] for k, rows in R.items()}

    def row32(frames):
        bottom = max(f.height for f in frames)               # one feet row for the whole row (keeps the step bob)
        return [place(f, 32, 16, 30, bottom) for f in frames]

    def walkset(g, dirs):                                    # dirs: rows of S, N, W in this group
        s, n, w = (stand_first(row32(g[d])) for d in dirs)
        return [s[0], n[0], w[0], s[1], s[2], n[1], n[2], w[1], w[2]]

    out = {}
    out['normal'] = walkset(C['walk'], (0, 2, 1)) + walkset(C['run'], (0, 2, 1))
    b1, b2 = C['bike1'], C['bike2']
    s, w = stand_first(row32(b1[1])), stand_first(row32(b1[3][:3]))
    n = stand_first(row32(b2[1]))
    out['mach_bike'] = [s[0], n[0], w[0], s[1], s[2], n[1], n[2], w[1], w[2]]
    sv = row32(C['surf'][0])                                 # S, W, N, E
    out['surfing'] = [sv[0], sv[0], sv[2], sv[2], sv[1], sv[1]]
    hm = row32(C['hm'][0])
    out['field_move'] = [hm[0], hm[1], hm[1], hm[2], hm[3]]
    walk_h = max(f.height for f in C['walk'][0])             # head top to feet
    fish = []
    for r in (1, 0, 2):                                      # rows N, W, S on the sheet -> West, North, South
        for f in C['fish'][r]:
            t, _ = head(f)
            fish.append(place(f, 64, 32, 63, t + walk_h))
    out['fishing'] = fish
    d = os.path.join(OUT, name)
    os.makedirs(d, exist_ok=True)
    os.makedirs(os.path.join(OUT, 'game', name), exist_ok=True)
    for k, frames in out.items():
        im = strip(frames, 64 if k == 'fishing' else 32)
        im.save(os.path.join(d, k + '.png'))
        count = {}
        for p in im.getdata():
            if p[3]:
                count[p[:3]] = count.get(p[:3], 0) + 1
        pal = [(115, 197, 165)] + pick_palette(count)
        while len(pal) < 16:
            pal.append((0, 0, 0))
        with open(os.path.join(d, k + '.pal'), 'w', newline='\r\n') as fp:
            fp.write('JASC-PAL\n0100\n16\n' + ''.join('%d %d %d\n' % c for c in pal))
        flat = [v for c in pal for v in c]
        g = Image.new('P', im.size, 0)
        g.putpalette(flat + [0] * (768 - len(flat)))
        g.save(os.path.join(OUT, 'game', name, k + '.png'))
        print(name, k, im.size, len(count), 'colours')
    return out


def check(sets):
    rows = []
    for name, out in sets.items():
        for k, frames in out.items():
            size = frames[0].width
            t = Image.new('RGB', (len(frames) * (size * 3 + 6) + 140, size * 3 + 8), (232, 240, 236))
            ImageDraw.Draw(t).text((4, 4), '%s %s' % (name, k), fill=(0, 0, 0))
            for i, f in enumerate(frames):
                g = Image.new('RGBA', f.size, (255, 255, 255, 255))
                g.alpha_composite(f)
                t.paste(g.convert('RGB').resize((size * 3, size * 3), Image.NEAREST), (140 + i * (size * 3 + 6), 4))
            rows.append(t)
    W = max(r.width for r in rows)
    c = Image.new('RGB', (W, sum(r.height for r in rows)), (255, 255, 255))
    y = 0
    for r in rows:
        c.paste(r, (0, y))
        y += r.height
    c.save(CHECK)


sets = {n: build(n) for n in ('ethan', 'lyra')}
if CHECK:
    check(sets)
