#!/usr/bin/env python3
"""Project Prism: fan-made DS-style overworld sprites for the game's people with no Black 2/White 2 match (Brennan
2026-11-29 17:0x: "Find fan-made DS sprites"; "Only real matches" from B2W2).

Source: the Facets project (github.com/ElvieBlooms/facets, MIT code), whose assets/npcs/ ship four sets of DS-style
overworld sprites already cut to Gen 3's characters and named after them (32x288: 9 frames of 32x32 in Emerald's
order, frame 0 facing down), each "free to use with credit" (Facets README, Credits):
  DIEGO      DiegoWT's Black/White-style trainers and townsfolk (OW PACK v2)
  COMMUNITY  KyleDove, Jext and Hyo, with some by DiegoWT and Aqua
  TAIGA      Taiga's ORAS-style trainers (Taiga Collection)
  ZAFFRE     PurpleZaffre's named characters (Ultimate Gen 4 Overworlds Pack) - Facets: "Get the full pack from
             PurpleZaffre's own release, not from this repo"
usage: people_fanmade.py REPO FACETS_DIR PEOPLE_JSON MATCHES_PY_DIR OUTDIR
Outputs fanmade_N.png (game | DIEGO | COMMUNITY | TAIGA | ZAFFRE, front frames 4x), fanmade.md (who has what, and who
has nothing).
"""
import sys, os, re, json, importlib.util
from PIL import Image, ImageDraw, ImageFont

REPO, FACETS, PJ, MDIR, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
SETS = ['diego', 'community', 'taiga', 'zaffre']
LABEL = {'diego': 'DIEGO (BW style)', 'community': 'COMMUNITY', 'taiga': 'TAIGA (ORAS style)', 'zaffre': 'ZAFFRE'}
# the B2W2 real matches (people_matches.py: kind "match" / "probably") are not looked up here
src = open(os.path.join(MDIR, 'people_matches.py')).read()
real = set(re.findall(r"'(\w+)': \(\d+, \d+, '(?:match|probably)'", src))
people = json.load(open(PJ))
SPECIAL = {'UnionRoomAttendant': 'UNION_ROOM_NURSE', 'MysteryEventDeliveryman': 'MYSTERY_GIFT_MAN'}
POSE = re.compile(r'(MachBike|AcroBike|Surfing|FieldMove|Underwater|Fishing|Watering|Decorating|VSSeeker|Bike|Surf|Fish)$')

def snake(n):
    s = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', n)
    s = re.sub(r'(?<=[A-Z])(?=[A-Z][a-z])', '_', s)
    s = re.sub(r'(?<=[A-Za-z])(?=[0-9])', '_', s)
    return s.upper()

def candidates(name):
    frlg = name.endswith('Frlg')
    base = SPECIAL.get(name, snake(name[:-4] if frlg else name))
    out = {}
    for st in SETS:
        for game in (['frlg'] if frlg else ['rse', 'frlg']):
            f = os.path.join(FACETS, 'assets/npcs', st, 'gen3', game, base + '.png')
            if os.path.exists(f):
                out[st] = f
                break
    return out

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

todo = [p for p in people if p['name'] not in real and p['name'] != 'Varnell' and not POSE.search(p['name'])
        and not p['name'].startswith(('Link', 'RubySapphireBrendan', 'RubySapphireMay'))]
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
K, CW, RH, PER = 4, 170, 32 * 4 + 30, 24
found, none = [], []
rows = []
for p in todo:
    c = candidates(p['name'])
    (found if c else none).append((p['name'], c))
    rows.append((p, c))
for page in range(0, len(rows), PER):
    chunk = rows[page:page + PER]
    img = Image.new('RGB', (2 * (CW * 5 + 30), ((len(chunk) + 1) // 2) * (RH + 6) + 30), (255, 255, 255))
    d = ImageDraw.Draw(img)
    for i, (p, c) in enumerate(chunk):
        x0, y0 = (i % 2) * (CW * 5 + 30), 30 + (i // 2) * (RH + 6)
        d.rectangle((x0, y0, x0 + CW * 5, y0 + RH), fill=(236, 240, 232))
        d.text((x0 + 4, y0 + 2), p['name'], fill=(20, 20, 20), font=F)
        g = game_front(p); g = g.resize((g.width * K, g.height * K), Image.NEAREST)
        img.paste(g, (x0 + (CW - g.width) // 2, y0 + 24), g)
        for j, st in enumerate(SETS):
            if st in c:
                f = Image.open(c[st]).convert('RGBA').crop((0, 0, 32, 32)).resize((128, 128), Image.NEAREST)
                img.paste(f, (x0 + CW * (j + 1) + (CW - 128) // 2, y0 + 24), f)
    for j, t in enumerate(['game now'] + [LABEL[s] for s in SETS]):
        for half in (0, 1):
            d.text((half * (CW * 5 + 30) + CW * j + 6, 8), t, fill=(120, 30, 30), font=S)
    img.save(os.path.join(OUT, 'fanmade_%d.png' % (page // PER)))
lines = ['# Project Prism - fan-made DS-style overworld people (Facets sets), 2026-11-29', '',
         'For every overworld person without a real Black 2/White 2 match. Sets: ' + ', '.join(LABEL[s] for s in SETS) + '.',
         'Players and rivals: only their standing sprite is listed (their poses are not in these sets).', '',
         '## Has at least one fan-made version (%d)' % len(found)]
lines += ['- %s: %s' % (n, ', '.join(s.upper() for s in SETS if s in c)) for n, c in found]
lines += ['', '## No fan-made version in these sets (%d)' % len(none), ', '.join(n for n, _ in none)]
open(os.path.join(OUT, 'fanmade.md'), 'w').write('\n'.join(lines) + '\n')
print(len(found), 'with a fan-made version;', len(none), 'without:', ', '.join(n for n, _ in none))
