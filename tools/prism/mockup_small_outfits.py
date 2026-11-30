#!/usr/bin/env python3
"""Project Prism: what outfits without full DS sets look like next to the new DS-size people (Brennan 19:0x "show me
example of this then i can choose"). Three choices, each drawn as a row of people standing together at the same size:
  A) keep today's small outfit (Brendan) among the new DS people
  B) Brendan switched to DiegoWT's DS set (ORAS clothes)
  C) a part-DS outfit (Victor): DS when walking, today's small frames when biking / surfing / fishing
Plus a video: Victor walking (DS) then on the bike (today's) beside DS people.

usage: mockup_small_outfits.py REPO FACETS_DIR PACKS_DIR OUTDIR
"""
import sys, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO, FAC, PK, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
K = 5
GROUND = (178, 214, 150)

def crop(im):
    b = im.getbbox(); return im.crop(b) if b else im

def facets(set_, n, col=0):
    return Image.open(os.path.join(FAC, set_, 'gen3/rse', n + '.png')).convert('RGBA').crop((32 * col, 0, 32 * col + 32, 32))

def halved(p):
    im = Image.open(p).convert('RGBA'); a = np.array(im); best = None
    for o in (0, 1):
        b = a[o:o + (a.shape[0] - o) // 2 * 2, o:o + (a.shape[1] - o) // 2 * 2]
        h, w = b.shape[0] // 2, b.shape[1] // 2
        blk = b.reshape(h, 2, w, 2, 4); u = (blk == blk[:, 0:1, :, 0:1, :]).all(axis=(1, 3, 4)).mean()
        if best is None or u > best[0]: best = (u, Image.fromarray(np.ascontiguousarray(blk[:, 0, :, 0, :])))
    return best[1]

def rmxp(p, col=0, row=0):
    im = halved(p); cw, ch = im.width // 4, im.height // 4
    return im.crop((col * cw, row * ch, col * cw + cw, row * ch + ch))

def outfit(who, part, i, w):
    im = Image.open(os.path.join(REPO, 'graphics/object_events/pics/people/wj_outfits', who, part + '.png')).convert('RGBA')
    a = np.array(im); bg = a[0, 0, :3].copy(); a[(a[..., :3] == bg).all(-1)] = 0
    return Image.fromarray(a).crop((i * w, 0, i * w + w, 32))

D = os.path.join(PK, 'diegowt')
npcs = [('hiker', facets('diego', 'HIKER')), ('expert', facets('community', 'EXPERT_M')), ('Roxanne', facets('zaffre', 'ROXANNE')),
        ('Elio', rmxp(os.path.join(D, 'sprite_pack_elio_by_diegowt_dmkfhah/trProtag_BoyWalk.png')))]

def row(d, img, y, title, people, hi):
    d.text((20, y), title, font=F, fill=(20, 20, 20))
    d.rectangle((20, y + 34, img.width - 20, y + 34 + 40 * K), fill=GROUND)
    x = 40
    for i, (lab, spr) in enumerate(people):
        g = spr.resize((spr.width * K, spr.height * K), Image.NEAREST)
        base = y + 34 + 38 * K
        img.paste(g, (x, base - g.height), g)
        d.text((x, base + 8), lab, font=S, fill=(160, 30, 30) if i in hi else (20, 20, 20))
        x += max(g.width, 32 * K) + 30

W = 1500
img = Image.new('RGB', (W, 3 * (40 * K + 110) + 30), (240, 242, 236)); d = ImageDraw.Draw(img)
bren_today = outfit('brendan', 'normal', 0, 16)
bren_ds = rmxp(os.path.join(D, 'sprite_pack_oras_brendan_by_diegowt_dg5bwv4/trProtag_BoyWalk.png'))
row(d, img, 10, "A) Keep today's Brendan (small) among the new people", npcs + [("Brendan (today's)", bren_today)], {4})
row(d, img, 10 + (40 * K + 110), "B) Brendan switched to DiegoWT's DS set (ORAS clothes)", npcs + [('Brendan (DS, ORAS)', bren_ds)], {4})
vic_walk = rmxp(os.path.join(D, 'pokemon_trainer_victor_by_diegowt_dmknht8/trPlayerVictor_Walk.png'))
vic_bike = outfit('victor', 'mach_bike', 0, 32)
vic_surf = outfit('victor', 'surfing', 0, 32)
row(d, img, 10 + 2 * (40 * K + 110), "C) Part-DS outfit: Victor walking (DS), then biking / surfing (today's small frames)",
    npcs[:2] + [('Victor walking (DS)', vic_walk), ('Victor biking (today)', vic_bike), ('Victor surfing (today)', vic_surf)], {3, 4})
img.save(os.path.join(OUT, 'small_outfits.png'))

# video: Victor walks across (DS), then rides (today's small bike), beside DS people; 30 fps, 6 s
fd = os.path.join(OUT, 'vframes'); os.makedirs(fd, exist_ok=True)
walk_left = [rmxp(os.path.join(D, 'pokemon_trainer_victor_by_diegowt_dmknht8/trPlayerVictor_Walk.png'), c, 1) for c in range(4)]
bike_left = [outfit('victor', 'mach_bike', i, 32) for i in (2, 7, 2, 8)]
for t in range(180):
    fr = Image.new('RGB', (1280, 720), GROUND); dd = ImageDraw.Draw(fr)
    dd.rectangle((0, 0, 1280, 60), fill=(240, 242, 236))
    riding = t >= 90
    dd.text((20, 16), 'Victor ' + ('on the bike: today\'s small frames' if riding else 'walking: DiegoWT\'s DS frames') + ' - next to DS people', font=F, fill=(20, 20, 20))
    for i, (lab, spr) in enumerate(npcs):
        g = spr.resize((spr.width * K, spr.height * K), Image.NEAREST); fr.paste(g, (80 + i * 200, 420 - g.height), g)
    seq = bike_left if riding else walk_left
    f = seq[(t // 6) % 4]
    g = f.resize((f.width * K, f.height * K), Image.NEAREST)
    x = int(1150 - (t % 90) * (3 if not riding else 6))
    fr.paste(g, (x, 640 - g.height), g)
    fr.save(os.path.join(fd, '%04d.png' % t))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', os.path.join(fd, '%04d.png'), '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p', '-crf', '16', os.path.join(OUT, 'small_outfits.mp4')], check=True)
print('ok')
