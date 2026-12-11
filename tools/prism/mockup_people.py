#!/usr/bin/env python3
"""Project Prism: overworld people now vs Black 2/White 2, and followers now vs Black 2/White 2 (Brennan 2026-11-29
16:40 attached The Spriters Resource sheets "Pokemon Black 2 / White 2 - Overworld - Overworld Entities" and
"... - Pokemon Overworld"; kept outside the repo: /home/claude/prism_src/b2w2/ on the work machine).

usage: mockup_people.py REPO ENTITIES.png POKEMON_OW.png OUTDIR
Each B2W2 frame is 32x32 on a coloured block; the block colour is see-through. The B2W2 characters below were
matched to the game's people BY EYE (the sheet has no names) - the closest look-alike, not a confirmed identity.
Game people: graphics/object_events/pics/people/<name>.png, 16x32 frames, frame 0 = facing down.
Outputs: people_now_vs_b2w2.png (front frames, 6x), follower_now_vs_b2w2.png (Zangoose: the game's follower sheet
and B2W2's block, 4x).
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

REPO, ENT, PKM, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
# game sprite name -> (x, y) of the B2W2 front-facing frame in ENTITIES.png, and its block colour
# and the game's palette for that person (its graphics info's paletteTag in object_event_graphics_info.h -> the
# palette file in object_event_graphics.h; the PNGs' own palettes are not the ones the game uses)
PEOPLE = [('Hiker', 'hiker', (736, 736), 'npc_1'), ('Youngster', 'youngster', (256, 384), 'npc_1'),
          ('Policeman', 'policeman', (672, 864), 'npc_blue'), ('Sailor', 'sailor', (544, 5152), 'npc_1'),
          ('Scientist', 'scientist_1', (928, 864), 'npc_3'), ('Nurse', 'nurse', (544, 992), 'npc_1'),
          ('Steven', 'steven', (576, 3936), 'npc_4'), ('Old man', 'old_man', (576, 288), 'npc_4'),
          ('Gentleman', 'gentleman', (512, 480), 'npc_3')]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
ent = Image.open(ENT).convert('RGBA')

def keyed(img, key):
    """the block colour made see-through"""
    img = img.copy(); px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][:3] == key[:3]:
                px[x, y] = (0, 0, 0, 0)
    return img

def game_frame(name, pal, k=0):
    im = Image.open(os.path.join(REPO, 'graphics/object_events/pics/people', name + '.png'))
    v = open(os.path.join(REPO, 'graphics/object_events/palettes', pal + '.pal')).read().split()
    im.putpalette([int(t) for t in v[3:3 + 3 * int(v[2])]])
    im.info['transparency'] = 0
    im = im.convert('RGBA')
    return im.crop((16 * k, 0, 16 * k + 16, 32))

K, CW, CH = 6, 230, 32 * 6 + 10
out = Image.new('RGB', (len(PEOPLE) * (CW + 10), 2 * (CH + 52) + 10), (255, 255, 255))
for i, (label, name, (x, y), pal) in enumerate(PEOPLE):
    b2 = ent.crop((x, y, x + 32, y + 32))
    b2 = keyed(b2, ent.getpixel((x, y)))
    for r, (img, sub) in enumerate([(game_frame(name, pal), 'now (16x32)'), (b2, 'Black 2/White 2 (32x32)')]):
        big = img.resize((img.width * K, img.height * K), Image.NEAREST)
        c = Image.new('RGB', (CW, CH + 52), (236, 240, 232))
        c.paste(big, ((CW - big.width) // 2, CH - big.height), big)
        d = ImageDraw.Draw(c)
        d.rectangle((0, CH, CW, CH + 52), fill=(40, 44, 52))
        d.text((8, CH + 3), label, fill=(255, 255, 255), font=F)
        d.text((8, CH + 28), sub, fill=(200, 205, 210), font=S)
        out.paste(c, (i * (CW + 10), r * (CH + 62)))
out.save(os.path.join(OUT, 'people_now_vs_b2w2.png'))

# follower: Zangoose - the game's overworld.png and B2W2's block (x 448, y 3168, 64x128)
d = os.path.join(REPO, 'graphics/pokemon/zangoose')
g = Image.open(os.path.join(d, 'overworld.png'))
v = open(os.path.join(d, 'overworld_normal.pal')).read().split()
g.putpalette([int(t) for t in v[3:3 + 3 * int(v[2])]]); g.info['transparency'] = 0; g = g.convert('RGBA')
pk = Image.open(PKM).convert('RGBA')
blk = keyed(pk.crop((448, 3168, 512, 3296)), pk.getpixel((448, 3168)))
# B2W2 block: 2 columns x 4 rows (up, down, left, right) -> one row like the game's sheet
row = Image.new('RGBA', (32 * 8, 32), (0, 0, 0, 0))
for r in range(4):
    for c in range(2):
        row.alpha_composite(blk.crop((32 * c, 32 * r, 32 * c + 32, 32 * r + 32)), ((r * 2 + c) * 32, 0))
fo = Image.new('RGB', (32 * 8 * 4 + 260, 2 * (32 * 4 + 20) + 10), (236, 240, 232))
dr = ImageDraw.Draw(fo)
for r, (img, lab) in enumerate([(g, 'Zangoose - now'), (row, 'Zangoose - B2W2')]):
    big = img.resize((img.width * 4, img.height * 4), Image.NEAREST)
    fo.paste(big, (250, 10 + r * (32 * 4 + 20)), big)
    dr.text((10, 60 + r * (32 * 4 + 20)), lab, fill=(40, 44, 52), font=F)
fo.save(os.path.join(OUT, 'follower_now_vs_b2w2.png'))
print('ok')
