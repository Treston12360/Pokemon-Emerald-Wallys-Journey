#!/usr/bin/env python3
"""Project Prism P5, last search: Pokemon Showdown's trainer sprites (play.pokemonshowdown.com/sprites/trainers; credits
in smogon/pokemon-showdown-client sprites/trainers/index.php: "Credit must be given to the appropriate artist if used
elsewhere. DO NOT EDIT without permission."), fetched from the GitHub mirror largepnut/sprites, vs today's pictures for
the trainers that still had nothing (and a few better matches).

usage: trainer_showdown_avatars.py REPO MIRROR_TRAINERS_DIR CREDITS_PHP OUT.png
"""
import sys, os, re
from PIL import Image, ImageDraw, ImageFont

REPO, MT, CRED, OUT = sys.argv[1:5]
credits = dict(re.findall(r'"([^"]+\.png)" => "([^"]+)"', open(CRED).read()))
ROWS = [('magma_grunt_m', ['magmagrunt-rse', 'magmagrunt']), ('magma_grunt_f', ['magmagruntf-rse', 'magmagruntf']),
        ('magma_admin', ['tabitha', 'courtney']), ('aqua_admin_m', ['matt']), ('aqua_grunt_m', ['aquagrunt-rse']),
        ('aqua_grunt_f', ['aquagruntf-rse']), ('aqua_leader_archie', ['archie-gen6', 'archie-usum']),
        ('magma_leader_maxie', ['maxie-gen6']), ('brendan', ['brendan-e', 'brendan']), ('brendan_rs', ['brendan-rs']),
        ('may', ['may-e', 'may']), ('may_rs', ['may-rs']), ('wally', ['wally-rse', 'wally']),
        ('elite_four_phoebe', ['phoebe-gen6']), ('elite_four_glacia', ['glacia']), ('salon_maiden_anabel', ['anabel']),
        ('pyramid_king_brandon', ['brandon']), ('arena_tycoon_greta', ['greta']), ('pike_queen_lucy', ['lucy']),
        ('factory_head_noland', ['noland']), ('palace_maven_spenser', ['spenser']), ('dome_ace_tucker', ['tucker']),
        ('hex_maniac', ['hexmaniac-gen6']), ('elite_four_lorelei_frlg', ['lorelei-lgpe']), ('elite_four_agatha_frlg', ['agatha-lgpe']),
        ('leader_koga_frlg', ['koga-lgpe', 'koga']), ('elite_four_bruno_frlg', ['bruno']), ('professor_oak_frlg', ['oak']),
        ('channeler_frlg', ['channeler-lgpe']), ('leaf', ['leaf-masters']), ('sis_and_bro', ['sisandbro']),
        ('juggler_frlg', ['juggler'])]

def crop(im):
    return im.crop(im.getbbox())

def game(n):
    g = Image.open(os.path.join(REPO, 'graphics/trainers/front_pics', n + '.png')); g.info['transparency'] = 0
    return crop(g.convert('RGBA'))

def sd(n):
    return crop(Image.open(os.path.join(MT, n + '.png')).convert('RGBA'))

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
K, CW, CH, cols = 2, 560, 240, 4
img = Image.new('RGB', (cols * CW, 50 + ((len(ROWS) + cols - 1) // cols) * CH), (250, 250, 246)); d = ImageDraw.Draw(img)
d.text((10, 12), "Last search - Pokemon Showdown's trainer sprites: today (left)  vs  candidates (right, artist under each), 2x", font=F, fill=(20, 20, 20))
for i, (n, cands) in enumerate(ROWS):
    x0, y0 = (i % cols) * CW + 10, 50 + (i // cols) * CH
    d.text((x0, y0), n, font=S, fill=(20, 20, 20))
    pics = [(game(n), 'today')] + [(sd(c), '%s\n%s' % (c, credits.get(c + '.png', 'official (no artist listed)'))) for c in cands]
    x = x0
    for p, lab in pics:
        g = p.resize((p.width * K, p.height * K), Image.NEAREST)
        if g.height > 180: g = p
        img.paste(g, (x, y0 + 20 + (180 - g.height)), g)
        for li, part in enumerate(lab.split('\n')):
            d.text((x, y0 + 202 + li * 15), part, font=S, fill=(120, 30, 30) if lab == 'today' else (20, 110, 40))
        x += max(g.width, 150) + 20
img.save(OUT)
print('ok', len(ROWS))
