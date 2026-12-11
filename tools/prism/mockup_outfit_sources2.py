"""Second batch of player outfits: today vs the sheets Brennan downloaded at 18:22 (DiegoWT's Elio, Selene, ORAS
Brendan, ORAS May, Victor, Gloria packs, and tebited15's Black/White-style Calem), with the actions each set has.

    python3 -I mockup_outfit_sources2.py REPO DIEGO_DIR CALEM_PNG SERENA_PNG OUT.png

DIEGO_DIR (work machine: /home/claude/prism_src/packs/diegowt/) holds the unzipped packs. Their sheets are RPG Maker XP
4x4 sheets drawn at 2x (rows down, left, right, up), halved here. Calem's and Serena's sheets (tebited15) are 1x; the
boxes below were found from the sprite outlines (walk block, column 0: down, left, up).
"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO, DG, CALEM, SERENA, OUT = sys.argv[1:6]
OUTF = os.path.join(REPO, 'graphics/object_events/pics/people/wj_outfits')
FULL = 'walk, run, bike, bike stopped, fishing, surf, field move (HM)'
FULL_MISS = 'watering, acro bike, decorating'
ROWS = [
    ('Elio', 'elio', ('rmxp', 'sprite_pack_elio_by_diegowt_dmkfhah/trProtag_BoyWalk.png'), 'DiegoWT (credit roguewind22, commissioned)', FULL, FULL_MISS),
    ('Selene', 'selene', ('rmxp', 'sprite_pack_selene_by_diegowt_dmkfig1/trProtag_GirlWalk.png'), 'DiegoWT (credit roguewind22, commissioned)', FULL, FULL_MISS),
    ('Brendan (ORAS look)', 'brendan', ('rmxp', 'sprite_pack_oras_brendan_by_diegowt_dg5bwv4/trProtag_BoyWalk.png'), 'DiegoWT (credit Zailens, commissioned)', FULL, FULL_MISS),
    ('May (ORAS look)', 'may', ('rmxp', 'sprite_pack_oras_may_by_diegowt_dg5bx6o/trProtag_GirlWalk.png'), 'DiegoWT (credit Zailens, commissioned)', FULL, FULL_MISS),
    ('Victor (classic)', 'victor', ('rmxp', 'pokemon_trainer_victor_by_diegowt_dmknht8/trPlayerVictor_Walk.png'), 'DiegoWT (credit Gavin Torem, commissioned)', 'walking only', 'run, bike, surf, fishing, field move, watering, acro bike'),
    ('Victor (gym uniform)', 'victor', ('rmxp', 'pokemon_trainer_victor_by_diegowt_dmknht8/trPlayerVictor_Walk_1.png'), 'DiegoWT (credit Gavin Torem, commissioned)', 'walking only', 'run, bike, surf, fishing, field move, watering, acro bike'),
    ('Gloria (classic)', 'gloria', ('rmxp', 'pokemon_trainer_gloria_by_diegowt_dmyv7wy/trPlayerGloria_Walk.png'), 'DiegoWT (credit Gavin Torem, commissioned)', 'walking only', 'run, bike, surf, fishing, field move, watering, acro bike'),
    ('Gloria (gym uniform)', 'gloria', ('rmxp', 'pokemon_trainer_gloria_by_diegowt_dmyv7wy/trPlayerGloria_Walk_1.png'), 'DiegoWT (credit Gavin Torem, commissioned)', 'walking only', 'run, bike, surf, fishing, field move, watering, acro bike'),
    ('Calem', 'calem', ('boxes', 'calem', [(12, 56, 30, 83), (11, 91, 30, 118), (11, 162, 29, 190)]), 'tebited15, Black/White style (2013, "Credit please")',
     'walk, run, bike, Poke Ball throw, riding Gogoat, one 4-frame set (unclear - maybe roller skates)', 'surf, fishing, watering, acro bike, decorating'),
    ('Serena', 'serena', ('boxes', 'serena', [(14, 50, 34, 77), (14, 82, 34, 109), (13, 142, 35, 169)]), 'tebited15, Black/White style (2013, "Give credit if use")',
     'walk, run, Poke Ball throw, riding Gogoat, one 4-frame set (unclear); bike only facing left/right (unfinished)',
     'bike up/down, surf, fishing, watering, acro bike, decorating'),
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

def new_frames(src):
    kind, v = src[0], src[1]
    if kind == 'rmxp':
        im = halve(Image.open(os.path.join(DG, v)))
        cw, ch = im.width // 4, im.height // 4
        return [im.crop((0, r * ch, cw, (r + 1) * ch)) for r in (0, 1, 3)]
    im = Image.open(CALEM if v == 'calem' else SERENA).convert('RGBA')
    a = np.array(im)
    a[(np.abs(a[..., :3].astype(int) - [205, 225, 142]).sum(-1) < 6) | (a[..., :3] == 255).all(-1)] = 0
    im = Image.fromarray(a)
    return [im.crop(b) for b in src[2]]

def today_frames(folder):
    im = Image.open(os.path.join(OUTF, folder, 'normal.png')).convert('RGBA')
    a = np.array(im); bg = a[0, 0, :3].copy()
    a[(a[..., :3] == bg).all(-1)] = 0
    im = Image.fromarray(a)
    return [im.crop((i * 16, 0, i * 16 + 16, 32)) for i in (0, 2, 1)]

def trim(f):
    b = f.getbbox()
    return f.crop(b) if b else f

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
K, RH, W = 4, 200, 1800
img = Image.new('RGB', (W, 70 + RH * len(ROWS)), (238, 240, 234))
d = ImageDraw.Draw(img)
d.text((12, 10), 'Player outfits, batch 2: today (left)  vs  the sheets you downloaded (right), facing down / left / up, both 4x', font=F, fill=(20, 20, 20))
d.text((12, 38), 'Green = actions the downloaded set has.  Red = actions it does not have.', font=f, fill=(120, 30, 30))
for i, (lab, folder, src, who, has, miss) in enumerate(ROWS):
    y = 70 + i * RH
    d.rectangle((0, y, W, y + RH - 6), fill=(250, 250, 246))
    d.text((12, y + 6), lab, font=F, fill=(20, 20, 20))
    d.text((12, y + 28), 'today', font=f, fill=(120, 30, 30))
    x = 12
    for fr in today_frames(folder):
        g = trim(fr); g = g.resize((g.width * K, g.height * K), Image.NEAREST)
        img.paste(g, (x, y + 50 + (128 - g.height)), g); x += g.width + 16
    d.text((330, y + 28), who, font=f, fill=(120, 30, 30))
    x = 330
    for fr in new_frames(src):
        g = trim(fr); g = g.resize((g.width * K, g.height * K), Image.NEAREST)
        img.paste(g, (x, y + 50 + (128 - g.height)), g); x += g.width + 16
    d.text((800, y + 60), 'has: ' + has, font=f, fill=(20, 110, 40))
    d.text((800, y + 100), 'missing: ' + miss, font=f, fill=(160, 30, 30))
img.save(OUT)
print(OUT, img.size)
