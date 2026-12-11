#!/usr/bin/env python3
"""Project Prism P5: Brennan's picks for the Black-White trainer battle pictures -> the files the game reads.

usage: trainer_picks.py REPO SPRITES_DL PRISM_SRC OUT_GEN5_DIR REPORT_DIR
  SPRITES_DL: has smogon/src/_uncategorized (smogon/sprites) and largepnut/sprites/trainers (Showdown's trainer
              sprites, with index.php = the artists).  PRISM_SRC: has b2w2/trainers_b2w2.png, packs/kyledove_oras,
              duncapham/.
Writes into OUT_GEN5_DIR (the folder that becomes prism/gen5 next to the game): t~<picture>.png for every game
trainer picture that has a pick, and adds their lines to its index.txt (kept sorted, as the game searches it).
Writes into REPORT_DIR: picks.md (every picture: what it uses, artist, terms), picks_*.png (today vs the pick).

The picks (docs/PRISM_TASKS.md, Brennan 2026-11-29 19:2x and the final search's answers):
1. named characters: official Black 2/White 2 (Showdown's canonical gen5 set; Kanto leaders, Janine, Blue, Lance and
   Red from B2W2's own trainer sheet), then fan-made Black/White style (Wally, Sidney, Shelly, Anabel);
2. Hoenn jobs: Kyledove's ORAS Trainer Class Sprites (45: 11 that had nothing + 34 overlapping) - shown at half
   size (they are drawn 2x, 160x160 = the DS's 80x80); files used as they are ("please do not edit/recolour/splice");
3. other jobs: official Black/White or Black 2/White 2 (same class), else Diamond/Pearl or HeartGold/SoulSilver;
4. duncapham's 12 gap fillers ("use all");
5. other leftover Hoenn trainers: Pokemon Showdown's (Kyledove's RSE look first; "DO NOT EDIT" - used as they are);
6. no source: today's picture stays (nothing written).
HELD for Brennan (today's stays until he picks): Archie (Showdown gen6 / usum), Brendan and May (hyo-oppa /
kyledove) - he asked to see them side by side first; Kanto-only leftovers that have Showdown versions (Lorelei,
Agatha, Oak, Channeler, Leaf) - his answer named Hoenn trainers only.
A file is never edited: a still copied (or, for B2W2's sheet, the assembled trainer cut out of its panel; Tate and
Liza's two pictures put side by side on one canvas, untouched).
"""
import os
import re
import shutil
import sys

import numpy as np
from collections import Counter
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

REPO, DL, PSRC, OUT, REP = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
os.makedirs(REP, exist_ok=True)
U = os.path.join(DL, 'smogon/src/_uncategorized')
SD = os.path.join(DL, 'largepnut/sprites/trainers')
KD = os.path.join(PSRC, 'packs/kyledove_oras/ORAS Trainer Classes')
DC = os.path.join(PSRC, 'duncapham')
C5B, C5B2 = 'canonical/trainers/gen5/black-white/', 'canonical/trainers/gen5/black2-white2/'
DP, HG = 'canonical/trainers/gen4/diamond-pearl/', 'canonical/trainers/gen4/heartgold-soulsilver/'
NC = 'noncanonical/trainers/'
SD_CREDIT = {}
for cred in (os.path.join(SD, 'index.php'), os.path.join(os.path.dirname(DL.rstrip('/')), 'refs/psclient/play.pokemonshowdown.com/sprites/trainers/index.php')):
    if os.path.exists(cred):   # (the artists: Showdown client's sprites/trainers/index.php)
        SD_CREDIT.update(re.findall(r'"([^"]+)\.png" => "([^"]+)"', open(cred).read()))

T_SMOG_OFF = 'Pokemon Black/White / Black 2/White 2 (Nintendo/Game Freak), via smogon/sprites'
T_SMOG_DS = 'Pokemon Diamond/Pearl / HeartGold/SoulSilver (Nintendo/Game Freak), via smogon/sprites'
T_SHEET = 'Pokemon Black 2/White 2 trainer sheet, ripped by redblueyellow (The Spriters Resource; "No credit needed.")'

# game picture -> (source kind, path or key, artist/credit, terms)
P = {}
def pick(n, kind, src, credit, terms):
    P[n] = (kind, src, credit, terms)

# 1. named characters
for n, f in [('leader_roxanne', 'Roxanne'), ('leader_brawly', 'Brawly'), ('leader_wattson', 'Wattson'),
             ('leader_flannery', 'Flannery'), ('leader_norman', 'Norman'), ('leader_winona', 'Winona'),
             ('leader_juan', 'Juan'), ('champion_wallace', 'Wallace'), ('steven', 'Steven'),
             ('champion_steven_frlg', 'Steven')]:
    pick(n, 'smog', C5B2 + f + '.png', 'Nintendo/Game Freak (official B2W2)', T_SMOG_OFF)
pick('leader_tate_and_liza', 'pair', (C5B2 + 'Tate.png', C5B2 + 'Liza.png'), 'Nintendo/Game Freak (official B2W2)', T_SMOG_OFF)
for n, k in [('leader_brock_frlg', 91), ('leader_misty_frlg', 92), ('leader_lt_surge_frlg', 93),
             ('leader_erika_frlg', 94), ('leader_sabrina_frlg', 95), ('leader_blaine_frlg', 96),
             ('leader_giovanni_frlg', 97), ('janine', 106), ('rival_early_frlg', 126), ('rival_late_frlg', 126),
             ('champion_rival_frlg', 126), ('elite_four_lance_frlg', 127), ('red', 162)]:
    pick(n, 'sheet', k, 'Nintendo/Game Freak (official B2W2), rip redblueyellow', T_SHEET)
for n, f, who in [('wally', 'gen6/omegaruby-alphasapphire/Wally.png', 'fan-made, smogon/sprites noncanonical'),
                  ('elite_four_sidney', 'gen6/omegaruby-alphasapphire/Sidney.png', 'fan-made, smogon/sprites noncanonical'),
                  ('aqua_admin_f', 'gen6/omegaruby-alphasapphire/Shelly.png', 'fan-made, smogon/sprites noncanonical'),
                  ('salon_maiden_anabel', 'gen7/sun-moon/Anabel.png', 'fan-made, smogon/sprites noncanonical')]:
    pick(n, 'smog', NC + f, who, 'Smogon sprite project: free for non-profit use, credit required')

# 2. Kyledove's ORAS set
KYLE = [('aqua_grunt_f', 'AQUAGRUNT_F'), ('aqua_grunt_m', 'AQUAGRUNT_M'), ('expert_f', 'EXPERT_F'), ('expert_m', 'EXPERT_M'),
        ('kindler', 'KINDLER'), ('bug_maniac', 'BUGMANIAC'), ('interviewer', 'INTERVIEWERS'), ('sr_and_jr', 'TEAMMATES'),
        ('swimming_triathlete_m', 'TRIATHLETE'), ('running_triathlete_m', 'TRIATHLETE2'), ('cycling_triathlete_m', 'TRIATHLETE3'),
        ('aroma_lady', 'AROMALADY'), ('bird_keeper', 'BIRDKEEPER'), ('bug_catcher', 'BUGCATCHER'), ('camper', 'CAMPER_M'),
        ('picnicker', 'CAMPER_F'), ('collector', 'COLLECTOR'), ('dragon_tamer', 'DRAGONTAMER'), ('ninja_boy', 'NINJABOY'),
        ('pokemaniac', 'POKEMANIAC'), ('ruin_maniac', 'RUINMANIAC'), ('sailor', 'SAILOR'), ('tuber_f', 'TUBER_F'),
        ('tuber_m', 'TUBER_M'), ('young_couple', 'YOUNGCOUPLE'), ('cooltrainer_f', 'ACETRAINER_F'),
        ('cooltrainer_m', 'ACETRAINER_M'), ('battle_girl', 'BATTLEGIRL'), ('beauty', 'BEAUTY'), ('fisherman', 'FISHERMAN'),
        ('gentleman', 'GENTLEMAN'), ('guitarist', 'GUITARIST'), ('lady', 'LADY'), ('lass', 'LASS'),
        ('parasol_lady', 'PARASOLLADY'), ('pokefan_f', 'POKEFAN_F'), ('pokefan_m', 'POKEFAN_M'),
        ('pokemon_breeder_f', 'POKEMONBREEDER_F'), ('pokemon_breeder_m', 'POKEMONBREEDER_M'),
        ('pokemon_ranger_f', 'POKEMONRANGER_F'), ('pokemon_ranger_m', 'POKEMONRANGER_M'), ('rich_boy', 'RICHBOY'),
        ('school_kid_f', 'SCHOOLGIRL'), ('school_kid_m', 'SCHOOLBOY'), ('youngster', 'YOUNGSTER')]
for n, f in KYLE:
    pick(n, 'kyle', f, 'Hyo' if f == 'ACETRAINER_M' else 'Kyledove',
         'Kyledove "ORAS Trainer Class Sprites" (Eevee Expo 853): credit; "please do not edit/recolour/splice my sprites"')

# 3. other jobs: official BW/B2W2 class, else DS Gen 4
CLASS = {'hiker': 'Hiker', 'psychic_m': 'Psychic', 'psychic_f': 'Psychic~F', 'swimmer_m': 'Swimmer',
         'swimmer_f': 'Swimmer~F', 'twins': 'Twins', 'pokemon_breeder': 'Poke__0301mon_Breeder~F', 'black_belt': 'Blackbelt',
         'scientist': 'Scientist', 'biker': 'Biker', 'cool_trainer_m': 'Ace_Trainer', 'cool_trainer_f': 'Ace_Trainer~F',
         'youngster': 'Youngster', 'lass': 'Lass', 'fisherman': 'Fisherman', 'gentleman': 'Gentleman', 'lady': 'Lady',
         'parasol_lady': 'Parasol_Lady', 'rich_boy': 'Rich_Boy', 'pokefan_m': 'Poke__0301fan', 'pokefan_f': 'Poke__0301fan~F',
         'pokemon_breeder_m': 'Poke__0301mon_Breeder', 'pokemon_breeder_f': 'Poke__0301mon_Breeder~F',
         'pokemon_ranger_m': 'Poke__0301mon_Ranger', 'pokemon_ranger_f': 'Poke__0301mon_Ranger~F',
         'cooltrainer_m': 'Ace_Trainer', 'cooltrainer_f': 'Ace_Trainer~F', 'battle_girl': 'Battle_Girl',
         'school_kid_m': 'School_Kid', 'school_kid_f': 'School_Kid~F', 'beauty': 'b2w2:Beauty', 'guitarist': 'b2w2:Guitarist'}
GEN4 = {'leader_koga_frlg': HG + 'Koga', 'elite_four_bruno_frlg': HG + 'Bruno',
        'aroma_lady': DP + 'Aroma_Lady', 'bird_keeper': DP + 'Bird_Keeper', 'bug_catcher': DP + 'Bug_Catcher',
        'camper': DP + 'Camper', 'picnicker': DP + 'Picnicker', 'collector': DP + 'Collector',
        'dragon_tamer': DP + 'Dragon_Tamer', 'ninja_boy': DP + 'Ninja_Boy', 'ruin_maniac': DP + 'Ruin_Maniac',
        'sailor': DP + 'Sailor', 'tuber_f': DP + 'Tuber~F', 'tuber_m': DP + 'tuber', 'pokemaniac': HG + 'Poke__0301_Maniac',
        'young_couple': DP + 'Young_Couple', 'burglar': HG + 'Burglar', 'juggler': HG + 'Juggler',
        'super_nerd': HG + 'Super_Nerd', 'rocket_grunt_m': HG + 'Rocket_Grunt', 'rocket_grunt_f': HG + 'Rocket_Grunt~F'}

# 4. duncapham's 12 gap fillers
DUNC = [('elite_four_drake', 'drake'), ('cycling_triathlete_f', 'tri2'), ('running_triathlete_f', 'tri1'),
        ('old_couple', 'oldcouple'), ('crush_girl_frlg', 'crushgirl'), ('crush_kin_frlg', 'crushkin'),
        ('cue_ball_frlg', 'cueball'), ('engineer_frlg', 'engineer'), ('gamer_frlg', 'gamer'), ('painter_frlg', 'painter'),
        ('rocker_frlg', 'rocker'), ('tamer_frlg', 'tamer')]
for n, f in DUNC:
    pick(n, 'dunc', f, 'duncapham' + (' (base: IceJkai)' if n == 'elite_four_drake' else ''),
         'duncapham (DeviantArt): "It\'s free to use, but remember to credit me"')

# 5. leftover Hoenn trainers: Showdown's
for n, f in [('magma_grunt_m', 'magmagrunt-rse'), ('magma_grunt_f', 'magmagruntf-rse'), ('magma_admin', 'tabitha'),
             ('aqua_admin_m', 'matt'), ('magma_leader_maxie', 'maxie-gen6'), ('elite_four_phoebe', 'phoebe-gen6'),
             ('elite_four_glacia', 'glacia'), ('pyramid_king_brandon', 'brandon'), ('arena_tycoon_greta', 'greta'),
             ('pike_queen_lucy', 'lucy'), ('factory_head_noland', 'noland'), ('palace_maven_spenser', 'spenser'),
             ('dome_ace_tucker', 'tucker'), ('hex_maniac', 'hexmaniac-gen6'), ('sis_and_bro', 'sisandbro')]:
    pick(n, 'sd', f, SD_CREDIT.get(f, 'Nintendo/Game Freak (official; no artist listed)'),
         'Pokemon Showdown trainer sprites: "Credit must be given to the appropriate artist ... DO NOT EDIT without permission."')

# 6. Brennan 2026-12-02 (on the overnight review): "All picture options - B is fine" (Archie kyledove USUM, Brendan
#    brendan-e, May may-e); "Ruby/Sapphire - use Emerald outfit for the Hoenn region" (the R/S-outfit pictures get the
#    same Emerald ones); "Kanto - use the showdown ones".
for n, f in [('aqua_leader_archie', 'archie-usum'), ('brendan', 'brendan-e'), ('may', 'may-e'),
             ('brendan_rs', 'brendan-e'), ('may_rs', 'may-e'), ('elite_four_lorelei_frlg', 'lorelei-lgpe'),
             ('elite_four_agatha_frlg', 'agatha-lgpe'), ('professor_oak_frlg', 'oak'), ('channeler_frlg', 'channeler-lgpe'),
             ('leaf', 'leaf-masters')]:
    pick(n, 'sd', f, SD_CREDIT.get(f, 'Nintendo/Game Freak (official; no artist listed)'),
         'Pokemon Showdown trainer sprites: "Credit must be given to the appropriate artist ... DO NOT EDIT without permission."')

# 7. Brennan 2026-12-02 (day-2 review, trainers still without a picture): "sure thats fine" - Black/White's own Young
#    Couple for the Kanto cool couple (and Showdown's swimmerf-gen6 by kyledove for the swimming female triathlete: not
#    on the work machine yet - picked up from SD when it is there); "i attached a photo of the trainer Kris, use the
#    battle scene picture for copycat" (PRISM_SRC/kris/kris_sheet.png, his attachment; artist not named on the sheet).
pick('cool_couple_frlg', 'sd', 'youngcouple', SD_CREDIT.get('youngcouple', 'Nintendo/Game Freak (official; no artist listed)'),
     'Pokemon Showdown trainer sprites: "Credit must be given to the appropriate artist ... DO NOT EDIT without permission."')
if os.path.exists(os.path.join(SD, 'swimmerf-gen6.png')):
    pick('swimming_triathlete_f', 'sd', 'swimmerf-gen6', SD_CREDIT.get('swimmerf-gen6', 'kyledove'),
         'Pokemon Showdown trainer sprites: "Credit must be given to the appropriate artist ... DO NOT EDIT without permission."')
# the Kris sheet as he sent it had been saved as a JPEG somewhere (about 1,300 blurred colours in the small picture), so
# the picture is cleaned like Shadow Lugia (tools/prism/missing_fill.py clean_jpeg: background off, 16 colours as the
# DS's own trainer pictures have); nothing redrawn. KRIS_BOX = the small full-body picture next to the palette dots.
KRIS_BOX = (161, 211, 204, 285)
pick('copycat', 'kris', KRIS_BOX, 'kimba616 (DeviantArt, "HGSS Kris Sprites"; Brennan 2026-12-02)', 'no terms read yet (the page is not reachable from the work machine)')

# 8. Brennan 2026-12-02 21:01 (after the day-3 review): "use this for Sis and Bro in prism review - day 3" - a GBA-size
#    (64x64) Sis and Bro picture he attached (artist not named: asked); the 80x80 female swimmer he attached with it is
#    taken for the swimming female triathlete (the swimmerf-gen6 he was asked to download - asked to confirm).
#    Copycat: "use the far left trainer sprite for the Foe for Copycat, dont use the others." (= the one already used;
#    the sheet is kimba616's "HGSS Kris Sprites" on DeviantArt).
pick('sis_and_bro_frlg', 'file', 'sisbro/sis_and_bro.png', 'Nintendo/Game Freak (the Ruby/Sapphire/Emerald Sis and Bro sprite; Brennan: Bulbapedia)', 'official sprite')
pick('swimming_triathlete_f', 'file', 'swimmer/swimmer_f.png', 'kyledove (Showdown swimmerf-gen6, as Brennan sent it)',
     'Pokemon Showdown trainer sprites: "Credit must be given to the appropriate artist ... DO NOT EDIT without permission."')

HELD = {'aqua_leader_archie': 'Archie: Showdown archie-gen6 (Brumirage) or archie-usum (kyledove) - Brennan to see both',
        'brendan': 'Brendan: Showdown brendan (hyo-oppa) or brendan-e (kyledove) - Brennan to see both',
        'brendan_rs': 'Brendan (R/S outfit): Showdown brendan-rs (kyledove) - with the Brendan question',
        'may': 'May: Showdown may (hyo-oppa) or may-e (kyledove) - Brennan to see both',
        'may_rs': 'May (R/S outfit): Showdown may-rs (kyledove) - with the May question',
        'elite_four_lorelei_frlg': 'Lorelei: Showdown lorelei-lgpe (Brumirage) - Kanto; his answer named Hoenn only',
        'elite_four_agatha_frlg': 'Agatha: Showdown agatha-lgpe (Brumirage) - Kanto',
        'professor_oak_frlg': 'Oak: Showdown oak - Kanto', 'channeler_frlg': 'Channeler: Showdown channeler-lgpe - Kanto',
        'leaf': 'Leaf: Showdown leaf-masters (kyledove) - Kanto'}

# duncapham pictures drawn on a plain coloured square. Brennan 2026-12-02: "Make sure there is no background ... It
# needs to be only her player sprite" (crush girl), "no background only player sprite" (cue ball).
DUNC_BACKGROUND = ('crushgirl', 'cueball')

def no_background(im):
    """the plain background (the corner colour, everywhere it touches the edge) made see-through; the figure untouched"""
    a = np.array(im)
    h, w = a.shape[:2]
    bg = a[0, 0].copy()
    seen = np.zeros((h, w), bool)
    todo = [(y, x) for y in range(h) for x in (0, w - 1)] + [(y, x) for x in range(w) for y in (0, h - 1)]
    while todo:
        y, x = todo.pop()
        if 0 <= y < h and 0 <= x < w and not seen[y, x] and (a[y, x] == bg).all():
            seen[y, x] = True
            todo += [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
    a[seen] = 0
    # a tiny stray mark left floating in the old background (crush girl has a 2-pixel one
    # beside her, almost the background colour) goes too: any piece of 4 pixels or fewer
    # that touches nothing else
    solid = a[:, :, 3] > 0
    done = np.zeros((h, w), bool)
    for y0 in range(h):
        for x0 in range(w):
            if solid[y0, x0] and not done[y0, x0]:
                piece, todo = [], [(y0, x0)]
                done[y0, x0] = True
                while todo:
                    y, x = todo.pop()
                    piece.append((y, x))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = y + dy, x + dx
                            if 0 <= yy < h and 0 <= xx < w and solid[yy, xx] and not done[yy, xx]:
                                done[yy, xx] = True
                                todo.append((yy, xx))
                if len(piece) <= 4:
                    for y, x in piece:
                        a[y, x] = 0
    return Image.fromarray(a)

def game_pic(n):
    g = Image.open(os.path.join(REPO, 'graphics/trainers/front_pics', n + '.png')); g.info['transparency'] = 0
    return g.convert('RGBA')

def sheet_figs():
    a = np.array(Image.open(os.path.join(PSRC, 'b2w2/trainers_b2w2.png')).convert('RGB')).astype(int)
    figs = {}
    for r in range(41):
        for c in range(4):
            x0, y0 = 2 + c * 258, 2 + r * 130
            p = a[y0:y0 + 128, x0:x0 + 256]
            bg = np.array(Counter(map(tuple, p.reshape(-1, 3))).most_common(1)[0][0])
            fg = np.abs(p - bg).sum(-1) > 8
            lab, n = ndimage.label(ndimage.binary_dilation(fg, iterations=2))
            best = None
            for i, sl in enumerate(ndimage.find_objects(lab)):
                h = sl[0].stop - sl[0].start
                score = h + (sl[1].start > 128) * 20
                if h >= 30 and (best is None or score > best[0]):
                    best = (score, sl, i + 1)
            if best is not None:
                sl = best[1]; m = (lab[sl] == best[2]) & fg[sl]
                rgba = np.zeros(m.shape + (4,), np.uint8); rgba[..., :3] = p[sl]; rgba[..., 3] = m * 255
                figs[r * 4 + c] = Image.fromarray(rgba)
    return figs

def load(kind, src):
    """the pick as an RGBA image at the DS's pixel size (80x80 class), and how it was made"""
    if kind == 'smog':
        return Image.open(os.path.join(U, src)).convert('RGBA'), 'copied'
    if kind == 'pair':
        a, b = (Image.open(os.path.join(U, s)).convert('RGBA') for s in src)
        a, b = a.crop(a.getbbox()), b.crop(b.getbbox())
        c = Image.new('RGBA', (a.width + b.width + 2, max(a.height, b.height)), (0, 0, 0, 0))
        c.paste(a, (0, c.height - a.height)); c.paste(b, (a.width + 2, c.height - b.height))
        return c, 'two pictures side by side'
    if kind == 'sheet':
        return FIGS[src], 'cut out of panel %d' % src
    if kind == 'kyle':
        im = Image.open(os.path.join(KD, src + '.png')); im.info['transparency'] = 0
        return im.convert('RGBA'), 'copied (drawn 2x: shown at half size)'
    if kind == 'dunc':
        im = Image.open(os.path.join(DC, src + '.png')).convert('RGBA')
        if src in DUNC_BACKGROUND:
            return no_background(im), 'copied, its plain background made see-through (Brennan 2026-12-02)'
        return im, 'copied'
    if kind == 'sd':
        return Image.open(os.path.join(SD, src + '.png')).convert('RGBA'), 'copied'
    if kind == 'file':
        return Image.open(os.path.join(PSRC, src)).convert('RGBA'), 'copied'
    if kind == 'repo':
        return Image.open(os.path.join(REPO, src)).convert('RGBA'), 'copied'
    if kind == 'kris':
        import importlib.util
        spec = importlib.util.spec_from_file_location('missing_fill', os.path.join(REPO, 'tools/prism/missing_fill.py'))
        mf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mf)
        im = mf.clean_jpeg(os.path.join(PSRC, 'kris/kris_sheet.png'), src, 16)
        return im.crop(im.getbbox()), 'cut out of the Kris sheet and cleaned (it was JPEG-damaged); nothing redrawn'
    raise ValueError(kind)

# 9. Brennan 2026-12-11 13:45 (Project Prism - Change 1): "Use this picture for poke maniac" - his sheet's battle
#    picture (tools/prism/maniac_sheet.py makes the 80x80 file from it; artist not named)
for _n in ('pokemaniac', 'pokemaniac_frlg'):
    pick(_n, 'repo', 'pc_data/prism/trainers/t~pokemaniac.png', 'Brennan (2026-12-11; artist not named)', 'Brennan\'s own picture')

names = re.findall(r'\{TRAINER_PIC_\w+, "(\w+)"\}', open(os.path.join(REPO, 'src/platform/prism_trainer_names.h')).read())
FIGS = sheet_figs()
rows = []
for n in names:
    if n in ('none', 'varnell') or n.startswith('wj_'):
        continue
    base = n[:-5] if n.endswith('_frlg') else n
    if n not in P:
        if base in CLASS:
            v = CLASS[base]
            src = C5B2 + v[5:] + '.png' if v.startswith('b2w2:') else C5B + v + '.png'
            pick(n, 'smog', src, 'Nintendo/Game Freak (official BW/B2W2, same class)', T_SMOG_OFF)
        elif n in GEN4 or base in GEN4:
            pick(n, 'smog', GEN4.get(n, GEN4.get(base)) + '.png', 'Nintendo/Game Freak (official DS Gen 4)', T_SMOG_DS)
    if n in P and not (n.endswith('_frlg') and P[n][0] == 'kyle'):
        kind, src, credit, terms = P[n]
        im, how = load(kind, src)
        scale = 2 if kind == 'kyle' else 1
        # the file the game reads: the picture as it is (Kyledove's at their own 2x: the game sizes every picture to
        # its own trainer's height, so the scale only matters for the report)
        out = os.path.join(OUT, 't~' + n + '.png')
        if how == 'copied' or how.startswith('copied'):
            path = {'smog': lambda s: os.path.join(U, s), 'kyle': lambda s: os.path.join(KD, s + '.png'),
                    'dunc': lambda s: os.path.join(DC, s + '.png'), 'sd': lambda s: os.path.join(SD, s + '.png'),
                    'file': lambda s: os.path.join(PSRC, s), 'repo': lambda s: os.path.join(REPO, s)}[kind](src)
            im.save(out)   # (as RGBA PNG: palette PNGs with a transparent index read the same everywhere)
        else:
            im.save(out)
        rows.append((n, kind, src, credit, terms, how, im.size, scale))
    else:
        rows.append((n, 'HELD' if n in HELD else 'KEEP', '', HELD.get(n, ''), '', 'today\'s picture stays', None, 1))

# index lines (still pictures: 1 frame, 0 ms), merged into index.txt and kept sorted
idx = os.path.join(OUT, 'index.txt')
old = [l for l in open(idx).read().splitlines() if l and not l.startswith('t~')] if os.path.exists(idx) else []
new = ['t~%s %d %d 1 0' % (n, sz[0], sz[1]) for n, k, s, c, t, h, sz, sc in rows if sz]
open(idx, 'w').write('\n'.join(sorted(old + new)) + '\n')

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 16)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
def contact(sel, title, out, cols=6):
    CW, CH, K = 330, 250, 2
    img = Image.new('RGB', (cols * CW, 44 + ((len(sel) + cols - 1) // cols) * CH), (250, 250, 246)); d = ImageDraw.Draw(img)
    d.text((10, 12), title, font=F, fill=(20, 20, 20))
    for i, r in enumerate(sel):
        n = r[0]; x0, y0 = (i % cols) * CW + 8, 44 + (i // cols) * CH
        d.text((x0, y0), n, font=S, fill=(20, 20, 20))
        g = game_pic(n); g = g.crop(g.getbbox()); gg = g.resize((g.width * K, g.height * K), Image.NEAREST)
        img.paste(gg, (x0, y0 + 20 + max(0, 190 - gg.height)), gg)
        if r[6]:
            im = Image.open(os.path.join(OUT, 't~' + n + '.png')).convert('RGBA'); im = im.crop(im.getbbox())
            k = K / r[7]
            # same height as today's, as the game draws it (true shape)
            k = gg.height / im.height
            b = im.resize((max(1, round(im.width * k)), gg.height), Image.NEAREST)
            img.paste(b, (x0 + 150, y0 + 20 + max(0, 190 - b.height)), b)
            d.text((x0, y0 + 216), r[3][:44], font=S, fill=(20, 110, 40))
        else:
            d.text((x0 + 150, y0 + 100), r[1].lower(), font=F, fill=(160, 40, 40))
    img.save(out)

done = [r for r in rows if r[6]]
for i in range(0, len(done), 36):
    contact(done[i:i + 36], 'Trainer pictures: today (left) vs Black-White pick (right, drawn at today\'s height as the game will) %d-%d'
            % (i + 1, min(i + 36, len(done))), os.path.join(REP, 'picks_%d.png' % (i // 36 + 1)))
contact([r for r in rows if not r[6]], 'Trainer pictures that keep today\'s (KEEP: no source; HELD: waiting for Brennan)',
        os.path.join(REP, 'picks_kept.png'))
with open(os.path.join(REP, 'picks.md'), 'w') as o:
    c = Counter(r[1] for r in rows)
    o.write('# Black-White trainer battle pictures - what each uses (%d pictures)\n\n' % len(rows))
    o.write(' | '.join('%s %d' % kv for kv in sorted(c.items())) + '\n\n')
    o.write('| picture | source | file | artist / credit | how | terms |\n|---|---|---|---|---|---|\n')
    for n, kind, src, credit, terms, how, sz, sc in rows:
        s = (' + '.join(src) if all(isinstance(v, str) for v in src) else 'kris_sheet.png box %s' % (src,)) if isinstance(src, tuple) else str(src)
        o.write('| %s | %s | %s | %s | %s | %s |\n' % (n, kind, s, credit, how, terms))
print(Counter(r[1] for r in rows))
