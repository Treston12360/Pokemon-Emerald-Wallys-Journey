"""Player outfits today (GBA-size) vs the DS-style sheets Brennan downloaded (2026-11-29 18:00), plus what actions
each sheet set has.

    python3 -I mockup_outfit_sources.py REPO PACKS_DIR OUT.png

PACKS_DIR holds the unpacked zips: Gen_4_OWs_v1.5_-_Vanilla_Sunshine/, Lucas_and_Dawn_Sprites/, OW_PACK_v2/.
The pack sheets are RPG Maker XP 4x4 sheets drawn at 2x (rows down, left, right, up); they are halved here
(the half-pixel offset is picked per file), then everything is shown at 4x.
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO, PK, OUT = sys.argv[1:4]
OUTF = os.path.join(REPO, 'graphics/object_events/pics/people/wj_outfits')
VS = os.path.join(PK, 'Gen_4_OWs_v1.5_-_Vanilla_Sunshine')
LD = os.path.join(PK, 'Lucas_and_Dawn_Sprites/ALL Lucas and Dawn Sprites/Overworlds')
DW = os.path.join(PK, 'OW_PACK_v2/OW PACK')

ROWS = [  # (label, outfit folder, pack walk sheet, source, actions found, missing)
    ('Lucas (Diamond/Pearl look)', 'lucas', os.path.join(LD, 'NPC_198_Lucas.png'), 'PurpleZaffre (Zygoat pack)',
     'walk, run, bike, bike hop, bike stop, fishing, surf, field move (HM), watering, heal, save, Poketch',
     'acro bike (bike hop is close), decorating'),
    ('Lucas (Platinum look)', 'lucas', os.path.join(LD, 'NPC_199_Lucas.png'), 'PurpleZaffre (Zygoat pack)',
     'same as above + VS Seeker', 'acro bike, decorating'),
    ('Dawn (Diamond/Pearl look)', 'dawn', os.path.join(LD, 'NPC_201_Dawn.png'), 'PurpleZaffre (Zygoat pack)',
     'walk, run, bike, bike hop, bike stop, fishing, surf, field move (HM), watering, heal, save, Poketch',
     'acro bike (bike hop is close), decorating'),
    ('Dawn (Platinum look)', 'dawn', os.path.join(LD, 'NPC_202_Dawn.png'), 'PurpleZaffre (Zygoat pack)',
     'same as above + VS Seeker', 'acro bike, decorating'),
    ('Ethan', 'ethan', os.path.join(VS, 'trchar000.png'), 'HGSS (Neo-Spriteman / Vanilla Sunshine pack)',
     'walk, run, bike, surf, fishing', 'field move, watering, acro bike, decorating'),
    ('Lyra', 'lyra', os.path.join(VS, 'trchar001.png'), 'HGSS (Neo-Spriteman / Vanilla Sunshine pack)',
     'walk, run, bike, surf, fishing', 'field move, watering, acro bike, decorating'),
    ('Hilbert', 'hilbert', os.path.join(DW, 'BW Protagonists/trProtag_BoyWalk.png'), 'DiegoWT (Gen 4 style)',
     'walk, run, bike, bike stop, fishing, surf, field move (HM), heal, save, wobble',
     'watering, acro bike, decorating'),
    ('Hilda', 'hilda', os.path.join(DW, 'BW Protagonists/trProtag_GirlWalk.png'), 'DiegoWT (Gen 4 style)',
     'walk, run, bike, bike stop, fishing, surf, field move (HM), heal, save, wobble',
     'watering, acro bike, decorating'),
    ('Nate (surf from DiegoWT)', 'nate', os.path.join(DW, 'B2W2 Protagonists/trProtag_BoySurf.png'), 'DiegoWT (Gen 4 style)',
     'his B2W2 set adds surf + field move (HM); your B2W2 sheet has walk, run, bike, throw, fishing, wobble',
     'watering, acro bike, decorating'),
    ('Rosa (surf from DiegoWT)', 'rosa', os.path.join(DW, 'B2W2 Protagonists/trProtag_GirlSurf.png'), 'DiegoWT (Gen 4 style)',
     'his B2W2 set adds surf + field move (HM); your B2W2 sheet has walk, run, bike, throw, fishing, wobble',
     'watering, acro bike, decorating'),
]

def halve(im):
    a = np.array(im.convert('RGBA'))
    best = None
    for o in (0, 1):
        b = a[o:o + (a.shape[0] - o) // 2 * 2, o:o + (a.shape[1] - o) // 2 * 2]
        h, w = b.shape[0] // 2, b.shape[1] // 2
        blk = b.reshape(h, 2, w, 2, 4)
        u = (blk == blk[:, 0:1, :, 0:1, :]).all(axis=(1, 3, 4)).mean()
        if best is None or u > best[0]:
            best = (u, Image.fromarray(np.ascontiguousarray(blk[:, 0, :, 0, :])))
    return best[1]

def pack_frames(p):
    im = halve(Image.open(p))
    cw, ch = im.width // 4, im.height // 4
    return [im.crop((0, r * ch, cw, (r + 1) * ch)) for r in (0, 1, 3)]   # down, left, up

def today_frames(folder):
    im = Image.open(os.path.join(OUTF, folder, 'normal.png')).convert('RGBA')
    a = np.array(im); bg = a[0, 0, :3].copy()                    # the sheet's background colour is see-through in game
    a[(a[..., :3] == bg).all(-1)] = 0; im = Image.fromarray(a)
    return [im.crop((i * 16, 0, i * 16 + 16, 32)) for i in (0, 2, 1)]    # down, left, up

def trim(f):
    b = f.getbbox()
    return f.crop(b) if b else f

try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
except OSError:
    F = f = ImageFont.load_default()

K, RH, W = 4, 200, 1800
img = Image.new('RGB', (W, 70 + RH * len(ROWS)), (238, 240, 234))
d = ImageDraw.Draw(img)
d.text((12, 10), 'Player outfits: today (left)  vs  the DS-style sheets you downloaded (right), facing down / left / up, both 4x', font=F, fill=(20, 20, 20))
d.text((12, 38), 'Green = actions the downloaded set has.  Red = actions it does not have.', font=f, fill=(120, 30, 30))
for i, (lab, folder, p, src, has, miss) in enumerate(ROWS):
    y = 70 + i * RH
    d.rectangle((0, y, W, y + RH - 6), fill=(250, 250, 246))
    d.text((12, y + 6), lab, font=F, fill=(20, 20, 20))
    d.text((12, y + 28), 'today', font=f, fill=(120, 30, 30))
    x = 12
    for fr in today_frames(folder):
        g = trim(fr); g = g.resize((g.width * K, g.height * K), Image.NEAREST)
        img.paste(g, (x, y + 50 + (128 - g.height)), g); x += g.width + 16
    d.text((330, y + 28), src, font=f, fill=(120, 30, 30))
    x = 330
    for fr in pack_frames(p):
        g = trim(fr); g = g.resize((g.width * K, g.height * K), Image.NEAREST)
        img.paste(g, (x, y + 50 + (128 - g.height)), g); x += g.width + 16
    d.text((800, y + 60), 'has: ' + has, font=f, fill=(20, 110, 40))
    d.text((800, y + 100), 'missing: ' + miss, font=f, fill=(160, 30, 30))
img.save(OUT)
print(OUT, img.size)
