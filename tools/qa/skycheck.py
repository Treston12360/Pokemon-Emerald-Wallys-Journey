#!/usr/bin/env python3
"""How much of a 3D picture is bare sky (Brennan 2026-12-11: "the whole map needs to be shown whenever going to each
area"): the surroundings build over time on the test machine, so take a picture every 1500 frames after a warp and use
the first one at 0%. The sky is the game's plain sky colour (about RGB 150,185,205); the sea and water are darker.

usage: skycheck.py PICTURE...     prints each picture's sky share in %
"""
import sys
from PIL import Image

for f in sys.argv[1:]:
    im = Image.open(f).convert('RGB').reduce(4)
    px = im.getdata() if not hasattr(im, 'get_flattened_data') else im.get_flattened_data()
    n = sum(1 for r, g, b in px if abs(r - 150) < 30 and abs(g - 185) < 25 and abs(b - 205) < 25)
    print('%s %.1f%% sky' % (f, 100.0 * n / (im.width * im.height)))
