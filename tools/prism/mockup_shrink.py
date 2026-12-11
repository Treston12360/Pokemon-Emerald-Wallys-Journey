#!/usr/bin/env python3
"""Project Prism: "can we shrink option B somehow?" (Brennan 19:1x). DiegoWT's ORAS Brendan (27 px tall, tall hat)
shown as-is and shrunk by a script (nearest pixel: whole rows/columns are dropped, no new drawing) to 24 px (about the
new people's height) and to 21 px (today's Brendan's height), standing next to the new people at 5x.

usage: mockup_shrink.py REPO FACETS_DIR PACKS_DIR OUT.png
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO, FAC, PK, OUT = sys.argv[1:5]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
K, GROUND = 5, (178, 214, 150)
src = open(os.path.join(os.path.dirname(__file__), 'mockup_small_outfits.py')).read().split('W = 1500')[0]
sys.argv = ['x', REPO, FAC, PK, '/tmp/_shrink_unused']
exec(src.split("REPO, FAC, PK, OUT = sys.argv[1:5]")[1].replace("os.makedirs(OUT, exist_ok=True)", ""), globals())

def shrink(im, h):
    im = crop(im); w = max(1, round(im.width * h / im.height))
    return im.resize((w, h), Image.NEAREST)

b = crop(rmxp(os.path.join(PK, 'diegowt/sprite_pack_oras_brendan_by_diegowt_dg5bwv4/trProtag_BoyWalk.png')))
m = crop(rmxp(os.path.join(PK, 'diegowt/sprite_pack_oras_may_by_diegowt_dg5bx6o/trProtag_GirlWalk.png')))
today = crop(outfit('brendan', 'normal', 0, 16))
rows = [('B as it is (27 px tall)', b, m), ('B shrunk to 24 px (about the new people)', shrink(b, 24), shrink(m, 22)),
        ("B shrunk to 21 px (today's Brendan's height)", shrink(b, 21), shrink(m, 19))]
RH = 40 * K + 110
img = Image.new('RGB', (1500, len(rows) * RH + 70), (240, 242, 236)); d = ImageDraw.Draw(img)
d.text((20, 12), 'Shrinking DiegoWT\'s Brendan and May by script (no redrawing) - next to the new people, 5x', font=F, fill=(20, 20, 20))
for r, (title, bb, mm) in enumerate(rows):
    y = 60 + r * RH
    d.text((20, y), title, font=F, fill=(20, 20, 20))
    d.rectangle((20, y + 34, 1480, y + 34 + 40 * K), fill=GROUND)
    x = 40
    people = [(l, crop(s)) for l, s in npcs] + [('Brendan %dpx' % bb.height, bb), ('May %dpx' % mm.height, mm), ("today's Brendan", today)]
    for i, (lab, spr) in enumerate(people):
        g = spr.resize((spr.width * K, spr.height * K), Image.NEAREST); base = y + 34 + 38 * K
        img.paste(g, (x, base - g.height), g)
        d.text((x, base + 8), lab, font=S, fill=(160, 30, 30) if i >= 4 else (20, 20, 20))
        x += max(g.width, 26 * K) + 30
img.save(OUT)
print('ok')
