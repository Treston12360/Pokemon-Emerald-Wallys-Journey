#!/usr/bin/env python3
"""Swimmers standing on land (SwimmerMLand, SwimmerFLand) for Project Prism - Brennan 2026-12-04 13:12: "try using that
code (if it helps) and the 4th picture to build the missing swimmers by using the original palette and outfit."

Brennan's make_land_swimmers.py's way (the water swimmer's head on a walking body, the outfit painted on by height bands),
with what his body base and the game's water swimmers need:
- the body base (walk_body_base.png, 1x, 30x40 cells, rows S W E N, columns stand/step/stand/step) is 36 px tall - it
  is shrunk to the water swimmers' scale first (an area filter, then every pixel snapped back to the base's own colours);
- each frame's neck is found (the narrowest row under the head) and the base's bald head above it is replaced by the
  water swimmer's head (Black/White, DiegoWT's trSwimmer sheets as already used for SwimmerMWater/FWater), the head's
  chin on that neck;
- the body's skin takes the swimmer's own skin colours; the outfit: his trunks (hips), her one-piece swimsuit (torso and
  hips), in the colours of the water swimmer's own palette.

usage: python3 -I tools/prism/land_swimmers.py [REPO]  -> graphics/prism/sources/sheets/10_From_Brennan_day10/clean/
       SwimmerMLand.png, SwimmerFLand.png (9 frames of 32x32 in the game's order)
"""
import os
import sys
from PIL import Image

REPO = sys.argv[1] if len(sys.argv) > 1 else '.'
P = lambda *a: os.path.join(REPO, *a)
D = P('graphics/prism/sources/sheets/10_From_Brennan_day10')
BASE_SKIN = [(248, 208, 184), (246, 184, 141), (208, 152, 112)]          # light, mid, shade
BASE_PAL = BASE_SKIN + [(0, 0, 0), (113, 72, 45), (247, 239, 232), (86, 114, 133)]
SWIM = {
    # name: (water strip, skin light/mid/shade, outfit light/dark, outfit kind, target height)
    'SwimmerMLand': ('SwimmerMWater', [(227, 179, 143), (172, 108, 70), (104, 48, 24)],
                     [(112, 120, 144), (64, 64, 72)], 'trunks', 26),
    'SwimmerFLand': ('SwimmerFWater', [(245, 208, 186), (211, 160, 123), (192, 112, 80)],
                     [(72, 168, 56), (56, 128, 0)], 'suit', 26),
}
ORDER = [('S', 0), ('N', 0), ('W', 0), ('S', 1), ('S', 3), ('N', 1), ('N', 3), ('W', 1), ('W', 3)]
ROWS = {'S': 0, 'W': 1, 'E': 2, 'N': 3}


def near(c, pal):
    return min(pal, key=lambda q: (q[0] - c[0]) ** 2 + (q[1] - c[1]) ** 2 + (q[2] - c[2]) ** 2)


def shrink(cell, k):
    w, h = round(cell.width * k), round(cell.height * k)
    prem = Image.new('RGBA', cell.size, (0, 0, 0, 0))
    prem.paste(cell, (0, 0), cell)
    small = prem.resize((w, h), Image.BOX)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sp, op = small.load(), out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = sp[x, y]
            if a >= 128:
                op[x, y] = near((r * 255 // a, g * 255 // a, b * 255 // a), BASE_PAL) + (255,)
    return out


RIPPLE = {(233, 231, 247), (232, 232, 248)}   # the water line's white (the male's cap shares it, but only high up)


def head_of(strip, idx):
    """The water swimmer's head: the frame's rows above the water line (the first row, below the head's top, holding
    4 or more ripple-white pixels); ripple-white splashes in the 4 rows above that line are dropped."""
    f = strip.crop((32 * idx, 0, 32 * idx + 32, 32))
    px = f.load()
    top = f.getbbox()[1]
    line = next(y for y in range(top + 8, 32) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in RIPPLE) >= 4)
    for y in range(line - 4, line):
        for x in range(32):
            if px[x, y][3] and px[x, y][:3] in RIPPLE:
                px[x, y] = (0, 0, 0, 0)
    h = f.crop((0, top, 32, line))
    return h, h.getbbox()


def neck_of(body):
    px = body.load()
    bb = body.getbbox()
    widths = [sum(1 for x in range(body.width) if px[x, y][3]) for y in range(body.height)]
    top, bot = bb[1], bb[3]
    lo, hi = top + (bot - top) * 35 // 100, top + (bot - top) * 70 // 100
    return min(range(lo, hi), key=lambda y: (widths[y], y))


def build(name):
    water, skin, suit, kind, target = SWIM[name]
    base = Image.open(os.path.join(D, 'walk_body_base.png')).convert('RGBA')
    strip = Image.open(P('graphics/prism/ow/people', water + '.png')).convert('RGBA')
    k = target / 36.0
    heads = {'S': head_of(strip, 0), 'N': head_of(strip, 1), 'W': head_of(strip, 2)}
    frames = []
    for d, c in ORDER:
        cell = base.crop((c * 30, ROWS[d] * 40, c * 30 + 30, ROWS[d] * 40 + 40))
        body = shrink(cell, k)
        neck = neck_of(body)
        bb = body.getbbox()
        bp = body.load()
        # skin -> the swimmer's skin; outfit by height band (below the neck)
        btop, bbot = neck + 1, bb[3]
        bh = bbot - btop
        xs = [x for x in range(body.width) if any(bp[x, y][3] for y in range(btop, bbot))]
        cx = (min(xs) + max(xs)) / 2
        for y in range(body.height):
            for x in range(body.width):
                p = bp[x, y]
                if not p[3]:
                    continue
                q = p[:3]
                if q in BASE_SKIN:
                    i = BASE_SKIN.index(q)
                    rel = (y - btop) / max(1, bh)
                    torso = abs(x - cx) <= 3.5
                    if kind == 'trunks' and y > neck and 0.42 <= rel <= 0.62:
                        q = suit[0] if i == 0 else suit[1]
                    elif kind == 'suit' and y > neck and 0.05 <= rel <= 0.62 and (torso or rel >= 0.42):
                        q = suit[0] if i == 0 else suit[1]
                    else:
                        q = skin[i]
                bp[x, y] = q + (255,)
        # the head: clear the base's head above the neck, then the swimmer's head with its chin on the neck
        for y in range(0, neck + 1):
            for x in range(body.width):
                bp[x, y] = (0, 0, 0, 0)
        hd, hbb = heads['W' if d in 'WE' else d]
        hd = hd.crop((hbb[0], 0, hbb[2], hd.height))
        frame = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        ox, oy = (32 - body.width) // 2, 32 - body.height
        frame.paste(body, (ox, oy), body)
        hx = ox + round(cx) - hd.width // 2
        frame.paste(hd, (hx, oy + neck + 1 - hd.height), hd)
        if d == 'E':
            frame = frame.transpose(Image.FLIP_LEFT_RIGHT)
        frames.append(frame)
    out = Image.new('RGBA', (32 * 9, 32), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        out.paste(f, (32 * i, 0), f)
    os.makedirs(os.path.join(D, 'clean'), exist_ok=True)
    out.save(os.path.join(D, 'clean', name + '.png'))
    print(name, 'made')


if __name__ == '__main__':
    for n in SWIM:
        build(n)
