# Mock-up of EBDX's Flamethrower (Plugins/Elite Battle DX/[002] Animation Code/Move Animations/FLAMETHROWER.rb)
# drawn over a Wally's Journey battle screenshot: the same steps, timings and numbers as the Ruby script, scaled from
# EBDX's 512x384 screen to the picture. Not the game: a picture of the idea.
# usage: ebdx_flame_mock.py BG.png FLAMES.png OUT_DIR ax ay cx cy user_zoom target_zoom [fg_mask.png]
import os
import random
import sys

import numpy as np
from PIL import Image, ImageEnhance

bg_path, fl_path, out = sys.argv[1:4]
ax, ay, cx, cy = map(float, sys.argv[4:8])
uz, tz = map(float, sys.argv[8:10])
os.makedirs(out, exist_ok=True)
random.seed(7)
bg = Image.open(bg_path).convert('RGBA')
W, H = bg.size
S = H / 384.0                                   # EBDX screen pixels -> picture pixels
sheet = Image.open(fl_path).convert('RGBA')     # 4 x 3 frames of 53x101
FW, FH = 53, 101
frames = {}
def flame(col, row, zx, zy, opacity, gray):
    key = (col, row, round(zx * S, 1), round(zy * S, 1), opacity // 8, gray // 8)
    if key not in frames:
        f = sheet.crop((col * FW, row * FH, col * FW + FW, row * FH + FH))
        w, h = max(1, int(FW * zx * S)), max(1, int(FH * zy * S))
        f = f.resize((w, h), Image.NEAREST)
        a = np.array(f).astype(float)
        if gray:
            g = a[..., :3].mean(-1, keepdims=True)
            t = min(gray, 255) / 255.0
            a[..., :3] = a[..., :3] * (1 - t) + g * t - min(gray, 255) * 2 / 8.0
        a[..., 3] *= max(0, min(255, opacity)) / 255.0
        frames[key] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return frames[key]

N = 16
fp = [dict(x=0.0, y=0.0, zx=uz, zy=uz, op=0, gray=0, col=0, row=random.randrange(3)) for _ in range(N)]
rndx = [random.randrange(64) for _ in range(N)]
rndy = [random.randrange(64) for _ in range(N)]
bg_op = 0
tint = 0.0
k = 0
def frame(i_loop, fade=False):
    global bg_op, tint, k
    img = bg.copy()
    # the scene darkens toward a deep red (fp["bg"]: colour 130,52,42 up to half opacity)
    over = Image.new('RGBA', (W, H), (130, 52, 42, int(bg_op)))
    img = Image.alpha_composite(img, over)
    for j, p in enumerate(fp):
        if p['op'] <= 0:
            continue
        f = flame(p['col'] // FW, p['row'], p['zx'], p['zy'], int(p['op']), int(p['gray']))
        img.alpha_composite(f, (int(p['x'] - 26 * p['zx'] * S), int(p['y'] - 101 * p['zy'] * S)))
    # the text box stays in front (the game draws battle effects behind it): GBA rows 112-159
    top = int(H * 112 / 160)
    img.paste(bg.crop((0, top, W, H)), (0, top))
    img.convert('RGB').save(os.path.join(out, 'f%04d.png' % k))
    k += 1

for i in range(132):
    for j, p in enumerate(fp):
        if p['op'] == 0 and p['gray'] == 0:
            p['zx'] = p['zy'] = uz
            p['x'], p['y'] = ax, ay + 50 * uz * S
        if j > i / 4:
            continue
        x2 = cx - 32 * tz * S + rndx[j] * tz * S
        y2 = cy - 32 * tz * S + rndy[j] * tz * S + 50 * tz * S
        x0, y0 = p['x'], p['y']
        p['x'] += (x2 - x0) * 0.1
        p['y'] += (y2 - y0) * 0.1
        p['zx'] -= (p['zx'] - tz) * 0.1
        p['zy'] -= (p['zy'] - tz) * 0.1
        if i % 4 == 0:
            p['col'] += FW
        if p['col'] >= 4 * FW:
            p['col'] = 0
        if (x2 - x0) * 0.1 < 1 * S and (y2 - y0) * 0.1 < 1 * S:   # (as the Ruby script: signed, not absolute)
            p['op'] -= 8
            p['gray'] += 8
            p['zx'] -= 0.02
            p['zy'] += 0.04
        else:
            p['op'] = min(255, p['op'] + 12)
    if bg_op < 255 * 0.5:
        bg_op += 5
    frame(i)
for t in range(20):
    bg_op = max(0, bg_op - 15)
    frame(132, fade=True)
print(k, 'frames')
