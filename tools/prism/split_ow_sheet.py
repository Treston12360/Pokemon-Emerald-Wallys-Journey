#!/usr/bin/env python3
"""Project Prism: cut a Spriters Resource overworld sheet (32x32 frames on coloured blocks, one block per
character/Pokemon) into numbered blocks, and make a contact sheet to find characters by eye.

usage: split_ow_sheet.py SHEET.png OUTDIR [CELL=32]
Writes OUTDIR/blocks.json ([{id, x, y, w, h, bg}] in pixels), OUTDIR/contact.png (each block's first frame, 2x,
numbered). A cell's background is its border's most common colour; neighbouring cells with the same background
colour form one block. Fully transparent cells are empty.
"""
import sys, os, json
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

SHEET, OUT = sys.argv[1:3]
C = int(sys.argv[3]) if len(sys.argv) > 3 else 32
os.makedirs(OUT, exist_ok=True)
im = Image.open(SHEET).convert('RGBA')
W, H = im.size
px = im.load()
gw, gh = W // C, H // C
bg = {}
for gy in range(gh):
    for gx in range(gw):
        x0, y0 = gx * C, gy * C
        border = [px[x0 + i, y0] for i in range(C)] + [px[x0 + i, y0 + C - 1] for i in range(C)] + \
                 [px[x0, y0 + i] for i in range(C)] + [px[x0 + C - 1, y0 + i] for i in range(C)]
        col, n = Counter(border).most_common(1)[0]
        if col[3] == 0:
            continue
        bg[(gx, gy)] = col
seen, blocks = set(), []
for key in sorted(bg, key=lambda k: (k[1], k[0])):
    if key in seen:
        continue
    col = bg[key]
    stack, cells = [key], []
    seen.add(key)
    while stack:
        c = stack.pop(); cells.append(c)
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n not in seen and bg.get(n) == col:
                seen.add(n); stack.append(n)
    xs = [c[0] for c in cells]; ys = [c[1] for c in cells]
    blocks.append({'id': len(blocks), 'x': min(xs) * C, 'y': min(ys) * C, 'w': (max(xs) - min(xs) + 1) * C,
                   'h': (max(ys) - min(ys) + 1) * C, 'bg': list(col[:3]), 'cells': len(cells)})
json.dump(blocks, open(os.path.join(OUT, 'blocks.json'), 'w'))
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
except Exception:
    F = ImageFont.load_default()
per = 24
cs = Image.new('RGB', (per * (C * 2 + 4), ((len(blocks) + per - 1) // per) * (C * 2 + 18)), (255, 255, 255))
d = ImageDraw.Draw(cs)
for b in blocks:
    i = b['id']
    fy = b['y'] + (C if b['h'] >= 2 * C else 0)   # the second row is the front (facing down) in these sheets
    f = im.crop((b['x'], fy, b['x'] + C, fy + C)).resize((C * 2, C * 2), Image.NEAREST)
    x, y = (i % per) * (C * 2 + 4), (i // per) * (C * 2 + 18)
    cs.paste(f.convert('RGB'), (x, y + 14))
    d.text((x + 2, y), str(i), fill=(0, 0, 0), font=F)
cs.save(os.path.join(OUT, 'contact.png'))
print(len(blocks), 'blocks')
