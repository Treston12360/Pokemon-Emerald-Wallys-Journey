#!/usr/bin/env python3
"""Project Prism: side-by-side mock-ups of the sprite options for a few Pokemon (still sheet + animated video frames).

usage: mockup_options.py REPO POKEAPI_DIR SMOGON_DIR OUTDIR
  REPO        the game repository (graphics/pokemon/<species>/)
  POKEAPI_DIR a sparse clone of github.com/PokeAPI/sprites (Gen 5 Black/White sprites, 96x96, + animated GIFs)
  SMOGON_DIR  a sparse clone of github.com/smogon/sprites (src/models: 3D-model animated GIFs; src/sprites/gen5)
Columns: Now (the game's current front sprite) | A: Black/White style | B: 3D-model animation | C: the current sprite
sharpened (Scale3x, no new art) | D: Pokemon HOME render (512x512 official 3D render, PokeAPI other/home, still).
Pixel art is scaled by whole numbers (nearest), never smoothed; renders (B, D) are scaled smoothly (Lanczos).
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageSequence

REPO, PAPI, SMOG, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
MONS = [  # (game folder, national dex, Showdown name)
    ('ralts', 280, 'ralts'), ('gardevoir', 282, 'gardevoir'), ('corviknight', 823, 'corviknight'),
    ('sprigatito', 906, 'sprigatito')]
CELL = 300
NCOL = 5
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
except Exception:
    FONT = SMALL = ImageFont.load_default()

def load_pal(path):
    """a JASC-PAL file (the game's normal.pal): the colours the game really uses (a sprite PNG's own palette
    may be another one, e.g. a back.png carrying the shiny colours)"""
    lines = open(path).read().split()
    n = int(lines[2])
    return [int(v) for v in lines[3:3 + 3 * n]]

def game_front(folder):
    d = os.path.join(REPO, 'graphics/pokemon', folder)
    p = os.path.join(d, 'anim_front.png') if os.path.exists(os.path.join(d, 'anim_front.png')) else os.path.join(d, 'front.png')
    im = Image.open(p)
    frames = [im.crop((0, 0, 64, 64))]
    if im.size[1] >= 128:
        frames.append(im.crop((0, 64, 64, 128)))
    out = []
    pal = os.path.join(d, 'normal.pal')
    for f in frames:
        f = f.convert('P') if f.mode != 'P' else f
        if os.path.exists(pal):
            f.putpalette(load_pal(pal))
        f.info['transparency'] = 0
        out.append(f.convert('RGBA'))
    return out

def gif_frames(path):
    im = Image.open(path)
    fr, durs = [], []
    for f in ImageSequence.Iterator(im):
        fr.append(f.convert('RGBA'))
        durs.append(max(20, f.info.get('duration', 100)))
    return fr, durs

def scale3x(im):
    """Scale3x (AdvMAME3x): sharpens edges of pixel art by 3, using only the sprite's own pixels."""
    w, h = im.size
    src = im.load()
    out = Image.new('RGBA', (w * 3, h * 3))
    dst = out.load()
    def P(x, y):
        return src[min(max(x, 0), w - 1), min(max(y, 0), h - 1)]
    for y in range(h):
        for x in range(w):
            A, B, C = P(x - 1, y - 1), P(x, y - 1), P(x + 1, y - 1)
            D, E, F = P(x - 1, y), P(x, y), P(x + 1, y)
            G, H, I = P(x - 1, y + 1), P(x, y + 1), P(x + 1, y + 1)
            if B != H and D != F:
                e0 = D if D == B else E
                e1 = B if (D == B and E != C) or (B == F and E != A) else E
                e2 = F if B == F else E
                e3 = D if (D == B and E != G) or (D == H and E != A) else E
                e5 = F if (B == F and E != I) or (H == F and E != C) else E
                e6 = D if D == H else E
                e7 = H if (D == H and E != I) or (H == F and E != G) else E
                e8 = F if H == F else E
                vals = (e0, e1, e2, e3, E, e5, e6, e7, e8)
            else:
                vals = (E,) * 9
            for k, v in enumerate(vals):
                dst[x * 3 + k % 3, y * 3 + k // 3] = v
    return out

def bbox_union(frames):
    b = None
    for f in frames:
        bb = f.getbbox()
        if bb is None:
            continue
        b = bb if b is None else (min(b[0], bb[0]), min(b[1], bb[1]), max(b[2], bb[2]), max(b[3], bb[3]))
    return b

def fit(frames, pixel, target=230):
    """crop all frames to their common box; scale so the box is about `target` px tall (whole numbers for pixel art)"""
    b = bbox_union(frames)
    fr = [f.crop(b) for f in frames]
    w, h = fr[0].size
    if pixel:
        s = max(1, round(target / max(w, h)))
        return [f.resize((w * s, h * s), Image.NEAREST) for f in fr]
    s = target / max(w, h)
    return [f.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS) for f in fr]

def cell(sprite, label, sub):
    c = Image.new('RGBA', (CELL, CELL + 56), (236, 240, 232, 255))
    d = ImageDraw.Draw(c)
    if sprite is not None:
        x = (CELL - sprite.size[0]) // 2
        y = CELL - 24 - sprite.size[1]
        c.alpha_composite(sprite, (x, max(0, y)))
    else:
        d.text((CELL // 2 - 60, CELL // 2), 'none found', fill=(150, 60, 60), font=FONT)
    d.rectangle((0, CELL, CELL, CELL + 56), fill=(40, 44, 52, 255))
    d.text((10, CELL + 4), label, fill=(255, 255, 255), font=FONT)
    d.text((10, CELL + 32), sub, fill=(200, 205, 210), font=SMALL)
    return c

rows = []
anim = []  # per row: list of (frames, durations) per column
for folder, dex, sd in MONS:
    now = game_front(folder)
    bw_png = os.path.join(PAPI, 'sprites/pokemon/versions/generation-v/black-white/%d.png' % dex)
    bw_gif = os.path.join(PAPI, 'sprites/pokemon/versions/generation-v/black-white/animated/%d.gif' % dex)
    model = os.path.join(SMOG, 'src/models/s%s.gif' % sd)
    cols = []
    nowf = fit(now, True)
    cols.append((nowf, [500] * len(nowf), 'Now', '64x64, %d frame%s' % (len(now), 's' if len(now) > 1 else '')))
    if os.path.exists(bw_gif):
        f, dd = gif_frames(bw_gif)
        cols.append((fit(f, True), dd, 'A: Black/White style', '96x96, %d frames' % len(f)))
    elif os.path.exists(bw_png):
        cols.append((fit([Image.open(bw_png).convert('RGBA')], True), [500], 'A: Black/White style', '96x96, not animated'))
    else:
        cols.append(([None], [500], 'A: Black/White style', ''))
    if os.path.exists(model):
        f, dd = gif_frames(model)
        cols.append((fit(f, False), dd, 'B: 3D-model animation', '%dx%d, %d frames' % (f[0].size + (len(f),))))
    else:
        cols.append(([None], [500], 'B: 3D-model animation', ''))
    sharp = [scale3x(f) for f in now]
    cols.append((fit(sharp, True), [500] * len(sharp), 'C: current, sharpened', 'Scale3x, no new art'))
    home = os.path.join(PAPI, 'sprites/pokemon/other/home/%d.png' % dex)
    if os.path.exists(home):
        cols.append((fit([Image.open(home).convert('RGBA')], False), [500], 'D: HOME 3D render', '512x512, not animated'))
    else:
        cols.append(([None], [500], 'D: HOME 3D render', ''))
    anim.append(cols)
    row = Image.new('RGBA', (CELL * NCOL + 10 * (NCOL - 1), CELL + 56), (255, 255, 255, 255))
    for i, (fr, dd, lab, sub) in enumerate(cols):
        row.alpha_composite(cell(fr[0], lab, sub), (i * (CELL + 10), 0))
    rows.append(row)

sheet = Image.new('RGBA', (CELL * NCOL + 10 * (NCOL - 1), len(rows) * (CELL + 66)), (255, 255, 255, 255))
for i, r in enumerate(rows):
    sheet.alpha_composite(r, (0, i * (CELL + 66)))
sheet.convert('RGB').save(os.path.join(OUT, 'prism_options_sheet.png'))

# video frames: 8 seconds at 30 fps, every column playing its own animation at its own timing
os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
FPS, SECS = 30, 8
for t in range(FPS * SECS):
    ms = t * 1000 // FPS
    sheetf = Image.new('RGBA', sheet.size, (255, 255, 255, 255))
    for ri, cols in enumerate(anim):
        for ci, (fr, dd, lab, sub) in enumerate(cols):
            total = sum(dd)
            m = ms % total
            k = 0
            while m >= dd[k]:
                m -= dd[k]
                k += 1
            sheetf.alpha_composite(cell(fr[k], lab, sub), (ci * (CELL + 10), ri * (CELL + 66)))
    sheetf.convert('RGB').save(os.path.join(OUT, 'frames', '%04d.png' % t))
print('ok')
