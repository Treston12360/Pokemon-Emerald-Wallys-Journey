#!/usr/bin/env python3
"""Project Prism P5: the Black-White overworld sprites in the Outfit Case's colours, like the back pictures.

usage: python3 -I tools/prism/ow_layers.py REPO [SHEET.png]
  Reads graphics/prism/ow/<outfit>/<strip>.pal (tools/prism/ow_diegowt.py: one palette per strip) and the outfits' own overworld palettes and layers
  (src/data/wj_outfits.h owPal / owLayers). Writes src/data/object_events/prism_ow_layers.h: for each palette slot of
  the Black-White sprite, its layer (0 none, 1 skin, 2 first colour, 3 second colour). src/wj_outfit.c PrismPlayerGfx
  recolours the Black-White palette with the colours picked in the Outfit Case (ApplyLayers, as for the outfit's own
  sprite); with "Default" picked it stays the artist's palette, and ENG-SPRITES then draws the full-colour pixels too
  (a recoloured palette no longer matches the full-colour tiles, so those are drawn with the recoloured 16 colours).
  SHEET.png (optional): the outfit's own walking frames and the Black-White ones, as drawn and recoloured with test
  colours (Lime, Purple, skin tone 5) - the same parts should change.

Brennan 2026-12-02 (day-4 review, Calem): "keep todays color, the grey." - the battle back pictures follow the Outfit
Case colours (tools/prism/back_layers.py); the overworld sprites now do too, so the two match. A slot takes the layer
of the nearest colour (CIE Lab) of the outfit's own overworld palette; OVERRIDES fixes it by hand where that is wrong.
"""
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
REPO = sys.argv[1]
SHEET = sys.argv[2] if len(sys.argv) > 2 else None
OUTFITS = {'nate': 'NATE', 'rosa': 'ROSA', 'hilbert': 'HILBERT', 'hilda': 'HILDA', 'elio': 'ELIO', 'selene': 'SELENE',
           'lucas': 'LUCAS', 'dawn': 'DAWN', 'victor': 'VICTOR', 'gloria': 'GLORIA', 'calem': 'CALEM', 'serena': 'SERENA',
           'ethan': 'ETHAN', 'lyra': 'LYRA', 'brendan': 'BRENDAN', 'may': 'MAY', 'red': 'RED', 'leaf': 'LEAF'}
SKIN, PRIMARY, SECONDARY = 1, 2, 3
STRIPS = [('normal', 'Normal'), ('mach_bike', 'MachBike'), ('surfing', 'Surfing'), ('field_move', 'FieldMove'), ('fishing', 'Fishing'),
          ('acro_bike', 'AcroBike'), ('watering', 'Watering'), ('decorating', 'Decorating')]   # (the last 3: the players,
#                                                                tools/prism/players_bw.py - Brennan 2026-12-07, day 23)
# Brennan 2026-12-03 (day-5 review): "The only one that needed to be changed was Calems to the grey. Everyone else's
# stays whatever color they were before." - only these take the Outfit Case's colours; the others' tables are all 0
# (no layer: the artist's palette, and the full colours drawn); the check sheet still shows every outfit
RECOLOUR = {'calem'}
# Brennan 2026-12-09 20:52 (day-39 answer, on the Outfit Case): "make sure you can change the colors for color 1 and
# color 2 make sure they change, look into this" - every outfit's Black-White sprites take the colours picked now; a
# colour left on "Default" still keeps the artist's colours (ApplyLayers: 0xFFFF), as the day-5 answer wanted
RECOLOUR = set(OUTFITS)
# outfit -> {'rrggbb': layer} in any of its strips, by hand (checked on the sheet): the dark reds of Hilbert's cap
# (Black/White's own sheet) are the cap's colour, not skin; Dawn's mid-blue hair stays (the game's Dawn's dark hair is
# on no layer)
# ... Calem's (tebited15) darkest cap red is the cap's colour, his light jacket blue the jacket's
OVERRIDES = {'hilbert': {'985868': PRIMARY, 'a05068': PRIMARY}, 'dawn': {'386088': 0},
             'calem': {'701028': PRIMARY, '406888': SECONDARY}}
TEST = {SKIN: (17, 11, 7), PRIMARY: (18, 31, 6), SECONDARY: (18, 8, 28)}


def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def rgb555(c):
    return ((c & 31) * 255 // 31, ((c >> 5) & 31) * 255 // 31, ((c >> 10) & 31) * 255 // 31)


def to555(rgb):
    return (rgb[0] >> 3) | ((rgb[1] >> 3) << 5) | ((rgb[2] >> 3) << 10)


def jasc(path):
    lines = open(path).read().split()
    n = int(lines[2])
    return [tuple(int(v) for v in lines[3 + 3 * i:6 + 3 * i]) for i in range(n)]


def apply_layers(pal555, layers, colours):
    """src/wj_outfit.c ApplyLayers, on a 16-colour BGR555 palette"""
    grey = lambda c: ((c & 31) * 77 + ((c >> 5) & 31) * 151 + ((c >> 10) & 31) * 28) >> 8
    white = [1, 1, 1, 1]
    for i in range(1, 16):
        if layers[i] and grey(pal555[i]) > white[layers[i]]:
            white[layers[i]] = grey(pal555[i])
    out = [pal555[0]]
    for i in range(1, 16):
        L = layers[i]
        if L == 0 or L not in colours:
            out.append(pal555[i])
            continue
        r, g, b = colours[L]
        gr, w = grey(pal555[i]), white[L]
        out.append(min(31, r * gr // w) | (min(31, g * gr // w) << 5) | (min(31, b * gr // w) << 10))
    return out


def own_sheet(name, opal):
    """the outfit's own walking frames as a P-mode picture"""
    own = Image.open(os.path.join(REPO, 'graphics/object_events/pics/people/wj_outfits/%s/normal.png' % name))
    return own.crop((0, 0, 16 * 3, own.height))


def as_p(path, pal_rgb, w, n):
    im = Image.open(path).convert('RGBA').crop((0, 0, w * n, 32))
    q = Image.new('P', im.size, 0)
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            p = px[x, y]
            if p[3]:
                q.putpixel((x, y), min(range(1, 16), key=lambda k: sum((a - b) ** 2 for a, b in zip(pal_rgb[k], p[:3]))))
    return q


def coloured(im, pal555):
    flat = []
    for c in pal555:
        flat += list(rgb555(c))
    k = im.copy()
    k.putpalette(flat + [0] * (768 - len(flat)))
    k = k.convert('RGB')
    bg = Image.new('RGB', k.size, (120, 200, 160))
    bg.paste(k, (0, 0), Image.fromarray((np.array(im) != 0).astype(np.uint8) * 255))
    return bg.resize((bg.width * 4, bg.height * 4), Image.NEAREST)


def main():
    s = open(os.path.join(REPO, 'src/data/wj_outfits.h')).read()
    blocks = dict(re.findall(r'\n    \[WJ_OUTFIT_(\w+)\] = \{(.*?)\n    \},', s, re.S))   # (not the array's own [WJ_OUTFIT_COUNT])
    rows = []
    tiles = []
    for name, key in OUTFITS.items():
        body = blocks[key]
        opal = [int(x, 16) for x in re.search(r'\.owPal = \{([^}]*)\}', body).group(1).replace('0x', '').split(',')]
        olay = [int(x) for x in re.search(r'\.owLayers = \{([^}]*)\}', body).group(1).split(',')]
        slots = [i for i in range(1, 16) if opal[i] != opal[0]]
        plab = lab(np.array([rgb555(opal[i]) for i in slots], float))
        out = [coloured(own_sheet(name, opal), opal), coloured(own_sheet(name, opal), apply_layers(opal, olay, TEST))]
        for strip, cname in STRIPS:
            if not os.path.exists(os.path.join(REPO, 'graphics/prism/ow/%s/%s.pal' % (name, strip))):
                continue                                     # (Victor, Gloria: walking only)
            bw = jasc(os.path.join(REPO, 'graphics/prism/ow/%s/%s.pal' % (name, strip)))
            layers = [0]
            for i in range(1, 16):
                d = ((lab(np.array(bw[i], float))[None, :] - plab) ** 2).sum(-1)
                layers.append(olay[slots[int(np.argmin(d))]])
            for hexc, L in OVERRIDES.get(name, {}).items():
                c = tuple(int(hexc[k:k + 2], 16) for k in (0, 2, 4))
                for i in range(1, 16):
                    if tuple(bw[i]) == c:
                        layers[i] = L
            rows.append('static const u8 sPrismOwLayers_%s%s[16] = {%s};' % (name.capitalize(), cname,
                                                                            ', '.join(map(str, layers if name in RECOLOUR else [0] * 16))))
            print(name, strip, layers)
            if SHEET and strip in ('normal', 'surfing'):
                im = as_p(os.path.join(REPO, 'graphics/prism/ow/%s/%s.png' % (name, strip)), bw, 32, 3)
                bw555 = [to555(c) for c in bw]
                out += [coloured(im, bw555), coloured(im, apply_layers(bw555, layers, TEST))]
        if SHEET:
            t = Image.new('RGB', (sum(o.width for o in out) + 10 * len(out), max(o.height for o in out) + 16), (255, 255, 255))
            x = 0
            for o in out:
                t.paste(o, (x, 16))
                x += o.width + 10
            ImageDraw.Draw(t).text((2, 2), '%s: own (as drawn, recoloured); Black-White walking, then surfing (as drawn, '
                                   'recoloured each)' % name, fill=(0, 0, 0))
            tiles.append(t)
    hdr = ['// Project Prism P5 - made by tools/prism/ow_layers.py (do not edit): each Black-White overworld strip palette',
           '// slot\'s Outfit Case layer (0 none, 1 skin, 2 first colour, 3 second colour). Brennan 2026-12-02: "keep todays',
           '// color, the grey." - the Black-White sprites take the colours picked in the Outfit Case, like the outfit\'s own.'] + rows
    open(os.path.join(REPO, 'src/data/object_events/prism_ow_layers.h'), 'w').write('\n'.join(hdr) + '\n')
    if SHEET and tiles:
        W = max(t.width for t in tiles)
        c = Image.new('RGB', (W, sum(t.height for t in tiles)), (255, 255, 255))
        y = 0
        for t in tiles:
            c.paste(t, (0, y))
            y += t.height
        c.save(SHEET)

main()
