#!/usr/bin/env python3
"""sidediff.py A_DIR B_DIR: per map, how many pixels differ between two runs' shots (and the bounding box)."""
import sys, os
from PIL import Image, ImageChops
a, b = sys.argv[1], sys.argv[2]
for f in sorted(os.listdir(a)):
    if not f.endswith('_game.png') or not os.path.exists(os.path.join(b, f)):
        continue
    A = Image.open(os.path.join(a, f)).convert('RGB'); B = Image.open(os.path.join(b, f)).convert('RGB')
    d = ImageChops.difference(A, B).convert('L').point(lambda v: 255 if v > 24 else 0)
    n = sum(1 for v in d.getdata() if v)
    print('%-34s %7d px  %s' % (f[:-9], n, d.getbbox()))
