#!/usr/bin/env python3
"""render_layout.py LAYOUT_ID OUT.png [x0 y0 x1 y1]: the layout drawn as the GBA draws it (16 px a tile), with a grid
and every metatile id written small in its cell (for finding stair/prop metatiles)."""
import sys, os
sys.path.insert(0, '/home/claude/gen3ds/3ds_port/scripts')
os.chdir('/home/claude/gen3ds/3ds_port')
from voxel_building import LayoutArt
from dump_region_art import metatile_image
from PIL import Image, ImageDraw
a = LayoutArt(sys.argv[1])
x0, y0, x1, y1 = (int(v) for v in sys.argv[3:7]) if len(sys.argv) > 6 else (0, 0, a.w, a.h)
S = 48
img = Image.new('RGB', ((x1 - x0) * S, (y1 - y0) * S))
d = ImageDraw.Draw(img)
cache = {}
for y in range(y0, y1):
    for x in range(x0, x1):
        m = a.metatile(x, y)
        if m not in cache:
            cache[m] = metatile_image(a.entries(m), a.ts).convert('RGB').resize((S, S), Image.NEAREST)
        img.paste(cache[m], ((x - x0) * S, (y - y0) * S))
for y in range(y0, y1):
    for x in range(x0, x1):
        m = a.metatile(x, y)
        d.rectangle([(x - x0) * S, (y - y0) * S, (x - x0) * S + S - 1, (y - y0) * S + S - 1], outline=(0, 0, 0))
        d.text(((x - x0) * S + 2, (y - y0) * S + 2), '%X' % m, fill=(255, 255, 0))
        if x == x0 or y == y0:
            d.text(((x - x0) * S + 2, (y - y0) * S + 34), '%d,%d' % (x, y), fill=(0, 255, 255))
img.save(sys.argv[2])
print(a.w, a.h)
