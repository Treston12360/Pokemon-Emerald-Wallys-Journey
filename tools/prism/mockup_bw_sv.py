#!/usr/bin/env python3
"""Project Prism: the three sprite styles Brennan wants as a toggle - Now / Black-White / Scarlet-Violet - front and
back, still sheet + animated video, and drawn into a real 3D battle screenshot (Brennan 2026-11-29 16:05).

usage: mockup_bw_sv.py REPO POKEAPI_DIR NOW.png CLEAN.png OUTDIR
  REPO        the game repository (graphics/pokemon/<folder>/anim_front.png, back.png, normal.pal)
  POKEAPI_DIR sparse clone of github.com/PokeAPI/sprites:
                versions/generation-v/black-white/{,back/,animated/,animated/back/}<dex>.{png,gif}  (96x96)
                versions/generation-ix/scarlet-violet/{,back/}<dex>.webp  (512x512 animated WebP, 30 fps)
  NOW/CLEAN   the battle shots from prism_battle.txt (with / without the Pokemon pictures; see README)
Outputs: bw_sv_sheet.png + sheet_frames/ (video), battle_<style>.png, battle_frames/ (video: Now, BW, SV in turn),
closeups_bw_sv.png.

Sizes: every style is drawn at the height of the game's own sprite of that Pokemon (Scarlet/Violet renders fill
their 512x512 frame whatever the Pokemon's size, so the game's sprite gives the size). New styles at their true
shape (Brennan 16:0x); "Now" as the game draws it today (8 x 6.75 at 1920x1080). Pixel art: nearest pixel;
renders: smooth (Lanczos).
"""
import sys, os, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageSequence

REPO, PAPI, NOWP, CLEANP, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
BW = os.path.join(PAPI, 'sprites/pokemon/versions/generation-v/black-white')
SV = os.path.join(PAPI, 'sprites/pokemon/versions/generation-ix/scarlet-violet')
MONS = [('ralts', 280), ('gardevoir', 282), ('zangoose', 335), ('corviknight', 823), ('sprigatito', 906)]
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
    BIG = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
except Exception:
    FONT = SMALL = BIG = ImageFont.load_default()

def load_pal(path):
    v = open(path).read().split()
    return [int(x) for x in v[3:3 + 3 * int(v[2])]]

def game_sprite(folder, back=False):
    d = os.path.join(REPO, 'graphics/pokemon', folder)
    p = os.path.join(d, 'back.png' if back else ('anim_front.png' if os.path.exists(os.path.join(d, 'anim_front.png')) else 'front.png'))
    im = Image.open(p)
    frames = [im.crop((0, 0, 64, 64))] + ([im.crop((0, 64, 64, 128))] if im.size[1] >= 128 and not back else [])
    out = []
    for f in frames:
        f = f.convert('P') if f.mode != 'P' else f
        f.putpalette(load_pal(os.path.join(d, 'normal.pal')))
        f.info['transparency'] = 0
        out.append(f.convert('RGBA'))
    return out, [500] * len(out)

def gif(path):
    fr, du = [], []
    for f in ImageSequence.Iterator(Image.open(path)):
        fr.append(f.convert('RGBA')); du.append(max(20, f.info.get('duration', 100)))
    return fr, du

def webp(path):
    """animated WebP: frames + each frame's duration (read from the ANMF chunks; PIL does not give them)"""
    data = open(path, 'rb').read()
    durs, i = [], 12
    while i + 8 <= len(data):
        tag, n = data[i:i + 4], struct.unpack('<I', data[i + 4:i + 8])[0]
        if tag == b'ANMF':
            p = data[i + 8:i + 24]
            durs.append(p[12] | p[13] << 8 | p[14] << 16)
        i += 8 + n + (n & 1)
    im = Image.open(path)
    fr = []
    for k in range(getattr(im, 'n_frames', 1)):
        im.seek(k); fr.append(im.convert('RGBA'))
    if len(durs) != len(fr):
        durs = [33] * len(fr)
    return fr, [max(16, d) for d in durs]

def style(folder, dex, which, back):
    """(frames, durations, pixel-art?, note) or None if this style has no sprite of it"""
    if which == 'now':
        f, d = game_sprite(folder, back)
        return f, d, True, '64x64, %d frame%s' % (len(f), 's' if len(f) > 1 else '')
    if which == 'bw':
        sub = 'back/' if back else ''
        a = os.path.join(BW, 'animated', sub + '%d.gif' % dex)
        if os.path.exists(a):
            f, d = gif(a)
            return f, d, True, '96x96, %d frames' % len(f)
        s = os.path.join(BW, sub + '%d.png' % dex)
        if os.path.exists(s):
            return [Image.open(s).convert('RGBA')], [1000], True, '96x96, NOT animated'
        return None
    p = os.path.join(SV, ('back/' if back else '') + '%d.webp' % dex)
    if os.path.exists(p):
        f, d = webp(p)
        return f, d, False, '512x512, %d frames' % len(f)
    return None

def union(frames):
    b = None
    for f in frames:
        x = f.getbbox()
        if x:
            b = x if b is None else (min(b[0], x[0]), min(b[1], x[1]), max(b[2], x[2]), max(b[3], x[3]))
    return b

def fit(frames, pixel, target_h, stretch=1.0):
    """all frames cropped to their common box, scaled so the box is target_h tall (stretch: sideways factor)"""
    b = union(frames)
    fr = [f.crop(b) for f in frames]
    w, h = fr[0].size
    k = target_h / h
    tw = max(1, round(w * k * stretch))
    return [f.resize((tw, target_h), Image.NEAREST if pixel else Image.LANCZOS) for f in fr]

def pick(frames, durs, ms):
    m = ms % sum(durs); k = 0
    while m >= durs[k]:
        m -= durs[k]; k += 1
    return frames[k]

# ---------------------------------------------------------------- sheet: rows Pokemon, columns front x3 + back x3
CELL, LABH = 300, 56
COLS = [('now', False, 'Now - front'), ('bw', False, 'Black/White - front'), ('sv', False, 'Scarlet/Violet - front'),
        ('now', True, 'Now - back'), ('bw', True, 'Black/White - back'), ('sv', True, 'Scarlet/Violet - back')]
rows = []
for folder, dex in MONS:
    gf = game_sprite(folder)[0]; gb = game_sprite(folder, True)[0]
    hf = (union(gf)[3] - union(gf)[1]) * 4; hb = (union(gb)[3] - union(gb)[1]) * 4   # the game's sprite at 4x
    cols = []
    for which, back, lab in COLS:
        st = style(folder, dex, which, back)
        if st is None:
            cols.append(None); continue
        f, d, pix, note = st
        cols.append((fit(f, pix, hb if back else hf), d, lab, note))
    rows.append((folder, cols))

def cell(sprite, lab, note, missing=False):
    c = Image.new('RGBA', (CELL, CELL + LABH), (236, 240, 232, 255))
    dr = ImageDraw.Draw(c)
    if sprite is not None:
        s = sprite
        if s.width > CELL - 10 or s.height > CELL - 30:
            r = min((CELL - 10) / s.width, (CELL - 30) / s.height)
            s = s.resize((max(1, int(s.width * r)), max(1, int(s.height * r))), Image.LANCZOS)
        c.alpha_composite(s, ((CELL - s.width) // 2, max(0, CELL - 20 - s.height)))
    if missing:
        dr.text((20, CELL // 2 - 10), 'none in this style', fill=(170, 50, 50), font=FONT)
    dr.rectangle((0, CELL, CELL, CELL + LABH), fill=(40, 44, 52, 255))
    dr.text((10, CELL + 4), lab, fill=(255, 255, 255), font=FONT)
    dr.text((10, CELL + 32), note, fill=(200, 205, 210), font=SMALL)
    return c

SW, SH = 6 * CELL + 5 * 10, len(rows) * (CELL + LABH + 10)
def sheet_at(ms):
    s = Image.new('RGBA', (SW, SH), (255, 255, 255, 255))
    for r, (folder, cols) in enumerate(rows):
        for c, col in enumerate(cols):
            lab = COLS[c][2]
            img = cell(None, lab, folder, True) if col is None else cell(pick(col[0], col[1], ms), lab, folder.title() + ': ' + col[3])
            s.alpha_composite(img, (c * (CELL + 10), r * (CELL + LABH + 10)))
    return s.convert('RGB')
sheet_at(0).save(os.path.join(OUT, 'bw_sv_sheet.png'))
os.makedirs(os.path.join(OUT, 'sheet_frames'), exist_ok=True)
for t in range(30 * 8):
    sheet_at(t * 1000 // 30).save(os.path.join(OUT, 'sheet_frames', '%04d.png' % t))

# ---------------------------------------------------------------- battle: Gardevoir (foe) vs Zangoose (player's)
now = Image.open(NOWP).convert('RGB'); clean = Image.open(CLEANP).convert('RGB')
W, H = now.size
SX, SY = W / 240.0, H / 160.0
TEXTBOX_Y = int(round(112 * SY))
diff = np.abs(np.asarray(now).astype(int) - np.asarray(clean).astype(int)).max(axis=2) > 60
# the player's Pokemon today (real pixels from the screenshot): its region
pm = np.zeros_like(diff); pm[int(48 * SY):TEXTBOX_Y, int(26 * SX):int(112 * SX)] = diff[int(48 * SY):TEXTBOX_Y, int(26 * SX):int(112 * SX)]
ys, xs = np.nonzero(pm); PLY = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
player_now = np.asarray(now.convert('RGBA')).copy(); player_now[~pm] = 0
player_now = Image.fromarray(player_now, 'RGBA')
# the foe: where the game puts a standing Pokemon (opponent's sprite centre x 176, y 40 + frontPicYOffset; Gardevoir: 0)
FOE_FOLDER, FOE_DEX, FOE_YOFF = 'gardevoir', 282, 0
PLY_FOLDER, PLY_DEX = 'zangoose', 335
gfoe = game_sprite(FOE_FOLDER)[0][0]
canvas_x, canvas_y = (176 - 32) * SX, (40 + FOE_YOFF - 32) * SY
gb = gfoe.getbbox()
FOE = (round(canvas_x + gb[0] * SX), round(canvas_y + gb[1] * SY), round(canvas_x + gb[2] * SX), round(canvas_y + gb[3] * SY))
gback = game_sprite(PLY_FOLDER, True)[0][0]; bb = gback.getbbox()
PLY_H = round((bb[3] - bb[1]) * SY)       # the game's back sprite's height on screen (it runs under the text box)
PLY_CX = (PLY[0] + PLY[2]) // 2

def battle_frame(which, ms):
    img = clean.convert('RGBA')
    if which == 'now':
        img.alpha_composite(player_now)
        a = gfoe.crop(gb); a = a.resize((FOE[2] - FOE[0], FOE[3] - FOE[1]), Image.NEAREST)
        img.alpha_composite(a, (FOE[0], FOE[1]))
    else:
        b = style(PLY_FOLDER, PLY_DEX, which, True)
        f = fit(b[0], b[2], PLY_H)  # true shape
        fr = pick(f, b[1], ms)
        img.alpha_composite(fr, (PLY_CX - fr.width // 2, PLY[1]))
        s = style(FOE_FOLDER, FOE_DEX, which, False)
        f = fit(s[0], s[2], FOE[3] - FOE[1])
        fr = pick(f, s[1], ms)
        cx = (FOE[0] + FOE[2]) // 2
        img.alpha_composite(fr, (cx - fr.width // 2, FOE[3] - fr.height))
    img.paste(clean.crop((0, TEXTBOX_Y, W, H)), (0, TEXTBOX_Y))
    return img.convert('RGB')

# style cache (decoding 512x512 WebPs every frame is slow)
_cache = {}
_style = style
def style(folder, dex, which, back):
    k = (folder, dex, which, back)
    if k not in _cache:
        _cache[k] = _style(folder, dex, which, back)
    return _cache[k]
_fit = fit
_fcache = {}
def fit(frames, pixel, target_h, stretch=1.0):
    k = (id(frames), pixel, target_h, stretch)
    if k not in _fcache:
        _fcache[k] = _fit(frames, pixel, target_h, stretch)
    return _fcache[k]

LABELS = {'now': 'Now (the game today)', 'bw': 'Black/White', 'sv': 'Scarlet/Violet'}
shots = {}
for w in ('now', 'bw', 'sv'):
    shots[w] = battle_frame(w, 0)
    shots[w].save(os.path.join(OUT, 'battle_%s.png' % w))
# close-ups (foe and player's Pokemon, 2x nearest)
fbox = (FOE[0] - 120, FOE[1] - 40, FOE[2] + 120, FOE[3] + 60)
pbox = (PLY[0] - 60, PLY[1] - 40, PLY[2] + 60, TEXTBOX_Y)
parts = []
for w in ('now', 'bw', 'sv'):
    a = shots[w].crop(fbox); a = a.resize((a.width * 2 // 2, a.height * 2 // 2), Image.NEAREST)
    p = shots[w].crop(pbox)
    col = Image.new('RGB', (max(a.width, p.width), 60 + a.height + 10 + p.height), (255, 255, 255))
    dr = ImageDraw.Draw(col); dr.rectangle((0, 0, col.width, 60), fill=(40, 44, 52)); dr.text((14, 12), LABELS[w], fill=(255, 255, 255), font=BIG)
    col.paste(a, (0, 60)); col.paste(p, (0, 70 + a.height))
    parts.append(col)
cu = Image.new('RGB', (sum(p.width for p in parts) + 20, max(p.height for p in parts)), (255, 255, 255))
x = 0
for p in parts:
    cu.paste(p, (x, 0)); x += p.width + 10
cu.save(os.path.join(OUT, 'closeups_bw_sv.png'))
# video: 4 s each - Now, Black/White, Scarlet/Violet - with the style's name in a banner
os.makedirs(os.path.join(OUT, 'battle_frames'), exist_ok=True)
n = 0
for w in ('now', 'bw', 'sv'):
    for t in range(30 * 4):
        im = battle_frame(w, t * 1000 // 30)
        dr = ImageDraw.Draw(im)
        dr.rectangle((W // 2 - 260, 8, W // 2 + 260, 62), fill=(40, 44, 52))
        dr.text((W // 2 - 240, 14), LABELS[w], fill=(255, 255, 255), font=BIG)
        im.save(os.path.join(OUT, 'battle_frames', '%04d.png' % n)); n += 1
print('foe box', FOE, 'player box', PLY, 'player height', PLY_H)
