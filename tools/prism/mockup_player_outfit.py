#!/usr/bin/env python3
"""Project Prism: the game's Nate and Rosa player outfits vs Black 2/White 2's own Nate and Rosa sheets (Brennan
2026-11-29 17:16 attached The Spriters Resource sheets "Pokemon Black 2 / White 2 - Overworld - Nate" (ripped by Dazz,
"No Credit Required!") and "... - Rosa" (ripped by redblueyellow, "No credit needed.") - we credit them anyway).

usage: mockup_player_outfit.py REPO B2W2_DIR OUTDIR
B2W2 sheets: 32x32 cells on magenta, a 33-px grid (x = 1 + 33*col, y = 1 + 33*row), green between; the fishing frames
are 64x64 cells from y = 529 on a 65-px pitch. Blocks (rows: up, down, left, right unless said):
  walk cols 0-2 rows 0-3 | run cols 4-6 rows 0-3 | bike cols 8-10 rows 0-3 (stand, step, step)
  rows 12-15 cols 0-3: arms-out pose (rows: up, down, left, right; maybe its surfing pose, NOT confirmed) | row 11 cols 0-3: throwing a Poke Ball (field move) | fishing 64x64 rows 16+
The game's outfit sheets: graphics/object_events/pics/people/wj_outfits/<who>/normal.png (18 frames of 16x32: 9 walking,
9 running; frame 0 down, 1 up, 2 left, 3-4 down steps, 5-6 up steps, 7-8 left steps), mach_bike.png (9 of 32x32),
surfing.png, field_move.png, fishing.png (32x32). Palettes: each PNG's own.
Writes outfits_compare.png and outfit_walk/ frames (walk, run, bike facing down and left, today vs B2W2, 4x).
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

REPO, B2, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)

def keyed(im):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if r > 200 and g < 60 and b > 200:
                px[x, y] = (0, 0, 0, 0)
    return im

def cell(sheet, col, row):
    x, y = 1 + 33 * col, 1 + 33 * row
    return keyed(sheet.crop((x, y, x + 32, y + 32)).convert('RGBA'))

def fish(sheet, col, row):
    x, y = 1 + 65 * col, 529 + 65 * row
    return keyed(sheet.crop((x, y, x + 64, y + 64)).convert('RGBA'))

def game(who, part):
    im = Image.open(os.path.join(REPO, 'graphics/object_events/pics/people/wj_outfits', who, part + '.png'))
    if im.mode == 'P':
        im.info['transparency'] = 0
    return im.convert('RGBA')

def frames(im, w):
    return [im.crop((i * w, 0, i * w + w, im.height)) for i in range(im.width // w)]

K = 4
rows = []
for who in ('nate', 'rosa'):
    sh = Image.open(os.path.join(B2, who + '.png')).convert('RGBA')
    n = frames(game(who, 'normal'), 16)
    bike = frames(game(who, 'mach_bike'), 32)
    surf = frames(game(who, 'surfing'), 32)
    fm = frames(game(who, 'field_move'), 32)
    fs = frames(game(who, 'fishing'), 32)
    rows.append((who.title() + ' - walking', [n[0], n[1], n[2], n[3]], [cell(sh, 0, 1), cell(sh, 0, 0), cell(sh, 0, 2), cell(sh, 1, 1)]))
    rows.append((who.title() + ' - running', [n[9], n[10], n[11], n[12]], [cell(sh, 4, 1), cell(sh, 4, 0), cell(sh, 4, 2), cell(sh, 5, 1)]))
    rows.append((who.title() + ' - bike', [bike[0], bike[1], bike[2], bike[3]], [cell(sh, 8, 1), cell(sh, 8, 0), cell(sh, 8, 2), cell(sh, 9, 1)]))
    rows.append((who.title() + ' - surfing  vs  B2W2 arms-out pose (not sure this is its surfing pose)', [surf[0], surf[2], surf[4], surf[1]], [cell(sh, 0, 13), cell(sh, 0, 12), cell(sh, 0, 14), cell(sh, 1, 13)]))
    rows.append((who.title() + ' - field move / throw', fm[:4], [cell(sh, c, 11) for c in range(4)]))
    fb = [fish(sh, c, 1) for c in range(4)]
    box = None
    for f in fb:
        b = f.getbbox(); box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    rows.append((who.title() + ' - fishing, facing down (cut to the rod)', fs[8:12], [f.crop(box) for f in fb]))
RW = 8 * 70 * 2 + 40
img = Image.new('RGB', (1700, len(rows) * (64 * K // 2 + 60) + 20), (255, 255, 255))
d = ImageDraw.Draw(img)
y = 10
for lab, now, b2 in rows:
    d.text((10, y), lab, fill=(20, 20, 20), font=F)
    d.text((10, y + 20), 'today', fill=(120, 30, 30), font=S); d.text((700, y + 20), 'Black 2/White 2', fill=(120, 30, 30), font=S)
    x = 10
    for f in now:
        g = f.resize((f.width * K, f.height * K), Image.NEAREST); img.paste(g, (x, y + 38), g); x += 150
    x = 700
    for f in b2:
        g = f.resize((f.width * K, f.height * K), Image.NEAREST); img.paste(g, (x, y + 38), g); x += max(150, g.width + 10)
    y += 32 * K + 60
img = img.crop((0, 0, 1700, y))
img.save(os.path.join(OUT, 'outfits_compare.png'))

# walking / running / biking, facing down then left, today vs B2W2 (4x), 8 seconds
os.makedirs(os.path.join(OUT, 'outfit_walk'), exist_ok=True)
seqs = []
for who in ('nate', 'rosa'):
    sh = Image.open(os.path.join(B2, who + '.png')).convert('RGBA')
    n = frames(game(who, 'normal'), 16); bike = frames(game(who, 'mach_bike'), 32)
    seqs.append((who.title(), [
        ('walk', [n[0], n[3], n[0], n[4]], [n[2], n[7], n[2], n[8]], 0, 1, 2),
        ('run', [n[9], n[12], n[9], n[13]], [n[11], n[16], n[11], n[17]], 4, 5, 6),
        ('bike', [bike[0], bike[3], bike[0], bike[4]], [bike[2], bike[7], bike[2], bike[8]], 8, 9, 10)], sh))
for t in range(240):
    fr = Image.new('RGB', (1280, 720), (236, 240, 232)); dd = ImageDraw.Draw(fr)
    facing = 'down' if t < 120 else 'left'
    dd.text((20, 10), 'today (left)  vs  Black 2/White 2 (right) - facing ' + facing, fill=(20, 20, 20), font=F)
    for i, (who, acts, sh) in enumerate(seqs):
        for j, (lab, down, left, c0, c1, c2) in enumerate(acts):
            k = (t // 8) % 4
            now = (down if facing == 'down' else left)[k]
            r = 1 if facing == 'down' else 2
            b2 = cell(sh, [c0, c1, c0, c2][k], r)
            x, y = 20 + j * 420, 50 + i * 330
            dd.text((x, y), '%s - %s' % (who, lab), fill=(20, 20, 20), font=S)
            g = now.resize((now.width * K, now.height * K), Image.NEAREST); fr.paste(g, (x + (128 - g.width) // 2 + 20, y + 30), g)
            g = b2.resize((128, 128), Image.NEAREST); fr.paste(g, (x + 200, y + 30), g)
    fr.save(os.path.join(OUT, 'outfit_walk', '%04d.png' % t))
print('ok')
