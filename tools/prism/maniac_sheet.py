#!/usr/bin/env python3
"""Project Prism: the Poke Maniac's own picture (Brennan 2026-12-11 13:45, on the Project Prism - Change 1 review:
"Use this picture for poke maniac" - his sheet, in place of Cheren's sprite that the Maniac used).

usage: maniac_sheet.py REPO
Reads graphics/prism/sources/sheets/18_From_Brennan_day58/poke_maniac_sheet.png (as he sent it: drawn 2x on a grey
(195,195,195) background; left: 4x4 walking cells of 32x48 - rows down, left, right, up; right: the battle picture).
Writes, next to it:
  poke_maniac_ow.png    the walking cells, the grey round each figure made see-through (read by people_ow.py as an
                        RPG Maker sheet: 4x4 cells, drawn 2x)
and pc_data/prism/trainers/t~pokemaniac.png, t~pokemaniac_frlg.png: the battle picture at its own (1x) size, standing
on the bottom centre of an 80x80 canvas (the DS's trainer picture size), with their index lines.
Nothing is redrawn: grey made see-through (only grey joined to the edges), 2x pixels taken back to 1x.
"""
import os, sys
from PIL import Image, ImageDraw

REPO = sys.argv[1]
D = os.path.join(REPO, 'graphics/prism/sources/sheets/18_From_Brennan_day58')
BG = (195, 195, 195, 255)
sh = Image.open(os.path.join(D, 'poke_maniac_sheet.png')).convert('RGBA')


def clear_bg(im):
    """grey joined to the picture's edges -> see-through"""
    im = im.copy()
    w, h = im.size
    for x, y in [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]:
        if im.getpixel((x, y)) == BG:
            ImageDraw.floodfill(im, (x, y), (0, 0, 0, 0), thresh=0)
    return im


ow = Image.new('RGBA', (128, 192), (0, 0, 0, 0))
for r in range(4):
    for c in range(4):
        ow.paste(clear_bg(sh.crop((c * 32, r * 48, c * 32 + 32, r * 48 + 48))), (c * 32, r * 48))
ow.save(os.path.join(D, 'poke_maniac_ow.png'))

big = clear_bg(sh.crop((128, 0, sh.width, sh.height)))
big = big.crop(big.getbbox())
# 2x -> 1x: the phase where the most 2x2 blocks are one colour
px = big.load()
def score(dx, dy):
    return sum(1 for y in range(dy, big.height - 1, 2) for x in range(dx, big.width - 1, 2)
               if px[x, y][3] and px[x, y] == px[x + 1, y] == px[x, y + 1] == px[x + 1, y + 1])
dx, dy = max(((a, b) for a in (0, 1) for b in (0, 1)), key=lambda t: score(*t))
one = Image.new('RGBA', ((big.width - dx + 1) // 2, (big.height - dy + 1) // 2), (0, 0, 0, 0))
for y in range(one.height):
    for x in range(one.width):
        X, Y = dx + 2 * x, dy + 2 * y
        if X < big.width and Y < big.height:
            one.putpixel((x, y), px[X, Y])
one = one.crop(one.getbbox())
canvas = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
canvas.paste(one, ((80 - one.width) // 2, 80 - one.height), one)
T = os.path.join(REPO, 'pc_data/prism/trainers')
for n in ('pokemaniac', 'pokemaniac_frlg'):
    canvas.save(os.path.join(T, 't~%s.png' % n))
idx = os.path.join(T, 'index.txt')
lines = [l for l in open(idx).read().splitlines() if l and not l.startswith(('t~pokemaniac ', 't~pokemaniac_frlg '))]
lines += ['t~pokemaniac 80 80 1 0', 't~pokemaniac_frlg 80 80 1 0']
open(idx, 'w').write('\n'.join(sorted(lines)) + '\n')
print('battle picture', one.size, 'walking sheet', ow.size)
