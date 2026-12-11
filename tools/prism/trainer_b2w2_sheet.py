#!/usr/bin/env python3
"""Project Prism P5: pull the assembled trainer out of each panel of Black 2/White 2's own trainer sheet (The
Spriters Resource "Pokemon Black 2 / White 2 - Trainers - Trainers", ripped by redblueyellow, "No credit needed.";
Brennan attached it 2026-11-29 18:53) and compare the ones the game needs with today's pictures.

usage: trainer_b2w2_sheet.py REPO SHEET OUTDIR
SHEET: 1034x5332, 4 x 41 panels of 256x128 with 2-px borders; each panel has the trainer's animation parts and one
assembled picture (the tallest piece, usually on the right) - that is what is taken. Panel numbers (row-major, from 0)
were identified by eye: see PICK.
Writes contact.png (every panel's picture, numbered), b2w2_found.png (today vs B2W2 for PICK).
"""
import sys, os
import numpy as np
from collections import Counter
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

REPO, SHEET, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
PICK = [('leader_brock_frlg', 91), ('leader_misty_frlg', 92), ('leader_lt_surge_frlg', 93), ('leader_erika_frlg', 94),
        ('leader_sabrina_frlg', 95), ('leader_blaine_frlg', 96), ('leader_giovanni_frlg', 97), ('janine', 106),
        ('rival_early_frlg', 126), ('rival_late_frlg', 126), ('champion_rival_frlg', 126), ('elite_four_lance_frlg', 127),
        ('red', 162)]

a = np.array(Image.open(SHEET).convert('RGB')).astype(int)
figs = []
for r in range(41):
    for c in range(4):
        x0, y0 = 2 + c * 258, 2 + r * 130
        p = a[y0:y0 + 128, x0:x0 + 256]
        bg = np.array(Counter(map(tuple, p.reshape(-1, 3))).most_common(1)[0][0])
        fg = np.abs(p - bg).sum(-1) > 8
        lab, n = ndimage.label(ndimage.binary_dilation(fg, iterations=2))
        best = None
        for i, sl in enumerate(ndimage.find_objects(lab)):
            h = sl[0].stop - sl[0].start
            score = h + (sl[1].start > 128) * 20
            if h >= 30 and (best is None or score > best[0]):
                best = (score, sl, i + 1)
        if best is None:
            figs.append(None); continue
        sl = best[1]; m = (lab[sl] == best[2]) & fg[sl]
        rgba = np.zeros(m.shape + (4,), np.uint8); rgba[..., :3] = p[sl]; rgba[..., 3] = m * 255
        figs.append(Image.fromarray(rgba))

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
cols, CW, CH = 12, 130, 160
im = Image.new('RGB', (cols * CW, ((len(figs) + cols - 1) // cols) * CH), (255, 255, 255)); d = ImageDraw.Draw(im)
for j, f in enumerate(figs):
    x, y = (j % cols) * CW, (j // cols) * CH; d.text((x + 4, y + 2), str(j), font=F, fill=(200, 0, 0))
    if f: g = f.copy(); g.thumbnail((124, 136)); im.paste(g, (x + 3, y + 22), g)
im.save(os.path.join(OUT, 'contact.png'))

def game_pic(n):
    g = Image.open(os.path.join(REPO, 'graphics/trainers/front_pics', n + '.png')); g.info['transparency'] = 0
    g = g.convert('RGBA'); return g.crop(g.getbbox())

K, CW, CH, cols = 3, 520, 300, 4
im = Image.new('RGB', (cols * CW, 50 + ((len(PICK) + cols - 1) // cols) * CH), (250, 250, 246)); d = ImageDraw.Draw(im)
d.text((10, 12), "Found in Black 2/White 2's own trainer sheet: today (left, 3x)  vs  B2W2 (right, 3x)", font=F, fill=(20, 20, 20))
for i, (n, k) in enumerate(PICK):
    x0, y0 = (i % cols) * CW + 10, 50 + (i // cols) * CH
    d.text((x0, y0), '%s  <-  B2W2 panel %d' % (n, k), font=S, fill=(20, 20, 20))
    g = game_pic(n); gg = g.resize((g.width * K, g.height * K), Image.NEAREST); im.paste(gg, (x0, y0 + 24 + (250 - gg.height) // 2), gg)
    b = figs[k]; bb = b.resize((b.width * K, b.height * K), Image.NEAREST)
    if bb.height > 260: bb = b.resize((b.width * 2, b.height * 2), Image.NEAREST)
    im.paste(bb, (x0 + 220, y0 + 24 + (250 - bb.height) // 2), bb)
    d.text((x0, y0 + 278), 'today %dx%d   B2W2 %dx%d' % (g.width, g.height, b.width, b.height), font=S, fill=(120, 30, 30))
im.save(os.path.join(OUT, 'b2w2_found.png'))
print('ok', len(figs))
