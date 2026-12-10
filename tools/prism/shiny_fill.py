#!/usr/bin/env python3
# Project Prism (Brennan 2026-12-10, day-46 review question 2 "A"): the few Black-White shiny pictures that Pokemon
# Showdown has the same as the normal one get their shiny colours. usage: shiny_fill.py GEN5_DIR OUT_DIR
#  * from a sibling pair that does differ (same Pokemon, front <-> back): each colour of the normal picture -> the colour
#    at the same pixel of the shiny one; a colour of the target that is not in that list takes the nearest one's change
#  * Castform's weather forms (Showdown's shiny ones are the same or nearly): front and back from the game's own palettes
#    of that form (normal.pal -> shiny.pal), each colour moved by the change of its nearest palette colour
# Minior's meteor form and Ogerpon are left alone (the games have no different shiny for them).
import sys, os
from collections import Counter, defaultdict
from PIL import Image

G, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

def rgba(p): return Image.open(os.path.join(G, p + '.png')).convert('RGBA')

def pair_map(norm, shiny):
    a, b = rgba(norm), rgba(shiny)
    votes = defaultdict(Counter)
    for pa, pb in zip(a.getdata(), b.getdata()):
        if pa[3] and pb[3]:
            votes[pa[:3]][pb[:3]] += 1
    return {c: v.most_common(1)[0][0] for c, v in votes.items()}

def pal(path):
    L = open(path).read().split('\n')[3:19]
    return [tuple(int(x) for x in l.split()) for l in L if l.strip()]

def apply(target, cmap, out):
    im = rgba(target)
    keys = list(cmap)
    cache = {}
    def conv(c):
        if c in cmap:
            return cmap[c]
        if c not in cache:
            k = min(keys, key=lambda q: sum((x - y) ** 2 for x, y in zip(q, c)))
            d = [s - n for s, n in zip(cmap[k], k)]
            cache[c] = tuple(max(0, min(255, x + dd)) for x, dd in zip(c, d))
        return cache[c]
    im.putdata([(conv(p[:3]) + (p[3],)) if p[3] else p for p in im.getdata()])
    im.save(os.path.join(OUT, out + '.png'))
    print(out)

# target (the shiny file to make) <- its normal picture, recoloured by the change between this normal/shiny pair
PAIRS = [
    ('sbutterfree-b-g-s', 'sbutterfree-b-g', 'sbutterfree-g', 'sbutterfree-g-s'),
    ('simpidimp-b-s', 'simpidimp-b', 'simpidimp', 'simpidimp-s'),
    ('sx~clefable_mega-b-s', 'sx~clefable_mega-b', 'sx~clefable_mega', 'sx~clefable_mega-s'),
]
for out, src, n, s in PAIRS:
    apply(src, pair_map(n, s), out)
R = os.path.dirname(os.path.abspath(__file__)) + '/../../graphics/pokemon/castform/'
for form in ('rainy', 'snowy', 'sunny'):
    cm = {a: b for a, b in zip(pal(R + form + '/normal.pal')[1:], pal(R + form + '/shiny.pal')[1:])}
    keys = list(cm)
    for side in ('', '-b'):
        src = 'scastform-o%s%s' % (form, side)
        out = src + '-s'
        im = rgba(src)
        cache = {}
        def conv(c):
            if c not in cache:
                k = min(keys, key=lambda q: sum((x - y) ** 2 for x, y in zip(q, c)))
                cache[c] = tuple(max(0, min(255, x + s - n)) for x, s, n in zip(c, cm[k], k))
            return cache[c]
        im.putdata([(conv(p[:3]) + (p[3],)) if p[3] else p for p in im.getdata()])
        im.save(os.path.join(OUT, out + '.png'))
        print(out)
