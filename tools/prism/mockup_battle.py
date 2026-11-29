#!/usr/bin/env python3
"""Project Prism: in-game mock-ups of other sprite art, drawn into a real 3D battle screenshot.

usage: mockup_battle.py NOW.png CLEAN.png REPO POKEAPI_DIR OUTDIR FRONT_FOLDER FRONT_DEX BACK_FOLDER BACK_DEX
  NOW.png    a "winshot" of a battle as the game draws it today (test script tools/prism/prism_battle.txt)
  CLEAN.png  the same frame with both Pokemon pictures hidden (script command "battlerhide 1" / "battlerhide 0")
  REPO       the game repository (graphics/pokemon/<folder>/anim_front.png, back.png)
  POKEAPI_DIR a sparse clone of github.com/PokeAPI/sprites (Black/White 96x96 front/back + animated, HOME 512x512)
  FRONT_* / BACK_*  the foe's and the player's Pokemon: game folder name and national dex number

Where each picture is and how big it is drawn comes from NOW vs CLEAN (the pixels that differ), measured against
the game's own sprite: the game draws its 240x160 battle picture stretched to the window (at 1920x1080: 8 x 6.75
screen pixels a game pixel). A replacement is drawn at the same height on screen, the same stretch, the same place
(foe: same feet line; player's Pokemon: same top), under the battle's text box. Pixel art is scaled by nearest
pixel (as the game does), renders smoothly (Lanczos).
Outputs: battle_<option>.png (1920x1080), battle_A_trueshape.png + closeups_A_stretch_vs_true.png (option A without the
sideways stretch), closeups_foe/closeups_player.png (the foe and the player's Pokemon, 2x, all options side by
side), anim_A/ frames for a short video of option A animating in the battle.
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageSequence

NOW, CLEAN, REPO, PAPI, OUT, FF, FDEX, BF, BDEX = sys.argv[1:10]
FDEX, BDEX = int(FDEX), int(BDEX)
os.makedirs(OUT, exist_ok=True)
now = Image.open(NOW).convert('RGB')
clean = Image.open(CLEAN).convert('RGB')
W, H = now.size
SX, SY = W / 240.0, H / 160.0          # screen pixels per game pixel (the game stretches its 240x160 layer)
TEXTBOX_Y = int(round(112 * SY))       # the battle text box's top (GBA y 112): drawn over the Pokemon
d = np.abs(np.asarray(now).astype(int) - np.asarray(clean).astype(int)).max(axis=2) > 60

def bbox(mask):
    ys, xs = np.nonzero(mask)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1

# the foe stands in the upper right of the GBA screen, the player's Pokemon in the lower left
m = np.zeros_like(d); y0, y1, x0, x1 = int(8 * SY), int(64 * SY), int(140 * SX), int(210 * SX)
m[y0:y1, x0:x1] = d[y0:y1, x0:x1]
FOE = bbox(m)
m = np.zeros_like(d); y0, y1, x0, x1 = int(48 * SY), TEXTBOX_Y, int(26 * SX), int(112 * SX)
m[y0:y1, x0:x1] = d[y0:y1, x0:x1]
PLY = bbox(m)
# the foe's shadow (the game's own, under a floating Pokemon), copied from NOW
m = np.zeros_like(d); y0, y1 = FOE[3] + 20, FOE[3] + int(16 * SY)
m[y0:y1, FOE[0]:FOE[2]] = d[y0:y1, FOE[0]:FOE[2]]
SHADOW = m

def load_pal(path):
    """a JASC-PAL file (the game's normal.pal): the colours the game really uses (a sprite PNG's own palette
    may be another one, e.g. a back.png carrying the shiny colours)"""
    lines = open(path).read().split()
    n = int(lines[2])
    return [int(v) for v in lines[3:3 + 3 * n]]

def gba_sprite(path, frame=0):
    im = Image.open(path)
    pal = os.path.join(os.path.dirname(path), 'normal.pal')
    if im.size[1] > 64:
        im = im.crop((0, 64 * frame, 64, 64 * frame + 64))
    im = im.convert('P') if im.mode != 'P' else im
    if os.path.exists(pal):
        im.putpalette(load_pal(pal))
    im.info['transparency'] = 0
    return im.convert('RGBA')

def rgba(path):
    return Image.open(path).convert('RGBA')

def gif(path):
    fr, du = [], []
    for f in ImageSequence.Iterator(Image.open(path)):
        fr.append(f.convert('RGBA')); du.append(max(20, f.info.get('duration', 100)))
    return fr, du

def scale3x(im):
    w, h = im.size; s = im.load(); out = Image.new('RGBA', (w * 3, h * 3)); o = out.load()
    P = lambda x, y: s[min(max(x, 0), w - 1), min(max(y, 0), h - 1)]
    for y in range(h):
        for x in range(w):
            A, B, C, D, E, F, G, Hh, I = (P(x-1, y-1), P(x, y-1), P(x+1, y-1), P(x-1, y), P(x, y), P(x+1, y),
                                          P(x-1, y+1), P(x, y+1), P(x+1, y+1))
            if B != Hh and D != F:
                v = (D if D == B else E, B if (D == B and E != C) or (B == F and E != A) else E, F if B == F else E,
                     D if (D == B and E != G) or (D == Hh and E != A) else E, E,
                     F if (B == F and E != I) or (Hh == F and E != C) else E, D if D == Hh else E,
                     Hh if (D == Hh and E != I) or (Hh == F and E != G) else E, F if Hh == F else E)
            else:
                v = (E,) * 9
            for k, c in enumerate(v):
                o[x * 3 + k % 3, y * 3 + k // 3] = c
    return out

STRETCH = [SX / SY]   # sideways stretch of replacement art: the game's own, or 1.0 for the true shape

def place(base, art, box_screen, pixel, anchor, ref_box_art=None):
    """draw `art` (cropped to its own box, or to ref_box_art for every frame of an animation) so its box is
    box_screen's height (game stretch kept), centred on box_screen, feet (anchor 'bottom') or top ('top') aligned"""
    bb = ref_box_art or art.getbbox()
    a = art.crop(bb)
    bw, bh = a.size
    th = box_screen[3] - box_screen[1]
    k = th / bh                     # screen pixels (vertical) per art pixel
    tw = max(1, round(bw * k * STRETCH[0]))
    a = a.resize((tw, th), Image.NEAREST if pixel else Image.LANCZOS)
    cx = (box_screen[0] + box_screen[2]) // 2
    x = cx - tw // 2
    y = box_screen[3] - th if anchor == 'bottom' else box_screen[1]
    base.alpha_composite(a, (x, y))

# PLY's box is cut by the text box: the back sprite's visible part is what we match, so we scale by the game
# sprite's box width instead and let the rest run under the text box.
def place_back_by_width(base, art, pixel, ref=None):
    bb = ref or art.getbbox(); a = art.crop(bb); bw, bh = a.size
    k = (PLY[2] - PLY[0]) / bw / (SX / SY)   # vertical screen px per art px (the game's stretch sets the size)
    th = max(1, round(bh * k)); tw = max(1, round(bw * k * STRETCH[0]))
    a = a.resize((tw, th), Image.NEAREST if pixel else Image.LANCZOS)
    base.alpha_composite(a, ((PLY[0] + PLY[2]) // 2 - tw // 2, PLY[1]))

def compose2(front, back, fpix, bpix, fref=None, bref=None):
    img = clean.convert('RGBA')
    sh = np.asarray(now.convert('RGBA')).copy(); sh[~SHADOW] = 0
    img.alpha_composite(Image.fromarray(sh, 'RGBA'))
    place_back_by_width(img, back, bpix, bref)
    place(img, front, FOE, fpix, 'bottom', fref)
    img.paste(clean.crop((0, TEXTBOX_Y, W, H)), (0, TEXTBOX_Y))
    return img.convert('RGB')

bwdir = os.path.join(PAPI, 'sprites/pokemon/versions/generation-v/black-white')
g_front = gba_sprite(os.path.join(REPO, 'graphics/pokemon', FF, 'anim_front.png'))
g_back = gba_sprite(os.path.join(REPO, 'graphics/pokemon', BF, 'back.png'))
bw_front = rgba(os.path.join(bwdir, '%d.png' % FDEX))
bw_back = rgba(os.path.join(bwdir, 'back/%d.png' % BDEX))
home_front = rgba(os.path.join(PAPI, 'sprites/pokemon/other/home/%d.png' % FDEX))

def smooth(im):
    """C: the current art only, its edges smoothed: Scale3x twice (9x), then drawn smoothly"""
    return scale3x(scale3x(im))

shots = {
    'now': now,
    'A_blackwhite': compose2(bw_front, bw_back, True, True),
    'C_smoothed': compose2(smooth(g_front), smooth(g_back), False, False),
    'D_home': compose2(home_front, bw_back, False, True),
    'AC_blackwhite_smoothed': compose2(smooth(bw_front), smooth(bw_back), False, False),
}
labels = {'now': 'Now (the game today)', 'A_blackwhite': 'A: Black/White style',
          'C_smoothed': 'C: current art, edges smoothed', 'D_home': 'D: HOME render (front only)',
          'AC_blackwhite_smoothed': 'A+C: Black/White, edges smoothed'}
for k, im in shots.items():
    im.save(os.path.join(OUT, 'battle_%s.png' % k))

# option A at its true shape (not stretched sideways like the game's battle picture), beside the stretched one
STRETCH[0] = 1.0
true_a = compose2(bw_front, bw_back, True, True)
true_a.save(os.path.join(OUT, 'battle_A_trueshape.png'))
STRETCH[0] = SX / SY
try:
    F2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
except Exception:
    F2 = ImageFont.load_default()
pairs = [('A: stretched like the battle today (8 x 6.75)', shots['A_blackwhite']), ('A: true shape (6.75 x 6.75)', true_a)]
boxes = [(FOE[0] - 60, FOE[1] - 40, FOE[0] + 420, FOE[1] + 380), (PLY[0] - 40, PLY[1] - 30, PLY[0] + 440, PLY[1] + 330)]
rows = []
for lab, im in pairs:
    parts = [im.crop(b).resize(((b[2] - b[0]) * 2, (b[3] - b[1]) * 2), Image.NEAREST) for b in boxes]
    w = sum(p.width for p in parts) + 10; h = max(p.height for p in parts)
    row = Image.new('RGB', (w, h + 60), (255, 255, 255))
    ImageDraw.Draw(row).rectangle((0, 0, w, 60), fill=(40, 44, 52)); ImageDraw.Draw(row).text((14, 12), lab, fill=(255, 255, 255), font=F2)
    x = 0
    for p_ in parts:
        row.paste(p_, (x, 60)); x += p_.width + 10
    rows.append(row)
cmp_ = Image.new('RGB', (rows[0].width, sum(r.height for r in rows) + 10), (255, 255, 255))
cmp_.paste(rows[0], (0, 0)); cmp_.paste(rows[1], (0, rows[0].height + 10))
cmp_.save(os.path.join(OUT, 'closeups_A_stretch_vs_true.png'))

# close-ups: the foe and the player's Pokemon, 2x nearest (no smoothing added), one column per option
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
except Exception:
    FONT = ImageFont.load_default()
fx0, fy0 = FOE[0] - 60, FOE[1] - 40
fc = (fx0, fy0, fx0 + 480, fy0 + 420)
cols = []
for k, im in shots.items():
    c = im.crop(fc).resize((960, 840), Image.NEAREST)
    lab = Image.new('RGB', (960, 60), (40, 44, 52)); ImageDraw.Draw(lab).text((14, 12), labels[k], fill=(255, 255, 255), font=FONT)
    col = Image.new('RGB', (960, 900)); col.paste(lab, (0, 0)); col.paste(c, (0, 60)); cols.append(col)
sheet = Image.new('RGB', (960 * 2 + 10, 910 * ((len(cols) + 1) // 2)), (255, 255, 255))
for i, c in enumerate(cols):
    sheet.paste(c, ((i % 2) * 970, (i // 2) * 910))
sheet.save(os.path.join(OUT, 'closeups_foe.png'))
pc = (PLY[0] - 40, PLY[1] - 30, PLY[0] - 40 + 560, TEXTBOX_Y)
cols = []
for k, im in shots.items():
    c = im.crop(pc); c = c.resize((c.width * 2, c.height * 2), Image.NEAREST)
    lab = Image.new('RGB', (c.width, 60), (40, 44, 52)); ImageDraw.Draw(lab).text((14, 12), labels[k], fill=(255, 255, 255), font=FONT)
    col = Image.new('RGB', (c.width, c.height + 60)); col.paste(lab, (0, 0)); col.paste(c, (0, 60)); cols.append(col)
cw, ch = cols[0].size
sheet = Image.new('RGB', (cw * 2 + 10, (ch + 10) * ((len(cols) + 1) // 2)), (255, 255, 255))
for i, c in enumerate(cols):
    sheet.paste(c, ((i % 2) * (cw + 10), (i // 2) * (ch + 10)))
sheet.save(os.path.join(OUT, 'closeups_player.png'))

# option A animating in the battle: 6 seconds at 30 fps (each animation at its own timing; one box for all frames)
def anim(path, still):
    if os.path.exists(path):
        return gif(path)
    return [still], [1000]
fa, fd = anim(os.path.join(bwdir, 'animated/%d.gif' % FDEX), bw_front)
ba, bd = anim(os.path.join(bwdir, 'animated/back/%d.gif' % BDEX), bw_back)
def union(frames):
    b = None
    for f in frames:
        x = f.getbbox()
        if x: b = x if b is None else (min(b[0], x[0]), min(b[1], x[1]), max(b[2], x[2]), max(b[3], x[3]))
    return b
# keep the size of the still sprite: the animation's box is scaled like the still's box
fref, bref = union(fa), union(ba)
os.makedirs(os.path.join(OUT, 'anim_A'), exist_ok=True)
def pick(frames, durs, ms):
    m = ms % sum(durs); k = 0
    while m >= durs[k]:
        m -= durs[k]; k += 1
    return frames[k]
# scale so the animation's first frame matches the still: measure the still's box against the union box
sfb, sbb = bw_front.getbbox(), bw_back.getbbox()
for t in range(180):
    ms = t * 1000 // 30
    img = clean.convert('RGBA')
    sh = np.asarray(now.convert('RGBA')).copy(); sh[~SHADOW] = 0
    img.alpha_composite(Image.fromarray(sh, 'RGBA'))
    # the union box is larger than the still's: grow the target boxes by the same ratio
    b = pick(ba, bd, ms); a = b.crop(bref)
    kx = (PLY[2] - PLY[0]) / (sbb[2] - sbb[0])
    tw = max(1, round(a.width * kx)); th = max(1, round(a.height * kx * SY / SX))
    img.alpha_composite(a.resize((tw, th), Image.NEAREST),
                        (PLY[0] - round((sbb[0] - bref[0]) * kx), PLY[1] - round((sbb[1] - bref[1]) * kx * SY / SX)))
    f = pick(fa, fd, ms); a = f.crop(fref)
    ky = (FOE[3] - FOE[1]) / (sfb[3] - sfb[1])
    tw = max(1, round(a.width * ky * SX / SY)); th = max(1, round(a.height * ky))
    cx = (FOE[0] + FOE[2]) // 2
    img.alpha_composite(a.resize((tw, th), Image.NEAREST),
                        (cx - round(((sfb[0] + sfb[2]) / 2 - fref[0]) * ky * SX / SY),
                         FOE[3] - round((sfb[3] - fref[1]) * ky)))
    img.paste(clean.crop((0, TEXTBOX_Y, W, H)), (0, TEXTBOX_Y))
    img.convert('RGB').save(os.path.join(OUT, 'anim_A', '%04d.png' % t))
print('foe box', FOE, 'player box', PLY, 'scale', SX, SY)
