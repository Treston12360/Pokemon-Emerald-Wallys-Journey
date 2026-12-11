#!/usr/bin/env python3
"""Project Prism: trainer pictures now vs Black/White, and the game's follower sprites (Brennan 2026-11-29 16:2x:
trainer battle pictures are in Prism's scope; "show me examples of black/white player + NPC sprites and follower
pokemon").

usage: mockup_trainers.py REPO SMOGON_DIR OUTDIR
  SMOGON_DIR  sparse clone of github.com/smogon/sprites (src/_uncategorized/*/trainers/gen5/...: Black/White and
              Black 2/White 2 trainer pictures, already cropped to the person)
Outputs: trainers_now_vs_bw.png (4x, nearest pixel, each picture cropped to its own box - the box sizes are printed
under each), followers_now.png (the game's overworld.png follower sheets, 4x).
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

REPO, SMOG, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
R = os.path.join(REPO, 'graphics/trainers/front_pics/')
T = os.path.join(SMOG, 'src/_uncategorized/')
PAIRS = [('Roxanne', 'leader_roxanne', 'canonical/trainers/gen5/black2-white2/Roxanne.png', 'B2W2 (official)'),
         ('Norman', 'leader_norman', 'canonical/trainers/gen5/black2-white2/Norman.png', 'B2W2 (official)'),
         ('Winona', 'leader_winona', 'canonical/trainers/gen5/black2-white2/Winona.png', 'B2W2 (official)'),
         ('Steven', 'steven', 'canonical/trainers/gen5/black2-white2/Steven.png', 'B2W2 (official)'),
         ('Wally', 'wally', 'noncanonical/trainers/gen6/omegaruby-alphasapphire/Wally.png', 'fan-made BW style'),
         ('Youngster', 'youngster', 'canonical/trainers/gen5/black-white/Youngster.png', 'BW (official)'),
         ('Lass', 'lass', 'canonical/trainers/gen5/black-white/Lass.png', 'BW (official)'),
         ('Hiker', 'hiker', 'canonical/trainers/gen5/black-white/Hiker.png', 'BW (official)')]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
K, CW = 4, 320
CH = 80 * K + 20
COLS = 4

def game_pic(n):
    im = Image.open(R + n + '.png')   # (the PNG's own palette is the game's for these: checked against palettes/*.pal)
    im.info['transparency'] = 0
    im = im.convert('RGBA')
    return im.crop(im.getbbox())

out = Image.new('RGB', (COLS * (2 * CW + 30), ((len(PAIRS) + COLS - 1) // COLS) * (CH + 70)), (255, 255, 255))
for i, (name, g, b, src) in enumerate(PAIRS):
    x0, y0 = (i % COLS) * (2 * CW + 30), (i // COLS) * (CH + 70)
    gi = game_pic(g)
    bi = Image.open(T + b).convert('RGBA'); bi = bi.crop(bi.getbbox())
    for j, (im, lab, sub) in enumerate([(gi, name + ' - now', 'game today (%dx%d)' % gi.size),
                                         (bi, name + ' - Black/White', '%s (%dx%d)' % ((src,) + bi.size))]):
        im = im.resize((im.width * K, im.height * K), Image.NEAREST)
        c = Image.new('RGB', (CW, CH + 56), (236, 240, 232))
        c.paste(im, ((CW - im.width) // 2, CH - im.height), im)
        d = ImageDraw.Draw(c)
        d.rectangle((0, CH, CW, CH + 56), fill=(40, 44, 52))
        d.text((8, CH + 4), lab, fill=(255, 255, 255), font=F)
        d.text((8, CH + 32), sub, fill=(200, 205, 210), font=S)
        out.paste(c, (x0 + j * (CW + 6), y0))
out.save(os.path.join(OUT, 'trainers_now_vs_bw.png'))

# the game's follower sheets (overworld.png + overworld_normal.pal), 4x
mons = ['ralts', 'gardevoir', 'zangoose', 'sprigatito']
rows = []
for m in mons:
    d = os.path.join(REPO, 'graphics/pokemon', m)
    im = Image.open(os.path.join(d, 'overworld.png'))
    v = open(os.path.join(d, 'overworld_normal.pal')).read().split()
    im.putpalette([int(x) for x in v[3:3 + 3 * int(v[2])]])
    im.info['transparency'] = 0
    rows.append((m, im.convert('RGBA')))
W = max(im.width for _, im in rows) * 4 + 220
fo = Image.new('RGB', (W, len(rows) * (32 * 4 + 10) + 10), (236, 240, 232))
d = ImageDraw.Draw(fo)
for r, (m, im) in enumerate(rows):
    y = 10 + r * (32 * 4 + 10)
    d.text((10, y + 50), m.title(), fill=(40, 44, 52), font=F)
    big = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
    fo.paste(big, (200, y), big)
fo.save(os.path.join(OUT, 'followers_now.png'))
print('ok')
