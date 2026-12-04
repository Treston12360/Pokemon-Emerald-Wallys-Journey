#!/usr/bin/env python3
"""Clean PNG walking strips from Brennan's JPEG sheets (Project Prism, 2026-12-04, day-11 answer 4: "you convert them
into PNGs so they can be useable"), with tools/prism/jpeg_clean.py.

usage: python3 -I tools/prism/jpeg_sheets.py [REPO]
Writes graphics/prism/sources/sheets/10_From_Brennan_day10/clean/<Name>.png: 9 frames of 32x32 in the game's order
(S, N, W, S step 1, S step 2, N step 1, N step 2, W step 1, W step 2), each frame's cell placed bottom-centred so the
feet stay where the sheet has them. people_ow.py reads these as finished strips (STRIP9).

- Brock (IMG_6250, "brock_two_sizes.jpg"): the big copy, drawn at 2x (checked: rebuilding the picture from one sample
  per 2x2 block matches it best at exactly 2.0); 3 columns (stand, step, step) x 4 rows (N, S, W, E), grid lines and
  cell green removed.
- Team Rocket grunts (IMG_6262, "team_rocket.jpg"): 2x RPG Maker grid, 4 columns (stand, step, stand, step) x 4 rows
  (S, W, E, N) per person; man in the 3rd-6th columns, woman 7th-10th; her last column is cut by the picture's
  edge (see rocket()). (The executive on the left is cut off at the picture's edge:
  only 2 of his 4 columns are there - not made.)
- Team Aqua grunts (IMG_6260) and Team Magma grunts (IMG_6261) are written as previews only (*_rough.png, not used
  by the game): those tables were enlarged 1.5x before being saved as JPEG; Aqua comes out recognisable but loses its
  white stripes, Magma is too blurred. Shown to Brennan on the day-12 review.
"""
import os
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jpeg_clean import clean  # noqa: E402

REPO = sys.argv[1] if len(sys.argv) > 1 else '.'
D = os.path.join(REPO, 'graphics/prism/sources/sheets/10_From_Brennan_day10')
OUT = os.path.join(D, 'clean')
ORDER = ['S0', 'N0', 'W0', 'S1', 'S2', 'N1', 'N2', 'W1', 'W2']


def strip(frames, name):
    os.makedirs(OUT, exist_ok=True)
    s = Image.new('RGBA', (32 * len(frames), 32), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        assert f.width <= 32 and f.height <= 32, (name, i, f.size)
        s.paste(f, (32 * i + (32 - f.width) // 2, 32 - f.height), f)
    s.save(os.path.join(OUT, name + '.png'))
    print(name, 'from', len(frames), 'frames')


def brock():
    xs = [(88, 136), (138, 190), (192, 240)]
    ys = [(1, 61), (63, 123), (125, 185), (187, 247)]
    cell = {}
    for r, d in enumerate('NSWE'):
        for c in range(3):
            cell[d + str(c)] = (xs[c][0], ys[r][0], xs[c][1], ys[r][1])
    keys = ORDER
    fr = clean(os.path.join(D, 'brock_two_sizes.jpg'), [cell[k] for k in keys], 2, [(86, 141, 86), (48, 79, 48)], 12,
               bg_dist=40)
    # cells are 24 or 26 wide: centre each on its cell, then trim to 32
    strip(fr, 'Brock')


def rocket():
    def cell(col, row):
        return (68 + 32 * col, 130 + 48 * row, 100 + 32 * col, min(320, 178 + 48 * row))
    rows = {'S': 0, 'W': 1, 'E': 2, 'N': 3}
    # grid cell c (0-based from the man's first column, content at x = 72 + 32c): man c 0-3, woman c 4-7. The woman's
    # last column (c 7) is cut off by the picture's right edge (x 318: ~3 px of her at 1x missing), so her second steps
    # use her first step column instead: S and N mirrored (RPG Maker's two steps are mirror images there), W as is.
    for name, c0, last_ok in (('RocketM', 0, True), ('RocketF', 4, False)):
        pick = {'S0': ('S', 0), 'N0': ('N', 0), 'W0': ('W', 0), 'S1': ('S', 1), 'S2': ('S', 3), 'N1': ('N', 1),
                'N2': ('N', 3), 'W1': ('W', 1), 'W2': ('W', 3)}
        if not last_ok:
            pick.update({'S2': ('S', 1), 'N2': ('N', 1), 'W2': ('W', 1)})
        boxes = [cell(c0 + pick[k][1], rows[pick[k][0]]) for k in ORDER]
        fr = clean(os.path.join(D, 'team_rocket.jpg'), boxes, 2, (255, 255, 255), 12, bg_dist=60, halo=1, halo_lum=200)
        if not last_ok:
            fr[ORDER.index('S2')] = fr[ORDER.index('S2')].transpose(Image.FLIP_LEFT_RIGHT)
            fr[ORDER.index('N2')] = fr[ORDER.index('N2')].transpose(Image.FLIP_LEFT_RIGHT)
        strip(fr, name)


def rough():
    for name, jpg, x0, cols, y0, y1 in (
            ('AquaMemberM', 'team_aqua_table.jpg', 112,
             [(20, 49), (52, 81), (91, 115), (123, 150), (155, 182), (190, 215), (220, 245)], 322, 370),
            ('AquaMemberF', 'team_aqua_table.jpg', 382,
             [(21, 49), (53, 82), (91, 116), (122, 151), (156, 185), (190, 215), (221, 246)], 322, 370),
            ('MagmaMemberF', 'team_magma_table.jpg', 187,
             [(31, 53), (56, 78), (86, 104), (111, 131), (139, 158), (164, 182), (188, 207)], 248, 292)):
        boxes = [(x0 + a - 2, y0, x0 + b + 3, y1) for a, b in cols]
        fr = clean(os.path.join(D, jpg), boxes, 1.5, (255, 255, 255), 12, bg_dist=60, halo=2, halo_lum=150)
        os.makedirs(OUT, exist_ok=True)
        s = Image.new('RGBA', (32 * len(fr), 32), (0, 0, 0, 0))
        for i, f in enumerate(fr):
            s.paste(f, (32 * i + (32 - f.width) // 2, 32 - f.height), f)
        s.save(os.path.join(OUT, name + '_rough.png'))
        print(name, 'rough preview (7 frames: S, N, W, S step, N step, W step, W step)')


def teams():
    """Brennan 2026-12-04 12:44, "team magma, team aqua": PNGs that went through JPEG compression (thousands of colours
    on white). All drawn at 2x (rebuild error best at 1.95-2.0). Magma: 4x4 cells of 32x48 (rows S, W, E, N; columns
    stand/step/stand/step) - the woman (purple hair under the hood) and the man. Aqua: 4x4 cells of 64x64, same order -
    the man (Team Aqua grunt)."""
    pick = {'S0': ('S', 0), 'N0': ('N', 0), 'W0': ('W', 0), 'S1': ('S', 1), 'S2': ('S', 3), 'N1': ('N', 1),
            'N2': ('N', 3), 'W1': ('W', 1), 'W2': ('W', 3)}
    rows = {'S': 0, 'W': 1, 'E': 2, 'N': 3}
    # colours: 12 for Magma; 16 for Aqua (with 12 his skin merged into his grey clothes)
    for name, png, cw, ch, k in (('MagmaMemberF', 'magma_grunt_woman.png', 32, 48, 12),
                                 ('MagmaMemberM', 'magma_grunt_man.png', 32, 48, 12),
                                 ('AquaMemberM', 'aqua_grunt_man.png', 64, 64, 16)):
        boxes = [(pick[k_][1] * cw, rows[pick[k_][0]] * ch, pick[k_][1] * cw + cw, rows[pick[k_][0]] * ch + ch) for k_ in ORDER]
        fr = clean(os.path.join(D, png), boxes, 2, (255, 255, 255), k, bg_dist=60, halo=1, halo_lum=200)
        strip(fr, name)


def may():
    """Brennan 2026-12-04 14:34, "third photo is Rival May": luckygirl88's "Pokemon BW May Sprite Sheet" (DeviantArt) - a
    JPEG-compressed PNG (thousands of colours on white). Its small 1x walking frames (top middle): row 1 south stand,
    north stand, north step; row 2 south step, west stand, west step; row 3 west step 2 (the other south/north step:
    mirrored). Boxes found by the pixels that differ from white, 1 px of margin."""
    d16 = os.path.join(REPO, 'graphics/prism/sources/sheets/12_From_Brennan_day16')
    box = {'S0': (61, 8, 85, 35), 'N0': (89, 9, 113, 35), 'N1': (119, 8, 143, 36), 'S1': (61, 39, 85, 68),
           'W0': (92, 39, 110, 66), 'W1': (123, 38, 141, 66), 'W2': (64, 71, 82, 99)}
    keys = ['S0', 'N0', 'W0', 'S1', 'N1', 'W1', 'W2']
    fr = dict(zip(keys, clean(os.path.join(d16, 'may_bw_luckygirl88.png'),
                              [(x0 - 1, y0 - 1, x1 + 1, y1 + 1) for x0, y0, x1, y1 in (box[k] for k in keys)],
                              1, (255, 255, 255), 10, bg_dist=60, halo=1, halo_lum=200)))   # 10: fewest stray dots
    fr['S2'] = fr['S1'].transpose(Image.FLIP_LEFT_RIGHT)
    fr['N2'] = fr['N1'].transpose(Image.FLIP_LEFT_RIGHT)
    global OUT
    out, OUT = OUT, os.path.join(d16, 'clean')
    strip([fr[k] for k in ORDER], 'RivalMayNormal')
    OUT = out


def phoebe():
    """Brennan 2026-12-04 15:04, "phoebe - 4th picture": a JPEG-compressed PNG (thousands of colours on purple
    #58447F). It holds the set twice: 1x on the left, 2x on the right (x 96-287: 3 columns stand/step/step of 64x64,
    rows north, south, west, east). The 2x copy is cleaned (one sample per 2x2 block - more to go on than the 1x one)."""
    d17 = os.path.join(REPO, 'graphics/prism/sources/sheets/13_From_Brennan_day17')
    at = {'S0': (0, 1), 'N0': (0, 0), 'W0': (0, 2), 'S1': (1, 1), 'S2': (2, 1), 'N1': (1, 0), 'N2': (2, 0),
          'W1': (1, 2), 'W2': (2, 2)}
    boxes = [(96 + at[k][0] * 64, at[k][1] * 64, 160 + at[k][0] * 64, 64 + at[k][1] * 64) for k in ORDER]
    fr = clean(os.path.join(d17, 'phoebe_sheet.png'), boxes, 2, (88, 68, 129), 14, bg_dist=40, halo=0)
    fr = [f.crop(f.getbbox()) for f in fr]
    global OUT
    out, OUT = OUT, os.path.join(d17, 'clean')
    strip(fr, 'Phoebe')
    OUT = out


def aqua_f2():
    """Brennan 2026-12-04 15:42, "use for team aqua overworld sprite if this one is better": a 2x RPG Maker sheet
    (4x4 cells of 64x64, rows S, W, E, N; columns stand/step/stand/step) saved through JPEG compression (thousands of
    colours on lavender #A098C1)."""
    d18 = os.path.join(REPO, 'graphics/prism/sources/sheets/14_From_Brennan_day18')
    pick = {'S0': ('S', 0), 'N0': ('N', 0), 'W0': ('W', 0), 'S1': ('S', 1), 'S2': ('S', 3), 'N1': ('N', 1),
            'N2': ('N', 3), 'W1': ('W', 1), 'W2': ('W', 3)}
    rows = {'S': 0, 'W': 1, 'E': 2, 'N': 3}
    boxes = [(pick[k][1] * 64, rows[pick[k][0]] * 64, pick[k][1] * 64 + 64, rows[pick[k][0]] * 64 + 64) for k in ORDER]
    fr = clean(os.path.join(d18, 'aqua_grunt_f_sheet2.png'), boxes, 2, (160, 152, 193), 14, bg_dist=40, halo=0)
    fr = [f.crop(f.getbbox()) for f in fr]
    global OUT
    out, OUT = OUT, os.path.join(d18, 'clean')
    strip(fr, 'AquaMemberF')
    OUT = out


if __name__ == '__main__':
    aqua_f2()
    phoebe()
    may()
    brock()
    rocket()
    rough()
    teams()
