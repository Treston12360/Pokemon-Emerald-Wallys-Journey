#!/usr/bin/env python3
"""Project Prism P3: contact sheet to check species -> Black/White picture matches by eye.

Usage: bw_check_sheet.py REPO GEN5_DIR OUT.png SPECIES_CONSTANT[=stem]... (or @file with one per line)
(=stem: show that Black/White file instead of the game's current match - to check a proposed match)

Each cell: the game's own front picture (first 64x64 frame, its normal palette) and the Black/White picture the game
would draw for it (src/platform/prism_bw_names.h; first frame), both at 2x, with the constant and the file stem.
The game's picture is found through the species' .frontPic / .palette in src/data/pokemon/species_info/*.h and the
file names in src/data/graphics/pokemon.h; a species whose picture comes from a macro with a parameter shows "?".
"""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont

repo, gen5, out = sys.argv[1], sys.argv[2], sys.argv[3]
want = []
for a in sys.argv[4:]:
    if a.startswith('@'):
        want += [l.strip() for l in open(a[1:]) if l.strip()]
    else:
        want.append(a)

info = ''
for fn in sorted(os.listdir(os.path.join(repo, 'src/data/pokemon/species_info'))):
    info += open(os.path.join(repo, 'src/data/pokemon/species_info', fn), encoding='utf-8').read()
gfx = open(os.path.join(repo, 'src/data/graphics/pokemon.h'), encoding='utf-8').read()
names = {}
for m in re.finditer(r'\{(SPECIES_[A-Z0-9_]+), (\d+), "([^"]+)"\}', open(os.path.join(repo, 'src/platform/prism_bw_names.h')).read()):
    names[m.group(1)] = m.group(3)
forced = {}
for i, a in enumerate(want):
    if '=' in a:
        sp, st = a.split('=', 1)
        forced[sp] = st
        want[i] = sp
index = {}
for line in open(os.path.join(gen5, 'index.txt')):
    p = line.split()
    if len(p) >= 4:
        index[p[0]] = (int(p[1]), int(p[2]))


def block(sp):
    m = re.search(r'\[%s\]\s*=' % sp, info)
    if not m:
        return ''
    nxt = re.search(r'\[SPECIES_[A-Z0-9_]+\]\s*=', info[m.end():])
    b = info[m.end(): m.end() + (nxt.start() if nxt else 6000)]
    mac = re.match(r'\s*\{?\s*([A-Z0-9_]+)(\([^)]*\))?\s*,', b)
    if '.frontPic' not in b and mac:
        d = re.search(r'#define %s\b(.*?)(?:\n(?!.*\\\s*$)|\Z)' % mac.group(1), info, re.S)
        if d:
            b += d.group(0)
    return b


def path_of(sym):
    m = re.search(r'\b%s\[\]\s*=\s*INC\w+\("([^"]+)"' % re.escape(sym), gfx)
    return os.path.join(repo, m.group(1)) if m else None


def game_pic(sp):
    b = block(sp)
    fp = re.search(r'\.frontPic\s*=\s*(gMonFrontPic_\w+)\s*,', b)
    pal = re.search(r'\.palette\s*=\s*(gMonPalette_\w+)\s*,', b)
    if not fp or not pal:
        return None
    pp, pl = path_of(fp.group(1)), path_of(pal.group(1))
    if not pp or not pl or not os.path.exists(pp):
        return None
    im = Image.open(pp)
    if pl.endswith('.pal') and os.path.exists(pl):
        cols = [tuple(int(x) for x in l.split()) for l in open(pl).read().splitlines()[3:19] if len(l.split()) == 3]
        if im.mode == 'P' and len(cols) == 16:
            flat = []
            for c in cols:
                flat += list(c)
            im.putpalette(flat + [0] * (768 - len(flat)))
    im.info['transparency'] = 0
    im = im.convert('RGBA').crop((0, 0, 64, 64))
    return im


def bw_pic(sp):
    st = forced.get(sp, names.get(sp))
    if st is None:
        return None, '(none)'
    stem = 's' + st
    if stem not in index:
        return None, st
    w, h = index[stem]
    im = Image.open(os.path.join(gen5, stem + '.png')).convert('RGBA').crop((0, 0, w, h))
    return im, st


F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
CW, CH, COLS = 420, 250, 4
rows = (len(want) + COLS - 1) // COLS
sheet = Image.new('RGB', (CW * COLS, CH * rows), (250, 250, 246))
d = ImageDraw.Draw(sheet)
for k, sp in enumerate(want):
    x0, y0 = (k % COLS) * CW, (k // COLS) * CH
    g = game_pic(sp)
    b, st = bw_pic(sp)
    if g is not None:
        g2 = g.resize((128, 128), Image.NEAREST)
        sheet.paste(g2, (x0 + 10, y0 + 200 - 128), g2)
    else:
        d.text((x0 + 60, y0 + 120), '?', font=F, fill=(200, 0, 0))
    if b is not None:
        b2 = b.resize((b.width * 2, b.height * 2), Image.NEAREST)
        sheet.paste(b2, (x0 + 150 + max(0, (260 - b2.width) // 2), y0 + 200 - b2.height), b2)
    d.text((x0 + 6, y0 + 206), sp.replace('SPECIES_', ''), font=F, fill=(0, 0, 0))
    d.text((x0 + 6, y0 + 224), 'game | ' + st, font=F, fill=(90, 90, 90))
    d.rectangle((x0, y0, x0 + CW - 1, y0 + CH - 1), outline=(210, 210, 200))
sheet.save(out)
print(out, sheet.size)
