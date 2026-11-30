#!/usr/bin/env python3
"""Project Prism P5: every trainer battle picture in the game vs Pokemon Showdown's Black/White-style trainer pictures
(github.com/smogon/sprites src/_uncategorized/: canonical/trainers/gen5 = official Black/White and Black 2/White 2;
noncanonical/trainers/gen6, gen7 = fan-made in Black/White style).

usage: trainer_matches.py REPO SMOGON_DIR OUTDIR
Writes named.png (named characters), classes.png (same trainer class), gen4.png (DS Gen 4 fill-ins), matches.md (every picture and its candidate).
Kinds: OFFICIAL = the same named character in B2W2; FAN = the same named character, fan-made BW style;
CLASS = the same trainer class in BW/B2W2 (a different drawing of that job); GEN4 = not in BW, but the same character
or class in Diamond/Pearl or HeartGold/SoulSilver (DS, Gen 4 style); NONE = nothing.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

REPO, SMOG, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
R = os.path.join(REPO, 'graphics/trainers/front_pics')
C5 = 'canonical/trainers/gen5/'
NC = 'noncanonical/trainers/'
SKIP = {'none', 'varnell'}       # varnell: Treston's own character, left out (owner rule)
NAMED = {
    'leader_roxanne': [C5 + 'black2-white2/Roxanne.png'], 'leader_brawly': [C5 + 'black2-white2/Brawly.png'],
    'leader_wattson': [C5 + 'black2-white2/Wattson.png'], 'leader_flannery': [C5 + 'black2-white2/Flannery.png'],
    'leader_norman': [C5 + 'black2-white2/Norman.png'], 'leader_winona': [C5 + 'black2-white2/Winona.png'],
    'leader_tate_and_liza': [C5 + 'black2-white2/Tate.png', C5 + 'black2-white2/Liza.png'],
    'leader_juan': [C5 + 'black2-white2/Juan.png'], 'champion_wallace': [C5 + 'black2-white2/Wallace.png'],
    'steven': [C5 + 'black2-white2/Steven.png'], 'champion_steven_frlg': [C5 + 'black2-white2/Steven.png'],
    'wally': [NC + 'gen6/omegaruby-alphasapphire/Wally.png'], 'elite_four_sidney': [NC + 'gen6/omegaruby-alphasapphire/Sidney.png'],
    'aqua_admin_f': [NC + 'gen6/omegaruby-alphasapphire/Shelly.png'], 'salon_maiden_anabel': [NC + 'gen7/sun-moon/Anabel.png'],
    'red': [NC + 'gen7/sun-moon/Red.png'], 'champion_rival_frlg': [NC + 'gen7/sun-moon/Blue.png'],
    'rival_late_frlg': [NC + 'gen7/sun-moon/Blue.png'],
}
OFFICIAL = {k for k, v in NAMED.items() if v[0].startswith(C5)}
C4 = 'canonical/trainers/gen4/'
GEN4 = {   # nothing in Black/White: the same named character or class in Diamond/Pearl/Platinum or HeartGold/SoulSilver (DS)
    'leader_brock_frlg': 'heartgold-soulsilver/Brock', 'leader_misty_frlg': 'heartgold-soulsilver/Misty',
    'leader_lt_surge_frlg': 'heartgold-soulsilver/Lt._Surge', 'leader_erika_frlg': 'heartgold-soulsilver/Erika',
    'leader_koga_frlg': 'heartgold-soulsilver/Koga', 'leader_sabrina_frlg': 'heartgold-soulsilver/Sabrina',
    'leader_blaine_frlg': 'heartgold-soulsilver/Blaine', 'leader_giovanni_frlg': 'heartgold-soulsilver/Giovanni',
    'elite_four_bruno_frlg': 'heartgold-soulsilver/Bruno', 'elite_four_lance_frlg': 'heartgold-soulsilver/Lance',
    'janine': 'heartgold-soulsilver/Janine', 'rival_early_frlg': 'heartgold-soulsilver/Blue',
    'aroma_lady': 'diamond-pearl/Aroma_Lady', 'bird_keeper': 'diamond-pearl/Bird_Keeper', 'bug_catcher': 'diamond-pearl/Bug_Catcher',
    'camper': 'diamond-pearl/Camper', 'picnicker': 'diamond-pearl/Picnicker', 'collector': 'diamond-pearl/Collector',
    'dragon_tamer': 'diamond-pearl/Dragon_Tamer', 'ninja_boy': 'diamond-pearl/Ninja_Boy', 'ruin_maniac': 'diamond-pearl/Ruin_Maniac',
    'sailor': 'diamond-pearl/Sailor', 'tuber_f': 'diamond-pearl/Tuber~F', 'tuber_m': 'diamond-pearl/tuber',
    'pokemaniac': 'heartgold-soulsilver/Poke__0301_Maniac', 'young_couple': 'diamond-pearl/Young_Couple',
    'burglar': 'heartgold-soulsilver/Burglar', 'juggler': 'heartgold-soulsilver/Juggler', 'super_nerd': 'heartgold-soulsilver/Super_Nerd',
    'rocket_grunt_m': 'heartgold-soulsilver/Rocket_Grunt', 'rocket_grunt_f': 'heartgold-soulsilver/Rocket_Grunt~F',
}
CLASS = {'youngster': 'Youngster', 'lass': 'Lass', 'hiker': 'Hiker', 'fisherman': 'Fisherman', 'gentleman': 'Gentleman',
         'lady': 'Lady', 'parasol_lady': 'Parasol_Lady', 'psychic_m': 'Psychic', 'psychic_f': 'Psychic~F',
         'rich_boy': 'Rich_Boy', 'swimmer_m': 'Swimmer', 'swimmer_f': 'Swimmer~F', 'twins': 'Twins',
         'pokefan_m': 'Poke__0301fan', 'pokefan_f': 'Poke__0301fan~F', 'pokemon_breeder_m': 'Poke__0301mon_Breeder',
         'pokemon_breeder_f': 'Poke__0301mon_Breeder~F', 'pokemon_breeder': 'Poke__0301mon_Breeder~F',
         'pokemon_ranger_m': 'Poke__0301mon_Ranger', 'pokemon_ranger_f': 'Poke__0301mon_Ranger~F',
         'cooltrainer_m': 'Ace_Trainer', 'cooltrainer_f': 'Ace_Trainer~F', 'cool_trainer_m': 'Ace_Trainer',
         'cool_trainer_f': 'Ace_Trainer~F', 'battle_girl': 'Battle_Girl', 'black_belt': 'Blackbelt',
         'school_kid_m': 'School_Kid', 'school_kid_f': 'School_Kid~F', 'scientist': 'Scientist', 'biker': 'Biker',
         'beauty': 'b2w2:Beauty', 'guitarist': 'b2w2:Guitarist'}

def cls_path(base):
    v = CLASS[base]
    return C5 + ('black2-white2/' + v[5:] if v.startswith('b2w2:') else 'black-white/' + v) + '.png'

def game_pic(n):
    im = Image.open(os.path.join(R, n + '.png'))
    im.info['transparency'] = 0
    im = im.convert('RGBA')
    return im.crop(im.getbbox())

def sm(p):
    im = Image.open(os.path.join(SMOG, 'src/_uncategorized', p)).convert('RGBA')
    return im.crop(im.getbbox())

rows = []
for f in sorted(os.listdir(R)):
    n = f[:-4]
    if n in SKIP: continue
    base = n[:-5] if n.endswith('_frlg') else n
    if n in NAMED:
        rows.append((n, 'OFFICIAL' if n in OFFICIAL else 'FAN', NAMED[n]))
    elif base in CLASS:
        rows.append((n, 'CLASS', [cls_path(base)]))
    elif n in GEN4 or base in GEN4:
        rows.append((n, 'GEN4', [C4 + GEN4.get(n, GEN4.get(base)) + '.png']))
    else:
        rows.append((n, 'NONE', []))

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)

def sheet(sel, title, out, K=3, cols=4, lab='B/W-style'):
    CW, CH = 560, 300
    n = len(sel); rws = (n + cols - 1) // cols
    img = Image.new('RGB', (cols * CW, 50 + rws * CH), (250, 250, 246)); d = ImageDraw.Draw(img)
    d.text((10, 12), title, font=F, fill=(20, 20, 20))
    for i, (name, kind, srcs) in enumerate(sel):
        x0, y0 = (i % cols) * CW + 10, 50 + (i // cols) * CH
        d.text((x0, y0), name + '  [' + kind.lower() + ']', font=S, fill=(20, 20, 20))
        g = game_pic(name); gg = g.resize((g.width * K, g.height * K), Image.NEAREST)
        img.paste(gg, (x0, y0 + 24 + (240 - gg.height) // 2), gg)
        d.text((x0, y0 + 270), 'today %dx%d' % g.size, font=S, fill=(120, 30, 30))
        x = x0 + 230
        for s in srcs:
            b = sm(s); k = max(1, min(3, 240 // max(b.height, 1)))
            bb = b.resize((b.width * k, b.height * k), Image.NEAREST)
            img.paste(bb, (x, y0 + 24 + (240 - bb.height) // 2), bb); x += bb.width + 8
        d.text((x0 + 230, y0 + 270), (lab + ' %dx%d' % sm(srcs[0]).size) + (' + 1 more' if len(srcs) > 1 else ''), font=S, fill=(20, 110, 40))
    img.save(out)

sheet([r for r in rows if r[1] in ('OFFICIAL', 'FAN')], 'Named characters: today (left, 3x)  vs  Black/White style (right; official B2W2, or fan-made where marked)', os.path.join(OUT, 'named.png'))
sheet([r for r in rows if r[1] == 'CLASS' and not r[0].endswith('_frlg')], 'Same trainer class: today (left, 3x)  vs  Black/White (right) - a different drawing of the same job', os.path.join(OUT, 'classes.png'))
with open(os.path.join(OUT, 'matches.md'), 'w') as o:
    from collections import Counter
    c = Counter(k for _, k, _ in rows)
    o.write('# Trainer pictures vs Black/White style (%d pictures)\n\n' % len(rows))
    o.write(' | '.join('%s %d' % kv for kv in sorted(c.items())) + '\n\n| picture | kind | candidate |\n|---|---|---|\n')
    for n, k, s in rows:
        o.write('| %s | %s | %s |\n' % (n, k, ', '.join(x.split('trainers/')[1] for x in s)))
sheet([r for r in rows if r[1] == 'GEN4' and (r[0].startswith(('leader_', 'elite_', 'janine', 'rival_')) or not r[0].endswith('_frlg'))],
      'Not in Black/White: today (left, 3x)  vs  the same character or class in Diamond/Pearl or HeartGold/SoulSilver (right, DS)', os.path.join(OUT, 'gen4.png'), lab='DS Gen 4')
print({k: sum(1 for r in rows if r[1] == k) for k in ('OFFICIAL', 'FAN', 'CLASS', 'GEN4', 'NONE')})
