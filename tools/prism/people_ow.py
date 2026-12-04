#!/usr/bin/env python3
"""Project Prism P5: other people in the overworld as their Black 2/White 2 look-alikes (Brennan 2026-12-03, day-7
question 2: "B" - "Use the Black 2/White 2 look-alikes where one exists (the rest stay)").

usage: people_ow.py REPO
Reads graphics/prism/sources/sheets/5_SpritersResource_B2W2_Overworld_Entities/overworld_entities.png (The Spriters
Resource "Pokemon Black 2 / White 2 - Overworld - Overworld Entities"), the matches in tools/prism/people_matches.py
(made by eye on 2026-11-29: each game person -> the front frame of its B2W2 look-alike) and the game's own people
(tools/prism/people_catalog.py's way: graphics info -> picture, palette).
Writes, per person:
  graphics/prism/ow/people/<Name>.png       the full-colour frames (32x32 each, the game's order)
  graphics/prism/ow/game/people/<Name>.png  the 16-colour stand-in in the person's own (shared) palette - its pixels are
                                            written by tools/pc/hicolor.py (graphics/prism/ow/people/hicolor_list.txt)
  graphics/prism/ow/people/hicolor_list.txt and src/data/object_events/prism_people_gfx.h (the game's table)
The B2W2 blocks come in two layouts (cells of 32x32, given here from the matched front frame at (0, 0)):
  A (most):  row 0: north stand (-64,0), north step (-32,0), south stand (0,0), south step (32,0)
             row 1: west stand (-64,32), west step (-32,32), west step (0,32); the nurse: her bow at (32,32)
             (one step frame for north and south: the DS draws the other step mirrored - so is it here)
  B (youngster, lass, black belt): 3 columns (stand, step, step) x 4 rows: north (y -32), south (0), east (32), west (64)
The game's frame order (sAnimTable_Standard): 0 S, 1 N, 2 W, 3-4 S steps, 5-6 N steps, 7-8 W steps (east = west
mirrored); the nurse adds 9 = her bow (sAnimTable_Nurse). Each block's plain background colour is made see-through.
Steven, the swimmers in the water, the cycling triathletes, the biker and the twin come from RPG Maker sheets (RMXP
below: kleinstudio's Steven, DiegoWT's OW PACK) - Brennan's day-9 answers 2 and 3. Hoenn and Kanto leaders that appear in B2W2's World
Tournament: asked on the review page first.
"""
import os, re, sys, json
from PIL import Image

REPO = sys.argv[1]
P = lambda *a: os.path.join(REPO, *a)
ENT = Image.open(P('graphics/prism/sources/sheets/5_SpritersResource_B2W2_Overworld_Entities/overworld_entities.png')).convert('RGBA')
src = open(P('tools/prism/people_matches.py')).read()
M = eval(src[src.index('M = {') + 4:src.index('}\n# not Prism') + 1])

PEOPLE = ['Hiker', 'HikerFrlg', 'Sailor', 'SailorFrlg', 'Scientist1', 'Scientist2', 'Scientist', 'Gentleman', 'GentlemanFrlg',
          'Policeman', 'BlackBelt', 'BlackBeltFrlg', 'Cook', 'Chef', 'WorkerM', 'Clerk', 'MartEmployee', 'OldMan', 'OldMan1',
          'OldMan2', 'OldWoman', 'OldWomanFrlg', 'Youngster', 'YoungsterFrlg', 'Lass', 'LassFrlg', 'Beauty', 'BeautyFrlg',
          'LittleBoy', 'LittleBoyFrlg', 'LittleGirl', 'LittleGirlFrlg', 'Nurse', 'NurseFrlg',
          'Wallace', 'Brock', 'Red', 'Roxanne', 'Giovanni', 'Lance', 'Steven', 'SwimmerM', 'SwimmerF', 'SwimmerMWater', 'SwimmerFWater', 'CyclingTriathleteM', 'CyclingTriathleteF', 'Biker', 'Twin']
LAYOUT_B = {(256, 384), (256, 192), (672, 512)}   # youngster, lass, black belt
# Brennan 2026-12-03 day-9 answers 2 and 3 ("B"): sprites from RPG Maker 4x4 sheets drawn at 2x (rows face down / left /
# right / up, columns stand / step / stand / step) - Steven: kleinstudio's "Kymotonian Steven complete" (DeviantArt,
# sent by Brennan); swimmers in the water, cycling triathletes, biker, twin: DiegoWT's OW PACK v2.
DW = 'graphics/prism/sources/sheets/1_DiegoWT_OW_PACK_v2/OW PACK/'
LD7 = 'graphics/prism/sources/sheets/7_Leaders_from_Brennan/'
LD10 = 'graphics/prism/sources/sheets/10_From_Brennan_day10/'
RMXP = {'Steven': 'graphics/prism/sources/sheets/6_kleinstudio_Steven/kymotonian_steven_complete.png',
        'SwimmerMWater': DW + 'trSwimmer_M.png', 'SwimmerFWater': DW + 'trSwimmer_F.png',
        'SwimmerM': DW + 'trSwimmer_M.png', 'SwimmerF': DW + 'trSwimmer_F.png',   # (Hoenn's swimmers; the two above: Kanto's)
        'CyclingTriathleteM': DW + 'trCyclist_M.png', 'CyclingTriathleteF': DW + 'trCyclist_F.png',
        'Biker': DW + 'trMotorcyclist.png', 'Twin': DW + 'trTwins.png',
        # Brennan 2026-12-03 22:47 (day-9 question 1, "you look up links ... i will provide them"): leaders' full sheets
        'Wallace': LD7 + 'wallace_champion_purplezaffre.png',      # PurpleZaffre, "Commission - Champion Wallace"
        # Brock: zeekeer's (LD7 brock_frlg_anime_zeekeer.png) replaced 2026-12-04 by Brennan's IMG_6250 (STRIP9) - day-10 answer 5 C
        'Red': LD7 + 'red_classic_bw_jikaroriginal.png',
        # Brennan 2026-12-03 23:12 ("this is the best i can provide"): Roxanne (PurpleZaffre, "Hoenn Gym Leader Roxanne"),
        # Giovanni (pizzasun, "Redesigned Giovanni Gen IV Sprite Sheet")
        'Roxanne': LD7 + 'roxanne_purplezaffre.png', 'Giovanni': LD7 + 'giovanni_gen4_pizzasun.png',
        # Brennan 2026-12-03 23:21: Flannery and Juan (PurpleZaffre, "Hoenn Gym Leader Flannery" / "... Juan")
        'Flannery': LD7 + 'flannery_purplezaffre.png', 'Juan': LD7 + 'juan_purplezaffre.png',
        # Brennan 2026-12-04 09:31 (day-10 answers 1 "A", 2 "A": PurpleZaffre's sets, sent as images): Norman, Wattson,
        # Archie, Maxie, Lorelei, Brawly (in place of brawlzilla's), Winona (in place of aveontrainer's); Prof. Birch
        'Norman': LD10 + 'norman_purplezaffre.png', 'Wattson': LD10 + 'wattson_purplezaffre.png',
        'Archie': LD10 + 'archie_purplezaffre.png', 'Maxie': LD10 + 'maxie_purplezaffre.png',
        'Lorelei': LD10 + 'lorelei_purplezaffre.png', 'Brawly': LD10 + 'brawly_purplezaffre.png',
        'Winona': LD10 + 'winona_purplezaffre.png', 'ProfBirch': LD10 + 'birch_wolfang62.png',
        # day-11 answer 1 "B": IMG_6240 is Tate, IMG_6241 is Liza (PurpleZaffre); Birch: wolfang62 ("Birch - Sprite Overworld")
        'Tate': LD10 + 'tate_purplezaffre.png', 'Liza': LD10 + 'liza_purplezaffre.png',
        # Brennan 2026-12-04 12:44, "for brendan and wally" (in place of the big sheet, day-12 answer 1 C): kleinstudio's
        # "Kymotonian Wally Complete" -> the Wally NPC
        'Wally': LD10 + 'wally_kymotonian_kleinstudio.png'}   # Brendan: WALK_RUN below
# Brennan 2026-12-03 23:21: 1x RPG Maker sheets (4 columns stand/step/stand/step of 32x48, rows S, W, E, N) whose people
# are taller than 32 (40-42 px): Winona and Tate (aveontrainer, "Winona" / "Tate") - drawn in 64x64 frames at their own
# size, not shrunk (BIG); Liza: no sheet, keeps today's
RMXP1X = {}   # 2026-12-04: Brennan - aveontrainer's Winona and Tate "way too big"; Winona: PurpleZaffre's; Tate: today's
# until Brennan says which of his two PurpleZaffre sheets (IMG_6241 / IMG_6240) is Tate and which Liza
# Brennan 2026-12-03 23:21: Brawly (brawlzilla, "Brawly Gen IV Overworld Sprites"): 3x4 cells of 32x32, frames in its own
# order - (row, col) of each frame the game needs, read by eye: S, N, W, S steps, N steps, W steps
CELLS1X_UNUSED = {'Brawly': (LD7 + 'brawly_gen4_brawlzilla.png',
                      [(1, 2), (0, 0), (1, 0), (2, 2), (3, 2), (0, 2), (3, 1), (2, 0), (3, 0)])}
# Brennan 2026-12-04 (day-11 answer 2): IMG_6254 = "ninja boy and channeler(girl)" - akizakura16 "Ninja Trainers": two 1x
# RPG Maker sheets side by side, 35x35 cells (rows S, W, E, N; columns stand/step/stand/step); each cell's 32x32 window
# (x 1..32, y 3..34) holds the whole person - no scaling (cut_check() checks no pixel is lost)
GRID35 = {'NinjaBoy': (LD10 + 'ninja_trainers_akizakura16.png', 0), 'Channeler': (LD10 + 'ninja_trainers_akizakura16.png', 141)}
# Brennan 2026-12-04 (day-11 answers 4 and 5): JPEG sheets made into clean PNG strips by tools/prism/jpeg_sheets.py
# (9 frames of 32x32 in the game's order): Brock (his IMG_6250, in place of zeekeer's), Team Rocket grunts (IMG_6262)
STRIP9 = {n: LD10 + 'clean/%s.png' % n for n in ('Brock', 'RocketM', 'RocketF', 'MagmaMemberF', 'MagmaMemberM', 'AquaMemberM',
                                                   'SwimmerMLand', 'SwimmerFLand')}
# (swimmers on land: tools/prism/land_swimmers.py - Brennan 2026-12-04 13:12, his make_land_swimmers.py's way + his body base)
# (Magma and Aqua grunts: Brennan 2026-12-04 12:44, "team magma, team aqua" - see jpeg_sheets.py teams())
# Brennan 2026-12-04 (day-12 note on Tate and Liza: "try making them just a bit smaller"; day-13: "their eyes look off,
# unless you can fix that. try fixing them if it doesnt work change them back to before."): the day-12 way (area filter)
# blurred the eyes. Now 2 whole rows come out of the normal frames - one in the hair (top 35%), one in the lower body
# (60-90%), each the row most like the row above it - so the face's pixels are untouched. 26 px -> 24 px.
SHRINK = {'Tate': 2, 'Liza': 2}   # rows taken out (ROWCUT)
CELLS1X = {}   # brawlzilla's Brawly replaced by PurpleZaffre's (2026-12-04)
BIG = set(RMXP1X)
# 1x sheets of 32x32 cells, 3 columns (stand, step, step), rows by direction: Lance (x-5-4-5-2, "Lance Overworld Sprite
# Sheet") - rows north, south, west, east
GRID1X = {'Lance': (LD7 + 'lance_x-5-4-5-2.png', {'N': 0, 'S': 1, 'W': 2})}


def grid1x_frames(path, rows):
    sh = Image.open(P(path)).convert('RGBA')
    g = lambda d, c: sh.crop((c * 32, rows[d] * 32, c * 32 + 32, rows[d] * 32 + 32))
    return [g('S', 0), g('N', 0), g('W', 0), g('S', 1), g('S', 2), g('N', 1), g('N', 2), g('W', 1), g('W', 2)]           # jikaroriginal, "Red Classic Version Overworld BW"
# Brennan 2026-12-03 day-9 note on the people: "the ones who do not change with the black/white toggle need a sprite so
# that all npcs show as black/white", and 22:3x "Build my best matches": Claude's picks from DiegoWT's OW PACK v2 (complete
# RPG Maker sets), by look (job, age, clothes, hair); the same sheet may stand for several of the game's people. Shown to
# Brennan on the next review page. People with nothing close (Hoenn/Kanto story characters, Team Aqua/Magma, Frontier
# Brains, Mauville's old men, special poses such as tubers in floats or sitting/lying people) keep today's sprite.
BEST = {
    'Boy1': 'NPC05', 'Boy': 'NPC07', 'Boy2': 'NPC21', 'Boy3': 'NPC23', 'Girl1': 'NPC45', 'Girl2': 'NPC13', 'Girl3': 'NPC46',
    'RichBoy': 'trRichBoy', 'Woman1': 'NPC24', 'Woman1Frlg': 'NPC24', 'Woman2': 'trLady', 'Woman2Frlg': 'trLady',
    'Woman3': 'trClerk_F', 'Woman3Frlg': 'trClerk_F', 'Woman4': 'NPC20', 'Woman5': 'NPC19', 'FatMan': 'NPC10',
    'FatManFrlg': 'NPC10', 'BaldingMan': 'NPC30', 'PokefanF': 'trPokeFan_F', 'PokefanM': 'trPokeFan_M', 'Man1': 'NPC04',
    'Man2': 'NPC25', 'Man3': 'NPC40', 'Man4': 'trClerk_M0', 'Man5': 'NPC44', 'Man': 'NPC01', 'ExpertM': 'NPC02',
    'ExpertF': 'NPC03', 'HotSpringsOldWoman': 'NPC03', 'Camper': 'NPC17', 'CamperFrlg': 'NPC17', 'Picnicker': 'NPC16',
    'PicnickerFrlg': 'NPC16', 'PsychicM': 'trPsychic_M', 'HexManiac': 'trPsychic_F', 'SchoolKidM': 'trSchoolKid_M',
    'Maniac': 'NPC41', 'PokeManiacFrlg': 'NPC41', 'Fisherman': 'trFisher', 'Fisher': 'trFisher',
    'RunningTriathleteM': 'trStriker', 'RunningTriathleteF': 'trBattleGirl', 'CrushGirl': 'trBattleGirl',
    'ReporterM': 'NPC12', 'ReporterF': 'NPC20', 'Cameraman': 'NPC06', 'RooftopSaleWoman': 'trClerk_F', 'Artist': 'trArtist',
    'DevonEmployee': 'trClerk_M1', 'RubySapphireLittleBoy': 'NPC09', 'WorkerF': 'trWorker_2', 'CooltrainerM': 'trAceTrainer_M',
    'CooltrainerF': 'trAceTrainer_F', 'Captain': 'NPC38', 'Rocker': 'trGuitarist', 'GymGuy': 'NPC22',
}
# day-10 sheets check: NPC46_2 has frames missing, NPC37 faces the camera in every frame, NPC35 is one guitar pose -
# Woman5 -> NPC19, ReporterM -> NPC12, Cameraman -> NPC06, Rocker -> trGuitarist (complete four-direction sets)
for _n, _f in BEST.items():
    RMXP.setdefault(_n, DW + _f + '.png')
PEOPLE += [n for n in BEST if n not in PEOPLE]
PEOPLE += ['Brawly', 'Flannery', 'Juan', 'Winona', 'Norman', 'Wattson', 'Archie', 'Maxie', 'Lorelei', 'ProfBirch', 'Tate', 'Liza', 'NinjaBoy', 'Channeler', 'RocketM', 'RocketF', 'MagmaMemberF', 'MagmaMemberM', 'AquaMemberM', 'Wally']
# Rival Brendan: his graphics have 18 frames - walking (0-8) and running (9-17, same order), sAnimTable_BrendanMayNormal.
# Brennan 2026-12-04 13:12, "for brendan walking": kleinstudio "Kymotonian Brendan Complete" (walking) + "Brendan Running"
WALK_RUN = {'RivalBrendanNormal': (LD10 + 'brendan_kymotonian_kleinstudio.png', LD10 + 'brendan_running_kleinstudio.png')}
PEOPLE += list(WALK_RUN)
PEOPLE += ['SwimmerMLand', 'SwimmerFLand']
# the cycling triathletes ride with sAnimTable_AcroBike in the game; as people they only ride about, so their new frames
# (a walk cycle on the bike, no wheelies) take the standard table, which plays the same frames for riding about
ANIMS_STANDARD = {'CyclingTriathleteM', 'CyclingTriathleteF'}


def cells1x_frames(path, cells):
    sh = Image.open(P(path)).convert('RGBA')
    return [sh.crop((c * 32, r * 32, c * 32 + 32, r * 32 + 32)) for r, c in cells]


def grid35_frames(path, x0):
    sh = Image.open(P(path)).convert('RGBA')
    def cell(row, col):
        c = sh.crop((x0 + col * 35, row * 35, x0 + col * 35 + 35, row * 35 + 35))
        f = c.crop((1, 3, 33, 35))
        assert sum(1 for p in f.getdata() if p[3]) == sum(1 for p in c.getdata() if p[3]), (path, row, col)
        return f
    S, W, N = 0, 1, 3
    return [cell(r, c) for r, c in [(S, 0), (N, 0), (W, 0), (S, 1), (S, 3), (N, 1), (N, 3), (W, 1), (W, 3)]]


def rmxp1x_frames(path):
    sh = Image.open(P(path)).convert('RGBA')
    cw, ch = sh.width // 4, sh.height // 4
    def cell(row, col):
        c = sh.crop((col * cw, row * ch, col * cw + cw, row * ch + ch))
        f = Image.new('RGBA', (64, 64), (0, 0, 0, 0))
        f.paste(c, ((64 - cw) // 2, 64 - ch), c)       # bottom-centre, like the fishing frames
        return f
    S, W, N = 0, 1, 3
    return [cell(r, c) for r, c in [(S, 0), (N, 0), (W, 0), (S, 1), (S, 3), (N, 1), (N, 3), (W, 1), (W, 3)]]


def rowcut_frames(frames):
    out = []
    for f in frames:
        px = f.load()
        bb = f.getbbox()
        top, bot = bb[1], bb[3]
        h = bot - top
        def diff(y):
            return sum(1 for x in range(32) if px[x, y] != px[x, y - 1])
        bands = [(top + 1, top + h * 35 // 100), (top + h * 60 // 100, top + h * 90 // 100)]
        cut = [min(range(a, b), key=lambda y: (diff(y), y)) for a, b in bands]
        rows = [y for y in range(32) if y not in cut]
        g = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        gp = g.load()
        for i, y in enumerate(rows):   # rows move down so the feet stay on the bottom
            for x in range(32):
                gp[x, i + len(cut)] = px[x, y]
        out.append(g)
    return out


def shrink_frames(path, target):
    sh = Image.open(P(path)).convert('RGBA')
    cw, ch = sh.width // 4, sh.height // 4
    pal = sorted({p[:3] for p in sh.getdata() if p[3]})
    tall = max(sh.crop((c * cw, 0, c * cw + cw, ch)).getbbox()[3] - sh.crop((c * cw, 0, c * cw + cw, ch)).getbbox()[1]
               for c in range(4))
    k = target / tall
    def cell(row, col):
        c = sh.crop((col * cw, row * ch, col * cw + cw, row * ch + ch))
        w, h = max(1, round(cw * k)), max(1, round(ch * k))
        prem = Image.new('RGBA', c.size, (0, 0, 0, 0))
        prem.paste(c, (0, 0), c)
        small = prem.resize((w, h), Image.BOX)
        out = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        sp, op = small.load(), out.load()
        ox, oy = (32 - w) // 2, 32 - h
        for y in range(h):
            for x in range(w):
                r, g, b, a = sp[x, y]
                if a < 128 or not (0 <= ox + x < 32 and 0 <= oy + y < 32):
                    continue
                r, g, b = (r * 255 // a, g * 255 // a, b * 255 // a)
                op[ox + x, oy + y] = min(pal, key=lambda q: (q[0] - r) ** 2 + (q[1] - g) ** 2 + (q[2] - b) ** 2) + (255,)
        return out
    S, W, N = 0, 1, 3
    return [cell(r, c) for r, c in [(S, 0), (N, 0), (W, 0), (S, 1), (S, 3), (N, 1), (N, 3), (W, 1), (W, 3)]]


def rmxp_frames(path):
    sh = Image.open(P(path)).convert('RGBA')
    cw, ch = sh.width // 4, sh.height // 4
    def cell(row, col):
        c = sh.crop((col * cw, row * ch, col * cw + cw, row * ch + ch))
        pc = c.load()
        # each cell's own 2x2 grid (jikaroriginal's Red: some cells sit one pixel off the sheet's grid): the phase where
        # the most 2x2 blocks are one colour
        def score(dx, dy):
            n = 0
            for y in range(dy, ch - 1, 2):
                for x in range(dx, cw - 1, 2):
                    if pc[x, y][3] and pc[x, y] == pc[x + 1, y] == pc[x, y + 1] == pc[x + 1, y + 1]:
                        n += 1
            return n
        dx, dy = max(((a, b) for a in (0, 1) for b in (0, 1)), key=lambda t: score(*t))
        out = Image.new('RGBA', ((cw - dx) // 2, (ch - dy) // 2), (0, 0, 0, 0))
        po = out.load()
        for y in range(out.height):
            for x in range(out.width):
                q = pc[dx + x * 2, dy + y * 2]
                po[x, y] = q if q[3] > 128 else (0, 0, 0, 0)   # > : kleinstudio's half-transparent shadows (alpha 128) out
        bb = out.getbbox()
        if bb and (out.width > 32 or out.height > 32):
            out = out.crop((max(0, (bb[0] + bb[2]) // 2 - 16), 0, max(0, (bb[0] + bb[2]) // 2 - 16) + 32, bb[3]))
        # bottom-centre in a 32x32 frame (a 2x cell of 64x64 is 32x32 already)
        f = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        f.paste(out, ((32 - out.width) // 2, 32 - out.height), out)
        return f
    S, W, N = 0, 1, 3
    return [cell(r, c) for r, c in [(S, 0), (N, 0), (W, 0), (S, 1), (S, 3), (N, 1), (N, 3), (W, 1), (W, 3)]]


def cell(fx, fy, dx, dy, mirror=False):
    x, y = fx + dx, fy + dy
    key = ENT.getpixel((fx, fy))[:3]
    c = ENT.crop((x, y, x + 32, y + 32))
    px = c.load()
    for j in range(32):
        for i in range(32):
            if px[i, j][3] < 128 or px[i, j][:3] == key:
                px[i, j] = (0, 0, 0, 0)
    return c.transpose(Image.FLIP_LEFT_RIGHT) if mirror else c


def frames(name):
    if name in WALK_RUN:
        return rmxp_frames(WALK_RUN[name][0]) + rmxp_frames(WALK_RUN[name][1])
    if name in SHRINK:
        return rowcut_frames(rmxp_frames(RMXP[name]))
    if name in RMXP1X:
        return rmxp1x_frames(RMXP1X[name])
    if name in CELLS1X:
        return cells1x_frames(*CELLS1X[name])
    if name in GRID35:
        return grid35_frames(*GRID35[name])
    if name in STRIP9:
        sh = Image.open(P(STRIP9[name])).convert('RGBA')
        return [sh.crop((32 * i, 0, 32 * i + 32, 32)) for i in range(9)]
    if name in GRID1X:
        return grid1x_frames(*GRID1X[name])
    if name in RMXP:
        return rmxp_frames(RMXP[name])
    fx, fy = M[name][:2]
    if (fx, fy) in LAYOUT_B:
        g = lambda row, col: cell(fx, fy, col * 32, row * 32)
        N, S, W = -1, 0, 2
        f = [g(S, 0), g(N, 0), g(W, 0), g(S, 1), g(S, 2), g(N, 1), g(N, 2), g(W, 1), g(W, 2)]
    else:
        f = [cell(fx, fy, 0, 0), cell(fx, fy, -64, 0), cell(fx, fy, -64, 32),
             cell(fx, fy, 32, 0), cell(fx, fy, 32, 0, True), cell(fx, fy, -32, 0), cell(fx, fy, -32, 0, True),
             cell(fx, fy, -32, 32), cell(fx, fy, 0, 32)]
        if name.startswith('Nurse'):
            f.append(cell(fx, fy, 32, 32))
    return f


def catalog():
    D = P('src/data/object_events/')
    gfx = open(D + 'object_event_graphics.h').read()
    pal_file = {m.group(1): m.group(2) for m in re.finditer(r'const u16 (gObjectEventPal_\w+)\[\] = INC\w+\("([^"]+)"', gfx)}
    mov = open(P('src/event_object_movement.c')).read()
    tag_pal = {m.group(2): m.group(1) for m in re.finditer(r'\{(gObjectEventPal_\w+),\s*(OBJ_EVENT_PAL_TAG_\w+)\}', mov)}
    info = open(D + 'object_event_graphics_info.h').read()
    out = {}
    for m in re.finditer(r'gObjectEventGraphicsInfo_(\w+) = \{(.*?)\n\};', info, re.S):
        tag = re.search(r'\.paletteTag = ([^,]+),', m.group(2))
        anims = re.search(r'\.anims = (\w+)', m.group(2))
        out[m.group(1)] = (pal_file.get(tag_pal.get(tag.group(1) if tag else '', ''), ''), anims.group(1) if anims else '')
    return out


def read_pal(path):
    v = open(P(path)).read().split()
    return [tuple(int(t) for t in v[3 + 3 * i:6 + 3 * i]) for i in range(int(v[2]))]


def main():
    cat = catalog()
    os.makedirs(P('graphics/prism/ow/people'), exist_ok=True)
    os.makedirs(P('graphics/prism/ow/game/people'), exist_ok=True)
    lst = ['# Project Prism P5 (Brennan 2026-12-03, day-7 question 2 "B"): other people as their Black 2/White 2 look-alikes,',
           '# full colour -> 16-colour stand-ins in each person\'s own shared palette (tools/prism/people_ow.py makes these).',
           '# Run: python3 tools/pc/hicolor.py graphics/hicolor/list.txt graphics/prism/ow/hicolor_list.txt '
           'graphics/prism/ow/people/hicolor_list.txt', '']
    hdr = ['// Project Prism P5 (Brennan 2026-12-03, day-7 question 2 "B": "Use the Black 2/White 2 look-alikes where one exists"):',
           '// other people as their Black 2/White 2 look-alikes (The Spriters Resource\'s B2W2 Overworld Entities sheet), 32x32',
           '// frames in the game\'s order, drawn in full colour by ENG-SPRITES (stand-ins in each person\'s own palette).',
           '// Made by tools/prism/people_ow.py - do not edit. Only with the Black-White option (Prism_OwOn). PC build only.',
           '// Included by src/event_object_movement.c after prism_ow_gfx.h.', '']
    rows = []
    for name in PEOPLE:
        pal_path, anims = cat.get(name, ('', ''))
        want = 'sAnimTable_Nurse' if name.startswith('Nurse') else 'sAnimTable_AcroBike' if name in ANIMS_STANDARD else \
            'sAnimTable_BrendanMayNormal' if name in WALK_RUN else 'sAnimTable_Standard'
        if anims != want or not pal_path.endswith('.pal'):
            print('SKIP', name, anims, pal_path)
            continue
        f = frames(name)
        fs = 64 if name in BIG else 32
        strip = Image.new('RGBA', (fs * len(f), fs), (0, 0, 0, 0))
        for i, fr in enumerate(f):
            strip.paste(fr, (fs * i, 0))
        strip.save(P('graphics/prism/ow/people', name + '.png'))
        pal = read_pal(pal_path)
        flat = [v for c in pal for v in c]
        g = Image.new('P', strip.size, 0)
        g.putpalette(flat + [0] * (768 - len(flat)))
        g.save(P('graphics/prism/ow/game/people', name + '.png'))
        lst.append('graphics/prism/ow/people/%s.png graphics/prism/ow/game/people/%s.png %s' % (name, name, pal_path))
        hdr.append('static const u32 sPrismPeoplePic_%s[] = INCGFX_U32("graphics/prism/ow/game/people/%s.png", ".4bpp", '
                   '"-mwidth %d -mheight %d");' % (name, name, fs // 8, fs // 8))
        hdr.append('static const struct SpriteFrameImage sPrismPeopleTable_%s[] = {overworld_ascending_frames(sPrismPeoplePic_%s, %d, %d)};'
                   % (name, name, fs // 8, fs // 8))
        rows.append(name)
        print(name, len(f), 'frames,', len(set(p[:3] for p in strip.getdata() if p[3])), 'colours, palette', pal_path)
    hdr += ['', 'struct PrismPeopleSet', '{', '    const struct ObjectEventGraphicsInfo *own;',
            '    const struct SpriteFrameImage *images;', '    const union AnimCmd *const *anims; // NULL: the person\'s own',
            '    bool8 big; // 64x64 frames (taller sheets drawn at their own size)', '};', '', 'static const struct PrismPeopleSet sPrismPeople[] = {']
    hdr += ['    {&gObjectEventGraphicsInfo_%s, sPrismPeopleTable_%s, %s, %s},' % (n, n, 'sAnimTable_Standard' if n in ANIMS_STANDARD else 'NULL',
                                                                        'TRUE' if n in BIG else 'FALSE') for n in rows]
    hdr += ['};', '', '// the person\'s own graphics info with the Black 2/White 2 frames (32x32), made once',
            'static struct ObjectEventGraphicsInfo sPrismPeopleInfo[ARRAY_COUNT(sPrismPeople)];',
            'static bool8 sPrismPeopleReady[ARRAY_COUNT(sPrismPeople)];', '',
            'static const struct ObjectEventGraphicsInfo *Prism_PeopleGfxInfo(const struct ObjectEventGraphicsInfo *own)',
            '{', '    extern bool32 Prism_OwOn(void);', '    if (own == NULL || !Prism_OwOn())', '        return NULL;',
            '    for (u32 i = 0; i < ARRAY_COUNT(sPrismPeople); i++)', '    {', '        if (sPrismPeople[i].own != own)',
            '            continue;', '        if (!sPrismPeopleReady[i])', '        {',
            '            sPrismPeopleInfo[i] = *own;', '            if (sPrismPeople[i].big)', '            {',
            '                sPrismPeopleInfo[i].size = 2048;', '                sPrismPeopleInfo[i].width = 64;',
            '                sPrismPeopleInfo[i].height = 64;', '                sPrismPeopleInfo[i].oam = &gObjectEventBaseOam_64x64;',
            '                sPrismPeopleInfo[i].subspriteTables = sOamTables_64x64;', '            }', '            else', '            {',
            '                sPrismPeopleInfo[i].size = 512;', '                sPrismPeopleInfo[i].width = 32;',
            '                sPrismPeopleInfo[i].height = 32;', '                sPrismPeopleInfo[i].oam = &gObjectEventBaseOam_32x32;',
            '                sPrismPeopleInfo[i].subspriteTables = sOamTables_32x32;', '            }',
            '            sPrismPeopleInfo[i].images = sPrismPeople[i].images;',
            '            sPrismPeopleInfo[i].compressed = FALSE;',
            '            if (sPrismPeople[i].anims != NULL)', '                sPrismPeopleInfo[i].anims = sPrismPeople[i].anims;', '            sPrismPeopleReady[i] = TRUE;', '        }',
            '        return &sPrismPeopleInfo[i];', '    }', '    return NULL;', '}', '']
    open(P('graphics/prism/ow/people/hicolor_list.txt'), 'w').write('\n'.join(lst) + '\n')
    open(P('src/data/object_events/prism_people_gfx.h'), 'w').write('\n'.join(hdr))
    print(len(rows), 'people')


main()
