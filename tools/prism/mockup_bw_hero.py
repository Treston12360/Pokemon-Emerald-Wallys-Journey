#!/usr/bin/env python3
"""Project Prism: the game's Hilbert and Hilda outfits vs Black/White's own sheet (Brennan 2026-11-29 18:10 attached
The Spriters Resource "Pokemon Black / White - Friendly Characters - Hero (M/F) Overworld", 760x480, "Ripped by
Barubary. No need for credit, but don't claim as your own.").

usage: mockup_bw_hero.py REPO BW_SHEET DIEGO_DIR OUTDIR
BW sheet: 32x32 cells in green panels on magenta. Hilbert's panels (Hilda's are 140 px lower, strips 4 px left):
  walk (4,4) 3x4 | run (112,4) 3x4 | arms-out "wobble" (212,4) 4x4 | bike (344,4) 3x4 | rows up, down, left, right
  Poke Ball throw: strip (596,40) 4 frames | fishing: (4,284) [Hilda (268,284)] 4x3 cells of 64x64, reading order
  1-4 face down, 5-8 left, 9-11 + 0 up. No surfing frames: surfing comes from DiegoWT's Gen 4-style sheet (as for
  Nate/Rosa, Brennan 18:0x), DIEGO_DIR = .../OW PACK/BW Protagonists (RMXP 4x4 at 2x, rows down, left, right, up).
Writes bw_hero_compare.png and bw_hero_walk/ frames (walk, run, bike facing down then left, 4x).
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

REPO, BW, DG, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
KEY = {(255, 0, 255), (88, 144, 88), (56, 144, 88)}
SHEET = Image.open(BW).convert('RGBA')
P = {'hilbert': dict(walk=(4, 4), run=(112, 4), bike=(344, 4), throw=(596, 40), fish=(4, 284)),
     'hilda': dict(walk=(4, 144), run=(112, 144), bike=(344, 144), throw=(592, 180), fish=(268, 284))}

def keyed(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y][:3] in KEY:
                px[x, y] = (0, 0, 0, 0)
    return im

def cell(who, part, col, row, size=32):
    x0, y0 = P[who][part]
    x, y = x0 + size * col, y0 + size * row
    return keyed(SHEET.crop((x, y, x + size, y + size)).convert('RGBA'))

def game(who, part):
    im = Image.open(os.path.join(REPO, 'graphics/object_events/pics/people/wj_outfits', who, part + '.png'))
    if im.mode == 'P':
        im.info['transparency'] = 0
    return im.convert('RGBA')

def frames(im, w):
    return [im.crop((i * w, 0, i * w + w, im.height)) for i in range(im.width // w)]

def diego(who, col, row):
    im = Image.open(os.path.join(DG, 'trProtag_%sSurf.png' % ('Boy' if who == 'hilbert' else 'Girl'))).convert('RGBA')
    im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    return im.crop((col * 32, row * 32, col * 32 + 32, row * 32 + 32))

def crop_union(fs):
    box = None
    for f in fs:
        b = f.getbbox(); box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    return [f.crop(box) for f in fs]

K = 4
rows = []
for who in ('hilbert', 'hilda'):
    W = who.title()
    n = frames(game(who, 'normal'), 16)
    bike = frames(game(who, 'mach_bike'), 32)
    surf = frames(game(who, 'surfing'), 32)
    fm = frames(game(who, 'field_move'), 32)
    fs = frames(game(who, 'fishing'), 32)
    rows.append((W + ' - walking (down, up, left, step)', [n[0], n[1], n[2], n[3]], 'Black/White',
                 [cell(who, 'walk', 0, 1), cell(who, 'walk', 0, 0), cell(who, 'walk', 0, 2), cell(who, 'walk', 1, 1)]))
    rows.append((W + ' - running', [n[9], n[10], n[11], n[12]], 'Black/White',
                 [cell(who, 'run', 0, 1), cell(who, 'run', 0, 0), cell(who, 'run', 0, 2), cell(who, 'run', 1, 1)]))
    rows.append((W + ' - bike', [bike[0], bike[1], bike[2], bike[3]], 'Black/White',
                 [cell(who, 'bike', 0, 1), cell(who, 'bike', 0, 0), cell(who, 'bike', 0, 2), cell(who, 'bike', 1, 1)]))
    rows.append((W + ' - surfing (Black/White has none: DiegoWT\'s, as chosen for Nate/Rosa)', [surf[0], surf[2], surf[4], surf[1]],
                 'DiegoWT (Gen 4 style)', [diego(who, 0, 0), diego(who, 0, 3), diego(who, 0, 1), diego(who, 1, 0)]))
    rows.append((W + ' - field move / Poke Ball throw', fm[:4], 'Black/White', [cell(who, 'throw', c, 0) for c in range(4)]))
    fb = [cell(who, 'fish', i % 4, i // 4, 64) for i in (1, 2, 3, 4)]
    rows.append((W + ' - fishing, facing down (cut to the rod)', fs[8:12], 'Black/White', crop_union(fb)))

img = Image.new('RGB', (1700, len(rows) * (32 * K + 60) + 20), (255, 255, 255))
d = ImageDraw.Draw(img)
y = 10
for lab, now, src, new in rows:
    d.text((10, y), lab, fill=(20, 20, 20), font=F)
    d.text((10, y + 20), 'today', fill=(120, 30, 30), font=S); d.text((700, y + 20), src, fill=(120, 30, 30), font=S)
    x = 10
    for f in now:
        g = f.resize((f.width * K, f.height * K), Image.NEAREST); img.paste(g, (x, y + 38), g); x += 150
    x = 700
    for f in new:
        g = f.resize((f.width * K, f.height * K), Image.NEAREST); img.paste(g, (x, y + 38), g); x += max(150, g.width + 10)
    y += 32 * K + 60
img.crop((0, 0, 1700, y)).save(os.path.join(OUT, 'bw_hero_compare.png'))

os.makedirs(os.path.join(OUT, 'bw_hero_walk'), exist_ok=True)
for t in range(240):
    fr = Image.new('RGB', (1280, 720), (236, 240, 232)); dd = ImageDraw.Draw(fr)
    facing = 'down' if t < 120 else 'left'
    dd.text((20, 10), 'today (left)  vs  Black/White (right) - facing ' + facing, fill=(20, 20, 20), font=F)
    k = (t // 8) % 4
    for i, who in enumerate(('hilbert', 'hilda')):
        n = frames(game(who, 'normal'), 16); bike = frames(game(who, 'mach_bike'), 32)
        acts = [('walk', [n[0], n[3], n[0], n[4]], [n[2], n[7], n[2], n[8]]),
                ('run', [n[9], n[12], n[9], n[13]], [n[11], n[16], n[11], n[17]]),
                ('bike', [bike[0], bike[3], bike[0], bike[4]], [bike[2], bike[7], bike[2], bike[8]])]
        for j, (lab, down, left) in enumerate(acts):
            now = (down if facing == 'down' else left)[k]
            r = 1 if facing == 'down' else 2
            new = cell(who, lab, [0, 1, 0, 2][k], r)
            x, y = 20 + j * 420, 50 + i * 330
            dd.text((x, y), '%s - %s' % (who.title(), lab), fill=(20, 20, 20), font=S)
            g = now.resize((now.width * K, now.height * K), Image.NEAREST); fr.paste(g, (x + (128 - g.width) // 2 + 20, y + 30), g)
            g = new.resize((128, 128), Image.NEAREST); fr.paste(g, (x + 200, y + 30), g)
    fr.save(os.path.join(OUT, 'bw_hero_walk', '%04d.png' % t))
print('ok')
