#!/usr/bin/env python3
"""Before/after pictures of trainer battle shots (Project Prism P5), full size plus a close-up, for Brennan.

Usage: trainer_before_after.py OUTDIR "NAME|BEFORE_LABEL|BEFORE.png|AFTER_LABEL|AFTER.png[|AFTER2_LABEL|AFTER2.png][|BOX=x0,y0,x1,y1]" ...
(BOX: the close-up's part of the shot instead of the foe trainer's corner - for other screens)

For each item: OUTDIR/NAME_before.png and NAME_after.png (and NAME_after2.png): the 1920x1080 window shots, untouched
apart from a label in the top-left corner; NAME_closeup.png: the foe trainer's corner (x 960-1920, y 0-780) of each
shot side by side, same size, labelled.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 40)
BOX = (960, 0, 1920, 780)


def label(im, text):
    im = im.convert('RGB')
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=F)
    d.rectangle((12, 10, 36 + w, 64), fill=(0, 0, 0))
    d.text((24, 14), text, font=F, fill=(255, 255, 255))
    return im


for item in sys.argv[2:]:
    p = item.split('|')
    box = BOX
    if p[-1].startswith('BOX='):
        box = tuple(int(v) for v in p.pop()[4:].split(','))
    name, pairs = p[0], [(p[i], p[i + 1]) for i in range(1, len(p) - 1, 2)]
    crops = []
    for k, (lab, path) in enumerate(pairs):
        im = Image.open(path)
        suffix = 'before' if k == 0 else ('after' if k == 1 else 'after%d' % k)
        label(im, lab).save(os.path.join(out, '%s_%s.png' % (name, suffix)))
        crops.append(label(im.crop(box), lab))
    cw, ch = crops[0].size
    sheet = Image.new('RGB', (cw * len(crops) + 16 * (len(crops) - 1), ch), (255, 255, 255))
    for k, c in enumerate(crops):
        sheet.paste(c, (k * (cw + 16), 0))
    sheet.save(os.path.join(out, '%s_closeup.png' % name))
    print(name, len(crops))
