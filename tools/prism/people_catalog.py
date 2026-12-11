#!/usr/bin/env python3
"""Project Prism: every overworld person the game has, one front frame each, with the palette the game really uses.

usage: people_catalog.py REPO OUTDIR
Reads src/data/object_events/object_event_graphics_info.h (each gObjectEventGraphicsInfo_*: paletteTag, width,
height, images), object_event_pic_tables.h (sPicTable_* -> first gObjectEventPic_*), object_event_graphics.h (pics and
palettes -> files) and src/event_object_movement.c (palette tag -> gObjectEventPal_*). Keeps the entries whose
picture is under graphics/object_events/pics/people/.
Writes OUTDIR/people.json ([{name, pic, pal, w, h}]) and OUTDIR/people_contact_N.png (frame 0 = facing down, 4x,
labelled, 60 a sheet).
"""
import sys, os, re, json
from PIL import Image, ImageDraw, ImageFont

REPO, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
D = os.path.join(REPO, 'src/data/object_events/')
gfx = open(D + 'object_event_graphics.h').read()
pic_file = {m.group(1): m.group(2) for m in re.finditer(r'const u(?:32|16|8) (gObjectEventPic_\w+)\[\] = INC\w+\("([^"]+)"', gfx)}
pal_file = {m.group(1): m.group(2) for m in re.finditer(r'const u16 (gObjectEventPal_\w+)\[\] = INC\w+\("([^"]+)"', gfx)}
tables = open(D + 'object_event_pic_tables.h').read()
table_pic = {}
for m in re.finditer(r'sPicTable_(\w+)\[\] = \{(.*?)\};', tables, re.S):
    p = re.search(r'(gObjectEventPic_\w+)', m.group(2))
    if p:
        table_pic['sPicTable_' + m.group(1)] = p.group(1)
mov = open(os.path.join(REPO, 'src/event_object_movement.c')).read()
tag_pal = {m.group(2): m.group(1) for m in re.finditer(r'\{(gObjectEventPal_\w+),\s*(OBJ_EVENT_PAL_TAG_\w+)\}', mov)}
info = open(D + 'object_event_graphics_info.h').read()
people = []
for m in re.finditer(r'gObjectEventGraphicsInfo_(\w+) = \{(.*?)\n\};', info, re.S):
    name, body = m.group(1), m.group(2)
    g = lambda k: (re.search(r'\.' + k + r' = ([^,]+),', body) or [None, None])[1]
    images = g('images'); tag = g('paletteTag')
    pic = pic_file.get(table_pic.get(images or '', ''), '')
    if '/pics/people/' not in pic:
        continue
    pal = pal_file.get(tag_pal.get(tag or '', ''), '')
    people.append({'name': name, 'pic': pic.replace('.4bpp', '.png'), 'pal': pal, 'tag': tag,
                   'w': int(g('width') or 16), 'h': int(g('height') or 32)})
json.dump(people, open(os.path.join(OUT, 'people.json'), 'w'), indent=1)

def load(p):
    im = Image.open(os.path.join(REPO, p['pic']))
    if im.mode == 'P' and p['pal']:
        f = os.path.join(REPO, p['pal'])
        if f.endswith('.pal') and os.path.exists(f):
            v = open(f).read().split()
            im.putpalette([int(t) for t in v[3:3 + 3 * int(v[2])]])
        elif f.endswith('.png') and os.path.exists(f):
            im.putpalette(Image.open(f).getpalette())
    if im.mode == 'P':
        im.info['transparency'] = 0
    im = im.convert('RGBA')
    return im.crop((0, 0, p['w'], p['h']))

try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
except Exception:
    F = ImageFont.load_default()
K, PER, COLS = 3, 60, 10
TW, TH = 64 * K // 2 + 40, 32 * K + 22
for s in range(0, len(people), PER):
    chunk = people[s:s + PER]
    sheet = Image.new('RGB', (COLS * TW, ((len(chunk) + COLS - 1) // COLS) * TH), (236, 240, 232))
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(chunk):
        x, y = (i % COLS) * TW, (i // COLS) * TH
        try:
            f = load(p)
        except Exception as e:
            d.text((x + 4, y + 30), 'error', fill=(200, 0, 0), font=F); continue
        f = f.resize((f.width * K, f.height * K), Image.NEAREST)
        sheet.paste(f, (x + (TW - f.width) // 2, y + 20), f)
        d.text((x + 2, y + 2), '%d %s' % (s + i, p['name'][:16]), fill=(20, 20, 20), font=F)
    sheet.save(os.path.join(OUT, 'people_contact_%d.png' % (s // PER)))
print(len(people), 'people')
