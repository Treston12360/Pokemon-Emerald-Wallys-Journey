#!/usr/bin/env python3
"""Project Prism: does mixing sources look mismatched? Lines up pictures from every source family at the same scale,
today (top) vs the Black-White option (bottom), for trainer battle pictures and for overworld people.

usage: mockup_mix_lineup.py REPO SMOGON_DIR B2W2_FIGS_PKL KYLEDOVE_DIR FACETS_DIR PACKS_DIR B2W2_DIR OUTDIR
(B2W2_FIGS_PKL: the panel pictures pulled by trainer_b2w2_sheet.py, pickled as numpy arrays.)
"""
import sys, os, pickle
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO, SMOG, PKL, KD, FAC, PK, B2, OUT = sys.argv[1:9]
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
U = os.path.join(SMOG, 'src/_uncategorized')
figs = pickle.load(open(PKL, 'rb'))

def crop(im):
    return im.crop(im.getbbox())

def game_trainer(n):
    g = Image.open(os.path.join(REPO, 'graphics/trainers/front_pics', n + '.png')); g.info['transparency'] = 0
    return crop(g.convert('RGBA'))

def png(p):
    return crop(Image.open(p).convert('RGBA'))

def kyle(n):
    im = Image.open(os.path.join(KD, n + '.png')); im.info['transparency'] = 0
    im = im.convert('RGBA'); im = im.resize((im.width // 2, im.height // 2), Image.NEAREST)
    return crop(im)

T = [('youngster', png(os.path.join(U, 'canonical/trainers/gen5/black-white/Youngster.png')), 'Black/White (official)'),
     ('leader_roxanne', png(os.path.join(U, 'canonical/trainers/gen5/black2-white2/Roxanne.png')), 'B2W2 (official)'),
     ('leader_brock_frlg', crop(Image.fromarray(figs[91])), 'B2W2 sheet (official)'),
     ('bug_catcher', png(os.path.join(U, 'canonical/trainers/gen4/diamond-pearl/Bug_Catcher.png')), 'Diamond/Pearl (official)'),
     ('leader_koga_frlg', png(os.path.join(U, 'canonical/trainers/gen4/heartgold-soulsilver/Koga.png')), 'HGSS (official)'),
     ('expert_m', kyle('EXPERT_M'), 'Kyledove (fan, ORAS)'),
     ('aqua_grunt_m', kyle('AQUAGRUNT_M'), 'Kyledove (fan, ORAS)'),
     ('wally', png(os.path.join(U, 'noncanonical/trainers/gen6/omegaruby-alphasapphire/Wally.png')), 'fan-made BW style')]

def lineup(items, title, out, K):
    W = 40 + sum(max(max(a.width, b.width) * K, 110) + 40 for _, a, b, _ in items)
    H = 2 * (max(max(a.height, b.height) for _, a, b, _ in items) * K + 90) + 80
    img = Image.new('RGB', (W, H), (236, 240, 232)); d = ImageDraw.Draw(img)
    d.text((20, 12), title, font=F, fill=(20, 20, 20))
    rowh = (H - 80) // 2
    for r, lab in enumerate(('today', 'Black-White option')):
        y0 = 60 + r * rowh
        d.text((20, y0), lab, font=F, fill=(120, 30, 30))
        base = y0 + rowh - 40
        x = 20
        for name, a, b, src in items:
            g = (a if r == 0 else b); g = g.resize((g.width * K, g.height * K), Image.NEAREST)
            img.paste(g, (x, base - g.height), g)
            if r == 1:
                for li, part in enumerate(src.replace(' (', '\n(').split('\n')):
                    d.text((x, base + 6 + li * 18), part, font=S, fill=(20, 20, 20))
            x += max(max(a.width, b.width) * K, 110) + 40
    img.save(out)

lineup([(n, game_trainer(n), b, s) for n, b, s in T],
       'Trainer battle pictures from every source, side by side at the same size (3x)', os.path.join(OUT, 'mix_trainers.png'), 3)

# overworld people: front-facing standing frame of each source
def facets(set_, n):
    im = Image.open(os.path.join(FAC, set_, 'gen3/rse', n + '.png')).convert('RGBA')
    return crop(im.crop((0, 0, 32, 32)))

def game_ow(path, pal, w=16, h=32):
    # people use the palette of their palette tag (npc_*.pal), not the PNG's own (people_catalog.py)
    im = Image.open(os.path.join(REPO, 'graphics/object_events/pics/people', path))
    lines = open(os.path.join(REPO, 'graphics/object_events/palettes', pal)).read().split()
    cols = [int(v) for v in lines[3:3 + int(lines[2]) * 3]]
    im.putpalette(cols + [0] * (768 - len(cols))); im.info['transparency'] = 0
    return crop(im.convert('RGBA').crop((0, 0, w, h)))

def rmxp_half(p, row=0):
    im = Image.open(p).convert('RGBA'); a = np.array(im)
    best = None
    for o in (0, 1):
        b = a[o:o + (a.shape[0] - o) // 2 * 2, o:o + (a.shape[1] - o) // 2 * 2]
        h, w = b.shape[0] // 2, b.shape[1] // 2
        blk = b.reshape(h, 2, w, 2, 4); u = (blk == blk[:, 0:1, :, 0:1, :]).all(axis=(1, 3, 4)).mean()
        if best is None or u > best[0]: best = (u, Image.fromarray(np.ascontiguousarray(blk[:, 0, :, 0, :])))
    im = best[1]; cw, ch = im.width // 4, im.height // 4
    return crop(im.crop((0, row * ch, cw, (row + 1) * ch)))

def b2w2_player(who):
    sh = Image.open(os.path.join(B2, who + '.png')).convert('RGBA')
    c = sh.crop((1, 34, 33, 66)); px = c.load()
    for yy in range(c.height):
        for xx in range(c.width):
            r, g, b_, a_ = px[xx, yy]
            if r > 200 and g < 60 and b_ > 200: px[xx, yy] = (0, 0, 0, 0)
    return crop(c)

def outfit(who):
    im = Image.open(os.path.join(REPO, 'graphics/object_events/pics/people/wj_outfits', who, 'normal.png')).convert('RGBA')
    a = np.array(im); bg = a[0, 0, :3].copy(); a[(a[..., :3] == bg).all(-1)] = 0
    return crop(Image.fromarray(a).crop((0, 0, 16, 32)))

O = [('hiker', game_ow('hiker.png', 'npc_1.pal'), facets('diego', 'HIKER'), 'DiegoWT (Facets DIEGO)'),
     ('expert_m', game_ow('expert_m.png', 'npc_4.pal'), facets('community', 'EXPERT_M'), 'Kyledove & co (COMMUNITY)'),
     ('roxanne', game_ow('gym_leaders/roxanne.png', 'npc_1.pal'), facets('zaffre', 'ROXANNE'), 'PurpleZaffre (ZAFFRE)'),
     ('nate', outfit('nate'), b2w2_player('nate'), 'B2W2 (official)'),
     ('lucas', outfit('lucas'), rmxp_half(os.path.join(PK, 'Lucas_and_Dawn_Sprites/ALL Lucas and Dawn Sprites/Overworlds/NPC_199_Lucas.png')), 'PurpleZaffre (Platinum)'),
     ('ethan', outfit('ethan'), rmxp_half(os.path.join(PK, 'Gen_4_OWs_v1.5_-_Vanilla_Sunshine/trchar000.png')), 'HGSS (official)'),
     ('elio', outfit('elio'), rmxp_half(os.path.join(PK, 'diegowt/sprite_pack_elio_by_diegowt_dmkfhah/trProtag_BoyWalk.png')), 'DiegoWT (Gen 4 style)'),
     ('brendan', outfit('brendan'), outfit('brendan'), 'today (kept)')]
lineup(O, 'Overworld people from every source, side by side at the same size (5x)', os.path.join(OUT, 'mix_overworld.png'), 5)
print('ok')
