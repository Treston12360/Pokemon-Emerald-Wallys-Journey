#!/usr/bin/env python3
"""Project Prism: what script-made movement could look like on Black/White sprites that have no animation
(Brennan 2026-11-29 16:2x: "how hard would it be to turn those pokemon into animated versions?").

usage: mockup_breathing.py POKEAPI_DIR OUTDIR
Idea shown (not a decision): a "breathing" loop made only from the sprite's own pixels - rows of the body are
repeated so the Pokemon gently rises and settles from its feet, 1-2 sprite pixels, about once every 1.6 seconds.
No pixel is drawn or recoloured; it is the still picture moving. Beside it, a real hand-animated Black/White sprite
(Gardevoir) so the difference is plain.
Outputs: frames/ (6 s at 30 fps) -> ffmpeg, breathing_sheet.png (the still frame).
"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageSequence

PAPI, OUT = sys.argv[1:3]
BW = os.path.join(PAPI, 'sprites/pokemon/versions/generation-v/black-white')
os.makedirs(os.path.join(OUT, 'frames'), exist_ok=True)
MONS = [(906, 'Sprigatito'), (650, 'Chespin'), (812, 'Rillaboom')]
S = 4            # sheet scale (whole numbers, nearest pixel)
CELL = 96 * S
try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
except Exception:
    FONT = SMALL = ImageFont.load_default()

def breathe(im, lift):
    """the sprite with `lift` extra rows: rows of the body (between 35% and 75% of its height, from the top of its
    box) repeated evenly, the feet staying where they are"""
    if lift == 0:
        return im
    b = im.getbbox()
    top, bot = b[1], b[3]
    h = bot - top
    lo, hi = top + int(h * 0.35), top + int(h * 0.75)
    dup = [lo + (hi - lo) * (k + 1) // (lift + 1) for k in range(lift)]   # rows to repeat
    out = Image.new('RGBA', im.size)
    y_out = bot - 1
    # build from the bottom up so the feet stay put
    rows = []
    for y in range(bot - 1, top - 1, -1):
        rows.append(y)
        if y in dup:
            rows.append(y)
    for k, y in enumerate(rows):
        yo = bot - 1 - k
        if yo < 0:
            break
        out.paste(im.crop((0, y, im.width, y + 1)), (0, yo))
    return out

def lift_at(ms, period=1600, amp=2):
    """0..amp..0, eased: rests a little at the bottom and top"""
    p = (ms % period) / period
    v = (1 - math.cos(2 * math.pi * p)) / 2
    return int(round(v * amp))

def gif(path):
    fr, du = [], []
    for f in ImageSequence.Iterator(Image.open(path)):
        fr.append(f.convert('RGBA')); du.append(max(20, f.info.get('duration', 100)))
    return fr, du

def pick(fr, du, ms):
    m = ms % sum(du); k = 0
    while m >= du[k]:
        m -= du[k]; k += 1
    return fr[k]

def cell(sprite, lab, note):
    c = Image.new('RGBA', (CELL, CELL + 56), (236, 240, 232, 255))
    s = sprite.resize((sprite.width * S, sprite.height * S), Image.NEAREST)
    c.alpha_composite(s, ((CELL - s.width) // 2, CELL - s.height))
    d = ImageDraw.Draw(c)
    d.rectangle((0, CELL, CELL, CELL + 56), fill=(40, 44, 52, 255))
    d.text((10, CELL + 4), lab, fill=(255, 255, 255), font=FONT)
    d.text((10, CELL + 32), note, fill=(200, 205, 210), font=SMALL)
    return c

stills = [(Image.open(os.path.join(BW, '%d.png' % dex)).convert('RGBA'),
           Image.open(os.path.join(BW, 'back/%d.png' % dex)).convert('RGBA'), name) for dex, name in MONS]
ref = gif(os.path.join(BW, 'animated/282.gif'))
cols = 5   # still front | breathing front | still back | breathing back | real animation (reference)
W, H = cols * (CELL + 10) - 10, len(MONS) * (CELL + 66) - 10
def frame(ms):
    img = Image.new('RGBA', (W, H), (255, 255, 255, 255))
    for r, (f, b, name) in enumerate(stills):
        y = r * (CELL + 66)
        lf = lift_at(ms + r * 300)
        cells = [cell(f, '%s - front' % name, 'Black/White still (today)'),
                 cell(breathe(f, lf), '%s - front' % name, 'script-made breathing'),
                 cell(b, '%s - back' % name, 'Black/White still (today)'),
                 cell(breathe(b, lift_at(ms + r * 300 + 200)), '%s - back' % name, 'script-made breathing')]
        if r == 0:
            cells.append(cell(pick(ref[0], ref[1], ms), 'Gardevoir - front', 'real BW animation (hand-made)'))
        for c, im in enumerate(cells):
            img.alpha_composite(im, (c * (CELL + 10), y))
    return img.convert('RGB')

frame(0).save(os.path.join(OUT, 'breathing_sheet.png'))
for t in range(30 * 6):
    frame(t * 1000 // 30).save(os.path.join(OUT, 'frames', '%04d.png' % t))
print('ok')
