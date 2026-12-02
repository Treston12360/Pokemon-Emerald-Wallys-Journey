#!/usr/bin/env python3
"""usage: spotcrop.py RESULTS_DIR MAP_NAME X Y Z OUT_PNG [--plan PLAN_DIR]

Project QA: find a 3D spot (map tiles x, z as drawn, height y) in the pictures of a results folder and cut a
close-up from the picture that shows it nearest the middle, with the spot ringed in red. Uses each picture's own
camera (NAME.mvp, NAME.mvp.origins: where each map was drawn that frame). Prints the picture used and the pixel."""
import glob
import json
import os
import struct
import sys

from PIL import Image, ImageDraw

res, mapname, X, Y, Z, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
plan = sys.argv[sys.argv.index('--plan') + 1] if '--plan' in sys.argv else '/home/claude/qa/plan'
m = [m for m in json.load(open(os.path.join(plan, 'presets.json')))['maps'] if m['name'] == mapname][0]
key = (m['group'], m['num'])
best = None
for mvp in glob.glob(os.path.join(res, 'batch*', 'shots', mapname + '_*.mvp')):
    base = mvp[:-4]
    if base.endswith('.gap'):
        continue
    pic = [p for p in (base + '.png', base + '.jpg') if os.path.exists(p)]
    org = mvp + '.origins'
    if not pic or not os.path.exists(org):
        continue
    o = None
    for line in open(org):
        g, n, ox, oz = (int(v) for v in line.split())
        if (g, n) == key:
            o = (ox, oz)
    if o is None:
        continue
    vals = struct.unpack('<20f', open(mvp, 'rb').read(80))
    M = vals[:16]
    wx, wy, wz = X + o[0], Y, Z + o[1]
    c = [M[0 * 4 + r] * wx + M[1 * 4 + r] * wy + M[2 * 4 + r] * wz + M[3 * 4 + r] for r in range(4)]
    if c[3] <= 1e-6:
        continue
    im = Image.open(pic[0])
    W, H = im.size
    px, py = (c[0] / c[3] + 1) / 2 * W, (1 - c[1] / c[3]) / 2 * H
    if 0 <= px < W and 0 <= py < H:
        d = (px - W / 2) ** 2 + (py - H / 2) ** 2
        if best is None or d < best[0]:
            best = (d, pic[0], px, py)
if best is None:
    sys.exit('not in any picture')
_, p, px, py = best
im = Image.open(p).convert('RGB')
box = (int(max(0, px - 120)), int(max(0, py - 90)), int(min(im.width, px + 120)), int(min(im.height, py + 90)))
c = im.crop(box).resize(((box[2] - box[0]) * 3, (box[3] - box[1]) * 3), Image.NEAREST)
dr = ImageDraw.Draw(c)
cx, cy = (px - box[0]) * 3, (py - box[1]) * 3
dr.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline=(255, 0, 0), width=3)
c.save(out)
print(os.path.basename(p), int(px), int(py))
