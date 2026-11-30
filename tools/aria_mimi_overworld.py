#!/usr/bin/env python3
"""Project ARIA: Mimi's overworld sprite (the Copycat, Saffron Gym, owner-approved draft "her ingame sprite looks good",
2026-11-15): the official FRLG Lass overworld recoloured - pink hair (+ its outline), white top, red skirt, blue ribbon.
Same recolour as tools/aria_copycat_sprites.py (draft B v3), written as the game's indexed sprite + JASC palette.
Run from the repo root: python3 tools/aria_mimi_overworld.py"""
from PIL import Image
G = 'graphics/object_events/'
PINK = [(255, 204, 214), (247, 148, 178), (214, 90, 140), (140, 52, 98)]
MAP = {6: PINK[1], 7: PINK[2], 13: PINK[3], 8: (222, 230, 238), 9: (255, 98, 90), 10: (197, 65, 65),
       11: (65, 172, 213), 12: (65, 106, 164)}
src = Image.open(G + 'pics/people/lass_frlg.png')
pal = src.getpalette()[:48]
cols = [tuple(pal[i*3:i*3+3]) for i in range(16)]
for i, c in MAP.items():
    cols[i] = c
c5 = lambda v: (v >> 3) << 3   # GBA 5-bit colour, as the build will store it
cols = [tuple(c5(v) for v in c) for c in cols]
out = src.copy()
out.putpalette([v for c in cols for v in c] + [0] * (768 - 48))
out.save(G + 'pics/people/mimi.png')
with open(G + 'palettes/mimi.pal', 'w') as f:
    f.write('JASC-PAL\r\n0100\r\n16\r\n' + ''.join('%d %d %d\r\n' % c for c in cols))
print('ok')
