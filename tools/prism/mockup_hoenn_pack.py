#!/usr/bin/env python3
"""Project Prism: Brennan's attached DS-style Hoenn character sheets (2026-11-29 17:06, 19 sheets) beside what the game
has now, the Black 2/White 2 real match (if any) and the Facets fan-made pick (DIEGO > COMMUNITY > TAIGA > ZAFFRE).

usage: mockup_hoenn_pack.py REPO PACK_DIR ENTITIES.png FACETS_DIR PEOPLE_JSON OUTDIR
PACK_DIR holds NN_<name>.png sheets: 4x4 frames (rows: down, left, right, up; columns: stand, step, stand, step),
most drawn at 2x (64x64 frames of a 32x32 sprite) - halved back to 32x32 here (every other pixel). Semi-see-through
pixels (baked-in drop shadows) are dropped: the game draws its own shadows. Sheets that are not a clean 2x (resized
copies) are flagged.
Writes pack_compare.png and pack_walk/ (frames of every sheet walking down, for a video).
"""
import sys, os, re, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO, PACK, ENT, FACETS, PJ, OUT = sys.argv[1:7]
os.makedirs(OUT, exist_ok=True)
GAME = {'roxanne': 'Roxanne', 'brawly': 'Brawly', 'wattson': 'Wattson', 'flannery': 'Flannery', 'norman': 'Norman',
        'winona': 'Winona', 'liza': 'Liza', 'tate': 'Tate', 'juan': 'Juan', 'wallace': 'Wallace', 'sidney': 'Sidney',
        'may': 'MayNormal', 'brendan': 'BrendanNormal', 'wally': 'Wally', 'birch': 'ProfBirch', 'steven': 'Steven',
        'archie': 'Archie', 'maxie': 'Maxie', 'magma_grunt': 'MagmaMemberM'}
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'people_matches.py')).read()
B2W2 = {m.group(1): (int(m.group(2)), int(m.group(3))) for m in
        re.finditer(r"'(\w+)': \((\d+), (\d+), '(?:match|probably)'", src)}
people = {p['name']: p for p in json.load(open(PJ))}
ent = Image.open(ENT).convert('RGBA')

def snake(n):
    s = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', n); s = re.sub(r'(?<=[A-Z])(?=[A-Z][a-z])', '_', s)
    return re.sub(r'(?<=[A-Za-z])(?=[0-9])', '_', s).upper()

def facets(name):
    for st in ('diego', 'community', 'taiga', 'zaffre'):
        for g in ('rse', 'frlg'):
            f = os.path.join(FACETS, 'assets/npcs', st, 'gen3', g, snake(name) + '.png')
            if os.path.exists(f):
                return st.upper(), Image.open(f).convert('RGBA').crop((0, 0, 32, 32))
    return None, None

def game_front(p):
    im = Image.open(os.path.join(REPO, p['pic']))
    if im.mode == 'P':
        f = os.path.join(REPO, p['pal'])
        if f.endswith('.pal') and os.path.exists(f):
            v = open(f).read().split(); im.putpalette([int(t) for t in v[3:3 + 3 * int(v[2])]])
        elif f.endswith('.png') and os.path.exists(f):
            im.putpalette(Image.open(f).getpalette())
        im.info['transparency'] = 0
    return im.convert('RGBA').crop((0, 0, p['w'], p['h']))

def b2w2(x, y):
    c = ent.crop((x, y, x + 32, y + 32)); key = ent.getpixel((x, y))[:3]
    a = np.asarray(c).copy(); a[(a[..., :3] == key).all(axis=2)] = 0
    return Image.fromarray(a, 'RGBA')

def load_pack(path):
    """-> 4x4 list of 32x32 RGBA frames, and whether the sheet was a clean 2x"""
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im)
    b = a.astype(int)
    clean = im.size == (256, 256) and \
        (np.abs(b[:, 0::2] - b[:, 1::2]).sum(axis=2) < 8).mean() > 0.98 and \
        (np.abs(b[0::2] - b[1::2]).sum(axis=2) < 8).mean() > 0.98   # a 2x drawing (shadow edges may differ a little)
    small = Image.fromarray(a[0::2, 0::2].copy(), 'RGBA') if clean else im.resize((128, 128), Image.NEAREST)
    s = np.asarray(small).copy()
    s[s[..., 3] < 200] = 0          # baked-in shadows and soft edges out
    if s[..., 3].min() == 255:        # no see-through at all (a flattened copy): the corner colour is the background
        key = s[0, 0, :3].copy(); s[(np.abs(s[..., :3].astype(int) - key).sum(axis=2) < 24)] = 0
    small = Image.fromarray(s, 'RGBA')
    return [[small.crop((c * 32, r * 32, c * 32 + 32, r * 32 + 32)) for c in range(4)] for r in range(4)], clean

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
files = sorted(f for f in os.listdir(PACK) if f.endswith('.png'))
K, CW, RH = 4, 160, 32 * 4 + 34
img = Image.new('RGB', (2 * (CW * 4 + 30), ((len(files) + 1) // 2) * (RH + 6) + 30), (255, 255, 255))
d = ImageDraw.Draw(img)
for half in (0, 1):
    for j, t in enumerate(['game now', 'B2W2 (real match)', 'Facets pick', 'your new pack']):
        d.text((half * (CW * 4 + 30) + CW * j + 6, 8), t, fill=(120, 30, 30), font=S)
walk = {}
for i, f in enumerate(files):
    key = re.sub(r'^\d+_', '', f[:-4]); name = GAME.get(key, key)
    frames, clean = load_pack(os.path.join(PACK, f)); walk[name] = frames
    x0, y0 = (i % 2) * (CW * 4 + 30), 30 + (i // 2) * (RH + 6)
    d.rectangle((x0, y0, x0 + CW * 4, y0 + RH), fill=(236, 240, 232))
    d.text((x0 + 4, y0 + 2), name + ('' if clean else '  (resized copy - lower quality)'), fill=(20, 20, 20), font=F)
    cols = [game_front(people[name]) if name in people else None,
            b2w2(*B2W2[name]) if name in B2W2 else None, facets(name)[1], frames[0][0]]
    for j, c in enumerate(cols):
        if c is None:
            continue
        c = c.resize((c.width * K, c.height * K), Image.NEAREST)
        img.paste(c, (x0 + CW * j + (CW - c.width) // 2, y0 + 26), c)
img.save(os.path.join(OUT, 'pack_compare.png'))
# walking down (stand, step, stand, step at 8 frames each) for every sheet, 4x, 4 seconds
os.makedirs(os.path.join(OUT, 'pack_walk'), exist_ok=True)
names = list(walk)
for t in range(120):
    fr = Image.new('RGB', (len(names) // 2 * 150 + 150, 2 * 170), (236, 240, 232)); dd = ImageDraw.Draw(fr)
    for i, n in enumerate(names):
        x, y = (i % ((len(names) + 1) // 2)) * 150, (i // ((len(names) + 1) // 2)) * 170
        c = walk[n][0][(t // 8) % 4].resize((128, 128), Image.NEAREST)
        fr.paste(c, (x + 11, y + 26), c); dd.text((x + 4, y + 4), n, fill=(20, 20, 20), font=S)
    fr.save(os.path.join(OUT, 'pack_walk', '%04d.png' % t))
print('ok', len(files))
