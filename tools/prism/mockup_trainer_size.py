#!/usr/bin/env python3
"""Mock-up for the trainer picture size question (PRISM_TASKS "Questions held", 5).

Usage: mockup_trainer_size.py REPO OUT.png

Three rows of the same trainers standing on one line, at 3 screen pixels per game pixel:
  today - the game's own 64x64 GBA picture (graphics/trainers/front_pics);
  A     - the Black-White pick drawn as tall as today's picture (what prism_bw.c does now);
  B     - one scale for every pick: an 80x80 picture (the canvas Showdown's trainer pictures use) fills the game's
          64x64 frame; Kyledove's ORAS pictures are drawn at 2x (160x160), so they count as half.
Pictures that came cropped (smogon canonical, the B2W2 sheet cut-outs) have no canvas, so B gives them the 80x80 one.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

REPO, OUT = sys.argv[1], sys.argv[2]
GBA = os.path.join(REPO, 'graphics/trainers/front_pics')
BW = os.path.join(REPO, 'pc_data/prism/trainers')
REPORT = os.path.join(REPO, 'docs/prism_reports/2026-12-01_trainer_picks.md')
NAMES = ['youngster', 'leader_roxanne', 'elite_four_drake', 'interviewer', 'magma_admin', 'wally', 'hiker', 'lass',
         'leader_brock_frlg', 'elite_four_glacia']
K = 3
GROUND = 260

kind = {}
for row in open(REPORT).read().splitlines():
    if row.startswith('| ') and not row.startswith('| picture'):
        cells = [c.strip() for c in row.split('|')]
        if len(cells) > 2:
            kind[cells[1]] = cells[2]

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans'
F = ImageFont.truetype(FONT + '-Bold.ttf', 20)
S = ImageFont.truetype(FONT + '.ttf', 15)


def gba(n):
    g = Image.open(os.path.join(GBA, n + '.png'))
    g.info['transparency'] = 0          # colour 0 is the GBA's see-through colour
    g = g.convert('RGBA')
    return g.crop(g.getbbox())


def bw(n):
    b = Image.open(os.path.join(BW, 't~' + n + '.png')).convert('RGBA')
    return b, b.crop(b.getbbox())


W = len(NAMES) * 230 + 40
img = Image.new('RGB', (W, 3 * 300 + 90), (248, 248, 244))
d = ImageDraw.Draw(img)
d.text((16, 12), 'Trainer picture size (question 5):  today  |  A: as tall as today (what the game does now)  |  '
       'B: one scale for all', font=F, fill=(20, 20, 20))
d.text((16, 40), "Each row: the pictures standing on one line, at 3x. B: an 80x80 picture (Showdown's canvas) fills the "
       "game's 64x64 frame; Kyledove's 160x160 drawings count as half.", font=S, fill=(70, 70, 70))
labels = ['today (GBA 64x64)', 'A: as tall as today', 'B: one scale']
for row in range(3):
    y0 = 80 + row * 300
    d.text((16, y0), labels[row], font=F, fill=(20, 20, 20))
    d.line((16, y0 + GROUND, W - 16, y0 + GROUND), fill=(200, 200, 190), width=1)
    for i, n in enumerate(NAMES):
        x0 = 40 + i * 230
        g = gba(n)
        if row == 0:
            im = g.resize((g.width * K, g.height * K), Image.NEAREST)
        else:
            full, b = bw(n)
            if row == 1:
                k = g.height * K / b.height
            else:
                canvas = 160 if kind.get(n) == 'kyle' else max(full.width, full.height, 80)
                k = 64 * K / canvas
            im = b.resize((max(1, round(b.width * k)), max(1, round(b.height * k))), Image.NEAREST)
        img.paste(im, (x0 + (200 - im.width) // 2, y0 + GROUND - im.height), im)
        if row == 0:
            d.text((x0, y0 + GROUND + 8), n.replace('_frlg', '')[:22], font=S, fill=(60, 60, 60))
img.save(OUT)
print(OUT, img.size)
