#!/usr/bin/env python3
"""Project Prism P5: which part of each Black-White back picture takes which Outfit Case colour.

usage: python3 -I tools/prism/back_layers.py REPO BACKS_DIR [SHEET.png]
  BACKS_DIR  pc_data/prism/backs (the p~<outfit>.png strips from outfit_backs.py). Writes p~<outfit>-l.png next to
             each: the same size, one grey level per pixel - 0 keeps its colour, 80 skin, 160 first colour, 240
             second colour (the Outfit Case's layers, src/wj_outfit.c LAYER_SKIN / LAYER_PRIMARY / LAYER_SECONDARY).
  SHEET.png  (optional) a check sheet: for every outfit the game's own picture and the new back, each as drawn and
             recoloured with the same test colours, so the same parts should change colour on both.

Brennan 2026-12-02 (day-4 review, Calem): "keep todays color, the grey." - today's colours are the ones picked in the
Outfit Case, and the new backs kept their artists' colours. prism_bw.c now recolours a new back the way wj_outfit.c
ApplyLayers recolours the game's own: each pixel keeps its shade (its grey level next to the brightest of its layer)
times the colour picked; a layer left on "Default" keeps the artist's colours.

How a colour of the new back finds its layer: the nearest colour (CIE Lab) of the outfit's own picture in the game
(its back sprite, or its front picture for the outfits with no back sprite), whose palette slot has a layer in
src/data/wj_outfits.h. Where that picks the wrong part (a colour of one part close to another part's), OVERRIDES
below says the layer by hand.
"""
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

REPO, BACKS = sys.argv[1:3]
SHEET = sys.argv[3] if len(sys.argv) > 3 else None
NAMES = {'red': 'RED', 'nate': 'NATE', 'rosa': 'ROSA', 'hilbert': 'HILBERT', 'hilda': 'HILDA', 'lyra': 'LYRA',
         'lucas': 'LUCAS', 'dawn': 'DAWN', 'calem': 'CALEM', 'elio': 'ELIO', 'selene': 'SELENE', 'victor': 'VICTOR',
         'gloria': 'GLORIA', 'serena': 'SERENA'}
# Brennan 2026-12-03 (day-5 review): "The only one that needed to be changed was Calems to the grey. Everyone else's
# stays whatever color they were before." - only these get a layer file (the others keep the artist's colours); the
# check sheet still shows every outfit
RECOLOUR = {'calem'}
# Brennan 2026-12-09 20:52 (day-39 answer): "make sure you can change the colors for color 1 and color 2 make sure they
# change, look into this" - every outfit's back picture takes the colours picked too, as its overworld sprites now do; a
# colour left on "Default" keeps the artist's colours
RECOLOUR = set(NAMES)
SKIN, PRIMARY, SECONDARY = 1, 2, 3
# outfit -> [(colour in the new back, 'rrggbb'), layer] chosen by hand (0 keeps the artist's colour), each checked on
# the check sheet against the game's own picture:
OVERRIDES = {
    # Calem: hair stays (the game's Calem has black hair on no layer); the jacket's darker and lighter blues are the
    # jacket too (layer 3, like the game's navy jacket); the light grey on the shirt is no layer
    'calem': [('684838', 0), ('705038', 0), ('806860', 0), ('503020', 0), ('c8c0a8', 0),
              ('5888a0', SECONDARY), ('203850', SECONDARY), ('122843', SECONDARY)],
    # Hilda: the vest is layer 3 like the game's (her shorts are layer 3 in her front picture too); the grey shine on
    # her hair is skin like the rest of her hair (the game's Hilda's hair is on the skin layer); the white top's shade
    # is no layer
    'hilda': [('384040', SECONDARY), ('787870', SKIN), ('d0c8c0', 0)],
    # Selene: the yellow shirt is no layer (it came out as skin); her lightest skin is skin
    'selene': [('d8c47f', 0), ('f8d0b8', SKIN)],
    # Victor: the backpack's browns are no layer
    'victor': [('8f5533', 0), ('46322b', 0)],
    # Gloria: the Poke Ball in her hand is no layer
    'gloria': [('dc0143', 0), ('9c0130', 0)],
}


def serena_hair(a, opaque, layer):
    """Serena: her hair keeps its colour (the game's Serena's hair is on no layer); DestvoL's hair browns came out as
    skin - the darker of the skin-layer colours (red below 0xc8) are hair"""
    layer[(layer == SKIN) & (a[..., 0] < 0xc8)] = 0
    # Brennan 2026-12-09 21:42 (day-40 box on her back): "Yes fix this color change problem in her hair" - light streaks
    # in her hair have her skin's colours, so they took Skin too. A small skin piece (under 40 pixels) with no dark
    # outline round it and her hair's light browns round most of it is hair (her face and arms have dark outlines)
    from scipy import ndimage
    lab, n = ndimage.label(layer == SKIN)
    for i in range(1, n + 1):
        m = lab == i
        if m.sum() >= 40:
            continue
        ring = ndimage.binary_dilation(m) & ~m & opaque
        nb = a[ring][:, :3].astype(int)
        if not len(nb):
            continue
        dark = int((nb.max(1) < 70).sum())
        hair = int(((nb[:, 0] >= 0xa8) & (nb[:, 0] <= 0xc4) & (nb[:, 1] >= 0x70) & (nb[:, 1] <= 0x90)).sum())
        if dark <= 1 and hair * 2 >= len(nb):
            layer[m] = 0


def gloria_hat(a, opaque, layer):
    """Gloria: paradigmi's hat and the shirt's sleeves share their pinks. The hat (the topmost pink piece of each frame)
    takes the first colour like the game's Gloria's hat; the sleeves keep theirs (her cardigan is on no layer)"""
    from scipy import ndimage
    pink = np.zeros(layer.shape, bool)
    for h in ('e586b9', 'fd97d5', 'fd9ad6', 'f0b9d6'):
        pink |= opaque & np.all(a[..., :3] == np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8), -1)
    layer[pink] = 0
    fw = 80
    for x0 in range(0, layer.shape[1], fw):
        lab, n = ndimage.label(pink[:, x0:x0 + fw], structure=np.ones((3, 3)))
        objs = [(sl[0].start, i + 1) for i, sl in enumerate(ndimage.find_objects(lab)) if (lab[sl] == i + 1).sum() > 50]
        if objs:
            hat = min(objs)[1]
            layer[:, x0:x0 + fw][lab == hat] = PRIMARY


RULES = {'serena': serena_hair, 'gloria': gloria_hat}
# test colours for the check sheet (src/wj_outfit.c sColours / sSkinTones): Lime, Purple, Tone 5
TEST = {SKIN: (17, 11, 7), PRIMARY: (18, 31, 6), SECONDARY: (18, 8, 28)}


def outfits():
    s = open(os.path.join(REPO, 'src/data/wj_outfits.h')).read()
    out = {}
    for name, body in re.findall(r'\[WJ_OUTFIT_(\w+)\] = \{(.*?)\n    \},', s, re.S):
        kind = 'back' if 'hasBack = TRUE' in body else 'front'
        pal = [int(x, 16) for x in re.search(r'\.%sPal = \{([^}]*)\}' % kind, body).group(1).replace('0x', '').split(',')]
        lay = [int(x) for x in re.search(r'\.%sLayers = \{([^}]*)\}' % kind, body).group(1).split(',')]
        out[name] = (kind, pal, lay)
    return out


def rgb555(c):
    return ((c & 31) * 255 // 31, ((c >> 5) & 31) * 255 // 31, ((c >> 10) & 31) * 255 // 31)


def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def grey(rgb):
    rgb = np.asarray(rgb, int)
    return (rgb[..., 0] * 77 + rgb[..., 1] * 151 + rgb[..., 2] * 28) >> 8


def recolour(rgb, layer, colours):
    """wj_outfit.c ApplyLayers on pixels: shade relative to the brightest of its layer, times the colour"""
    out = rgb.astype(float).copy()
    g = grey(rgb)
    for L, c in colours.items():
        m = layer == L
        if not m.any():
            continue
        w = max(int(g[m].max()), 1)
        c8 = np.array([v * 255 / 31 for v in c])
        out[m] = np.minimum(255, c8[None, :] * g[m][:, None] / w)
    return out.astype(np.uint8)


def game_picture(name, kind, pal, lay):
    im = Image.open(os.path.join(REPO, 'graphics/trainers/wj_outfits/%s_%s.png' % (name.lower(), kind)))
    idx = np.array(im)[:64, :64]
    rgb = np.array([rgb555(c) for c in pal], np.uint8)[idx]
    return idx, rgb, np.array(lay)[idx]


def main():
    info = outfits()
    tiles = []
    for stem, name in sorted(NAMES.items()):
        path = os.path.join(BACKS, 'p~%s.png' % stem)
        if not os.path.exists(path):
            continue
        kind, pal, lay = info[name]
        a = np.array(Image.open(path).convert('RGBA'))
        opaque = a[..., 3] >= 128
        cols = np.unique(a[opaque][:, :3], axis=0)
        slots = [i for i in range(1, 16) if pal[i] != pal[0]]
        plab = lab(np.array([rgb555(pal[i]) for i in slots], float))
        clab = lab(cols.astype(float))
        near = np.argmin(((clab[:, None, :] - plab[None, :, :]) ** 2).sum(-1), axis=1)
        table = {tuple(c): lay[slots[n]] for c, n in zip(cols, near)}
        for hexc, L in OVERRIDES.get(stem, []):
            table[tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4))] = L
        layer = np.zeros(a.shape[:2], np.uint8)
        for c, L in table.items():
            layer[opaque & np.all(a[..., :3] == np.array(c, np.uint8), -1)] = L
        if stem in RULES:
            RULES[stem](a, opaque, layer)
        out_mask = os.path.join(BACKS, 'p~%s-l.png' % stem)
        if stem in RECOLOUR:
            Image.fromarray(layer * 80).save(out_mask)
        elif os.path.exists(out_mask):
            os.remove(out_mask)
        print('p~%s-l' % stem, {k: int((layer[opaque] == k).sum()) for k in range(4)})
        if SHEET:
            idx, grgb, glay = game_picture(name, kind, pal, lay)
            gnew = recolour(grgb, glay, TEST)
            bnew = recolour(a[..., :3], layer, TEST)
            bg = np.array([120, 200, 160], np.uint8)
            g0 = np.where((idx == 0)[..., None], bg, grgb)
            g1 = np.where((idx == 0)[..., None], bg, gnew)
            b0 = np.where(opaque[..., None], a[..., :3], bg)
            b1 = np.where(opaque[..., None], bnew, bg)
            w = min(a.shape[1], 470)
            h = max(64, a.shape[0])
            t = Image.new('RGB', (64 * 2 + w * 2 + 30, h + 14), (255, 255, 255))
            t.paste(Image.fromarray(g0), (0, 14))
            t.paste(Image.fromarray(g1), (66, 14))
            t.paste(Image.fromarray(b0[:, :w]), (140, 14))
            t.paste(Image.fromarray(b1[:, :w]), (150 + w, 14))
            ImageDraw.Draw(t).text((2, 1), '%s - the game\'s own %s (as drawn, recoloured), new back (as drawn, recoloured)'
                                   % (stem, kind), fill=(0, 0, 0))
            tiles.append(t.resize((t.width * 2, t.height * 2), Image.NEAREST))
    if SHEET and tiles:
        W = max(t.width for t in tiles)
        c = Image.new('RGB', (W, sum(t.height for t in tiles)), (255, 255, 255))
        y = 0
        for t in tiles:
            c.paste(t, (0, y))
            y += t.height
        c.save(SHEET)


main()
