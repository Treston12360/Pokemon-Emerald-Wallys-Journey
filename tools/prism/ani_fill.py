#!/usr/bin/env python3
"""Project Prism (Brennan 2026-12-10, day-51 answer "A": Black-White style animations for every Pokemon): put the
animated pictures of pc_data/prism/ani_map.txt (made by tools/prism/ani_map.py) in place of the still ones.

For each still front stem in the map and its PokeAPI file id, every picture PokeAPI has animated (2 frames or more)
is used: <id>.gif -> stem, back/<id> -> stem-b, shiny/<id> -> stem-s, back/shiny/<id> -> stem-b-s, female/<id> ->
stem-f, back/female/<id> -> stem-b-f, shiny/female/<id> -> stem-f-s, back/shiny/female/<id> -> stem-b-f-s. They are
turned into strips like the rest (tools/prism/bw_pack.py; canvases cut to what any frame uses) and their index lines
take the place of the old ones.
PokeAPI's shiny animation is the same as the normal one for a few (Honedge, Malamar, Pangoro, some backs...): those get
the colour change of the old still normal/shiny pair (or, if that is the same too, of the other side's new pair), like
tools/prism/shiny_fill.py does (Brennan 2026-12-10, day-46 answer 2 "A": every Pokemon has its shiny).

usage: python3 -I tools/prism/ani_fill.py POKEAPI_ANIMATED_DIR MAP GEN5_DIR
"""
import os, sys, shutil, subprocess, tempfile, colorsys
from collections import Counter, defaultdict
from PIL import Image, ImageSequence

A, MAP, OUT = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
VARIANTS = [('', ''), ('back/', '-b'), ('shiny/', '-s'), ('back/shiny/', '-b-s'), ('female/', '-f'),
            ('back/female/', '-b-f'), ('shiny/female/', '-f-s'), ('back/shiny/female/', '-b-f-s')]
raw = tempfile.mkdtemp(prefix='ani_raw_')
packed = tempfile.mkdtemp(prefix='ani_packed_')
n = 0
for l in open(MAP):
    p = l.split()
    if len(p) < 2:
        continue
    stem, fid = p[0], p[1]
    for folder, suffix in VARIANTS:
        f = os.path.join(A, folder, fid + '.gif')
        if not os.path.exists(f):
            continue
        try:  # a file that does not read right (PokeAPI's shiny Palkia Origin claims a giant frame) keeps the still
            im = Image.open(f)
            if im.n_frames < 2 or max(im.size) > 400:
                continue
            for fr in ImageSequence.Iterator(im):
                if max(fr.size) > 400:
                    raise ValueError(f)
                fr.convert('RGBA')
        except Exception:
            print('skipped (does not read):', f)
            continue
        shutil.copy(f, os.path.join(raw, stem + suffix + '.gif'))
        n += 1
subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bw_pack.py'), raw, packed], check=True)
old = tempfile.mkdtemp(prefix='ani_old_')  # the old stills, for the shiny colours
for l in open(os.path.join(packed, 'index.txt')):
    st = l.split()[0] if l.strip() else ''
    if st and os.path.exists(os.path.join(OUT, st + '.png')):
        shutil.copy(os.path.join(OUT, st + '.png'), os.path.join(old, st + '.png'))
lines = {}
for l in open(os.path.join(packed, 'index.txt')):
    q = l.split()
    if len(q) < 4:
        continue
    st, w, h, nf = q[0], int(q[1]), int(q[2]), int(q[3])
    im = Image.open(os.path.join(packed, st + '.png')).convert('RGBA')
    bb = None
    for i in range(nf):
        b = im.crop((i * w, 0, i * w + w, h)).getbbox()
        if b:
            bb = b if bb is None else (min(bb[0], b[0]), min(bb[1], b[1]), max(bb[2], b[2]), max(bb[3], b[3]))
    if bb is None:
        continue
    nw, nh = bb[2] - bb[0], bb[3] - bb[1]
    strip = Image.new('RGBA', (nw * nf, nh))
    for i in range(nf):
        strip.paste(im.crop((i * w + bb[0], bb[1], i * w + bb[2], bb[3])), (i * nw, 0))
    dst = os.path.join(OUT, st + '.png')
    if os.path.lexists(dst):
        os.remove(dst)
    strip.save(dst)
    q[1], q[2] = str(nw), str(nh)
    lines[st] = ' '.join(q)


def rgba(d, st):
    p = os.path.join(d, st + '.png')
    return Image.open(p).convert('RGBA') if os.path.exists(p) else None


def same(a, b):
    return a is not None and b is not None and a.size == b.size and list(a.getdata()) == list(b.getdata())


def pair_map(a, b):  # each colour of normal picture a -> the colour most often at the same pixel of shiny picture b
    votes = defaultdict(Counter)
    for pa, pb in zip(a.getdata(), b.getdata()):
        if pa[3] and pb[3]:
            votes[pa[:3]][pb[:3]] += 1
    return {c: v.most_common(1)[0][0] for c, v in votes.items()}


def recolour(im, cmap):
    keys, cache = list(cmap), {}
    def conv(c):
        if c in cmap:
            return cmap[c]
        if c not in cache:  # a colour not in the list takes the change of the nearest one: its hue turn, and its
            k = min(keys, key=lambda q: sum((x - y) ** 2 for x, y in zip(q, c)))  # saturation and brightness ratios
            hc, sc, vc = colorsys.rgb_to_hsv(*[x / 255 for x in c])
            hk, sk, vk = colorsys.rgb_to_hsv(*[x / 255 for x in k])
            hs, ss, vs = colorsys.rgb_to_hsv(*[x / 255 for x in cmap[k]])
            h = (hc + hs - hk) % 1.0
            sat = ss if sk < 0.08 else min(1.0, sc * ss / sk)
            val = vs if vk < 0.04 else min(1.0, vc * vs / vk)
            cache[c] = tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, sat, val))
        return cache[c]
    im.putdata([(conv(p[:3]) + (p[3],)) if p[3] else p for p in im.getdata()])
    return im


def other_side(n):  # front <-> back name of the same picture (a back has "-b"; a female "-f" goes after it)
    if '-b' in n:
        return n.replace('-b', '', 1)
    return n[:-2] + '-b-f' if n.endswith('-f') else n + '-b'


def old_pic(st):  # a picture as it was before this step
    return rgba(old, st) if os.path.exists(os.path.join(old, st + '.png')) else (None if st in lines else rgba(OUT, st))


def hsv_move(c, k, sk):  # colour c changed the way colour k changed into sk: hue turn, saturation and brightness ratios
    hc, sc, vc = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    hk, s_k, vk = colorsys.rgb_to_hsv(*[x / 255 for x in k])
    hs, ss, vs = colorsys.rgb_to_hsv(*[x / 255 for x in sk])
    sat = ss if s_k < 0.08 else min(1.0, sc * ss / s_k)
    val = vs if vk < 0.04 else min(1.0, vc * vs / vk)
    return tuple(int(round(x * 255)) for x in colorsys.hsv_to_rgb((hc + hs - hk) % 1.0, sat, val))


def aligned_map(frame, a, b):
    """The old still pair (normal a, shiny b) is the same drawing as the animation's first frame, but its colours are not
    always the same ones: lay the still on the frame where their outlines cover each other best, then each colour of
    the frame gets the change of the still's colour under it (most often)."""
    fa = [[frame.getpixel((x, y))[3] > 0 for x in range(frame.width)] for y in range(frame.height)]
    aa = [[a.getpixel((x, y))[3] > 0 for x in range(a.width)] for y in range(a.height)]
    best, bo = -1, (0, 0)
    for dy in range(-(a.height - 1) // 2 - frame.height // 2, frame.height):
        for dx in range(-a.width + 1, frame.width):
            n = 0
            for y in range(max(0, -dy), min(a.height, frame.height - dy)):
                ra, rf = aa[y], fa[y + dy]
                n += sum(1 for x in range(max(0, -dx), min(a.width, frame.width - dx)) if ra[x] and rf[x + dx])
            if n > best:
                best, bo = n, (dx, dy)
    dx, dy = bo
    votes = defaultdict(Counter)
    for y in range(a.height):
        for x in range(a.width):
            if 0 <= x + dx < frame.width and 0 <= y + dy < frame.height:
                pf, pa, pb = frame.getpixel((x + dx, y + dy)), a.getpixel((x, y)), b.getpixel((x, y))
                if pf[3] and pa[3] and pb[3]:
                    votes[pf[:3]][(pa[:3], pb[:3])] += 1
    return {c: hsv_move(c, *v.most_common(1)[0][0]) for c, v in votes.items()}


def best_map(n, target, w):
    """The colour change to use for picture n (strip target, frames w wide), from a normal/shiny pair that really
    differs (5% of the pixels or more): the other side's new pair (the same art, so the same colours), else this
    side's old still pair laid on the first frame."""
    def differs(a, b):
        if a is None or b is None or a.size != b.size:
            return False
        both = [(x, y) for x, y in zip(a.getdata(), b.getdata()) if x[3] and y[3]]
        return bool(both) and sum(x[:3] != y[:3] for x, y in both) >= 0.05 * len(both)
    o = other_side(n)
    a, b = rgba(OUT, o), rgba(OUT, o + '-s')
    if o in lines and differs(a, b):
        return pair_map(a, b)
    a, b = old_pic(n), old_pic(n + '-s')
    if differs(a, b):
        return aligned_map(target.crop((0, 0, w, target.height)), a, b)
    return None


# the colour change came out wrong for these (checked by eye, 2026-12-10: Honedge got a blue blade, Malamar and Kubfu
# the wrong colours), so they keep their old Black-White still shiny picture, which has the right colours
KEEP_STILL_SHINY = {'shonedge-s', 'shonedge-b-s', 'smalamar-s', 'smalamar-b-s', 'skubfu-b-s'}
fixed, kept = [], []
for st in sorted(lines):  # PokeAPI's shiny animation is the same as the normal one
    if not st.endswith('-s') or st[:-2] not in lines:
        continue
    n = st[:-2]
    new_n = rgba(OUT, n)
    if not same(new_n, rgba(OUT, st)):
        continue
    cmap = best_map(n, new_n, int(lines[n].split()[1]))
    if cmap and st not in KEEP_STILL_SHINY:
        recolour(new_n.copy(), cmap).save(os.path.join(OUT, st + '.png'))
        fixed.append(st)
for n in sorted(lines):  # an animated picture whose shiny PokeAPI has no animation for (or one that does not read)
    if n.endswith('-s') or n + '-s' in lines or old_pic(n + '-s') is None:
        continue
    new_n = rgba(OUT, n)
    cmap = best_map(n, new_n, int(lines[n].split()[1]))
    if not cmap:
        continue
    recolour(new_n.copy(), cmap).save(os.path.join(OUT, n + '-s.png'))
    q = lines[n].split()
    lines[n + '-s'] = ' '.join([n + '-s'] + q[1:])
    fixed.append(n + '-s')
for st in sorted(KEEP_STILL_SHINY):
    if st in lines and os.path.exists(os.path.join(old, st + '.png')):
        im = Image.open(os.path.join(old, st + '.png')).convert('RGBA')
        im.save(os.path.join(OUT, st + '.png'))
        lines[st] = '%s %d %d 1 0' % (st, im.width, im.height)
        kept.append(st)
print('old still shiny kept:', ' '.join(kept) or '-')
print('shiny made from the colour change (PokeAPI shiny is the same as normal, or missing):', ' '.join(fixed) or '-')
idx = [l.rstrip('\n') for l in open(os.path.join(OUT, 'index.txt')) if l.strip() and l.split()[0] not in lines]
tmp = os.path.join(OUT, 'index.txt.new')
open(tmp, 'w').write('\n'.join(sorted(idx + list(lines.values()))) + '\n')
os.replace(tmp, os.path.join(OUT, 'index.txt'))
shutil.rmtree(raw); shutil.rmtree(packed); shutil.rmtree(old)
print(len(lines), 'animated pictures put in')
