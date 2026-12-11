#!/usr/bin/env python3
"""Project Prism P5: Kyledove's "ORAS Trainer Class Sprites" (Eevee Expo 853; credit Kyledove, Male Ace Trainer by Hyo;
"please do not edit/recolour/splice my sprites") vs the game's trainer pictures.

usage: trainer_kyledove.py REPO KYLEDOVE_DIR SMOGON_DIR OUTDIR
Writes new.png (trainers that had nothing, now covered), overlap.png (jobs that already have a Black/White or DS pick:
today | that pick | Kyledove), kyledove.md. Kyledove's files are 160x160 and shown at half size here (= 80x80 like the
official DS pictures) only for the comparison.
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

REPO, KD, SMOG, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
U = os.path.join(SMOG, 'src/_uncategorized')
NEW = [('aqua_grunt_f', 'AQUAGRUNT_F'), ('aqua_grunt_m', 'AQUAGRUNT_M'), ('expert_f', 'EXPERT_F'), ('expert_m', 'EXPERT_M'),
       ('kindler', 'KINDLER'), ('bug_maniac', 'BUGMANIAC'), ('interviewer', 'INTERVIEWERS'), ('sr_and_jr', 'TEAMMATES'),
       ('swimming_triathlete_m', 'TRIATHLETE'), ('running_triathlete_m', 'TRIATHLETE2'), ('cycling_triathlete_m', 'TRIATHLETE3')]
B5 = 'canonical/trainers/gen5/black-white/'; B52 = 'canonical/trainers/gen5/black2-white2/'
DP = 'canonical/trainers/gen4/diamond-pearl/'; HG = 'canonical/trainers/gen4/heartgold-soulsilver/'
OVER = [('aroma_lady', DP + 'Aroma_Lady', 'AROMALADY'), ('bird_keeper', DP + 'Bird_Keeper', 'BIRDKEEPER'),
        ('bug_catcher', DP + 'Bug_Catcher', 'BUGCATCHER'), ('camper', DP + 'Camper', 'CAMPER_M'), ('picnicker', DP + 'Picnicker', 'CAMPER_F'),
        ('collector', DP + 'Collector', 'COLLECTOR'), ('dragon_tamer', DP + 'Dragon_Tamer', 'DRAGONTAMER'), ('ninja_boy', DP + 'Ninja_Boy', 'NINJABOY'),
        ('pokemaniac', HG + 'Poke__0301_Maniac', 'POKEMANIAC'), ('ruin_maniac', DP + 'Ruin_Maniac', 'RUINMANIAC'), ('sailor', DP + 'Sailor', 'SAILOR'),
        ('tuber_f', DP + 'Tuber~F', 'TUBER_F'), ('tuber_m', DP + 'tuber', 'TUBER_M'), ('young_couple', DP + 'Young_Couple', 'YOUNGCOUPLE'),
        ('cooltrainer_f', B5 + 'Ace_Trainer~F', 'ACETRAINER_F'), ('cooltrainer_m', B5 + 'Ace_Trainer', 'ACETRAINER_M'),
        ('battle_girl', B5 + 'Battle_Girl', 'BATTLEGIRL'), ('beauty', B52 + 'Beauty', 'BEAUTY'), ('fisherman', B5 + 'Fisherman', 'FISHERMAN'),
        ('gentleman', B5 + 'Gentleman', 'GENTLEMAN'), ('guitarist', B52 + 'Guitarist', 'GUITARIST'), ('lady', B5 + 'Lady', 'LADY'),
        ('lass', B5 + 'Lass', 'LASS'), ('parasol_lady', B5 + 'Parasol_Lady', 'PARASOLLADY'), ('pokefan_f', B5 + 'Poke__0301fan~F', 'POKEFAN_F'),
        ('pokefan_m', B5 + 'Poke__0301fan', 'POKEFAN_M'), ('pokemon_breeder_f', B5 + 'Poke__0301mon_Breeder~F', 'POKEMONBREEDER_F'),
        ('pokemon_breeder_m', B5 + 'Poke__0301mon_Breeder', 'POKEMONBREEDER_M'), ('pokemon_ranger_f', B5 + 'Poke__0301mon_Ranger~F', 'POKEMONRANGER_F'),
        ('pokemon_ranger_m', B5 + 'Poke__0301mon_Ranger', 'POKEMONRANGER_M'), ('rich_boy', B5 + 'Rich_Boy', 'RICHBOY'),
        ('school_kid_f', B5 + 'School_Kid~F', 'SCHOOLGIRL'), ('school_kid_m', B5 + 'School_Kid', 'SCHOOLBOY'), ('youngster', B5 + 'Youngster', 'YOUNGSTER')]

def crop(im):
    return im.crop(im.getbbox())

def game(n):
    g = Image.open(os.path.join(REPO, 'graphics/trainers/front_pics', n + '.png')); g.info['transparency'] = 0
    return crop(g.convert('RGBA'))

def kyle(n):
    im = Image.open(os.path.join(KD, n + '.png')); im.info['transparency'] = 0
    im = im.convert('RGBA')
    return crop(im.resize((im.width // 2, im.height // 2), Image.NEAREST))

def sm(p):
    return crop(Image.open(os.path.join(U, p + '.png')).convert('RGBA'))

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)

def sheet(rows, title, labels, out, K=2, cols=4):
    n = len(rows[0][1]); CW = 40 + n * 190; CH = 230
    img = Image.new('RGB', (cols * CW, 50 + ((len(rows) + cols - 1) // cols) * CH), (250, 250, 246)); d = ImageDraw.Draw(img)
    d.text((10, 12), title, font=F, fill=(20, 20, 20))
    for i, (name, pics) in enumerate(rows):
        x0, y0 = (i % cols) * CW + 10, 50 + (i // cols) * CH
        d.text((x0, y0), name, font=S, fill=(20, 20, 20))
        for j, p in enumerate(pics):
            g = p.resize((p.width * K, p.height * K), Image.NEAREST)
            if g.height > 170: g = p
            img.paste(g, (x0 + j * 190, y0 + 22 + (175 - g.height)), g)
            d.text((x0 + j * 190, y0 + 202), labels[j], font=S, fill=(120, 30, 30) if j == 0 else (20, 110, 40))
    img.save(out)

sheet([(n, [game(n), kyle(k)]) for n, k in NEW], 'Trainers that had nothing - today (left) vs Kyledove ORAS (right), 2x',
      ['today', 'Kyledove'], os.path.join(OUT, 'new.png'))
sheet([(n, [game(n), sm(p), kyle(k)]) for n, p, k in OVER], 'Jobs that already have a pick - today | current pick (official BW / B2W2 / DS Gen 4) | Kyledove ORAS (fan), 2x',
      ['today', 'current pick', 'Kyledove'], os.path.join(OUT, 'overlap.png'), cols=3)
with open(os.path.join(OUT, 'kyledove.md'), 'w') as o:
    o.write('# Kyledove ORAS Trainer Class Sprites vs the game\n\nNow covered (had nothing): ' + ', '.join(n for n, _ in NEW) +
            '\n\nAlso drawn by Kyledove (already have an official pick): ' + ', '.join(n for n, _, _ in OVER) + '\n')
print('ok', len(NEW), len(OVER))
