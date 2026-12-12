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
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_edits  # noqa: E402  (Brennan's colour marks and drawn changes, day-21 review on)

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
# Brennan 2026-12-04 13:30 (with the Black/White "Friendly Characters - Overworld Entities" sheet, ripped by Barubary -
# 9_More_from_Brennan): "look at the second picture finding this old man, use his sprite with the changed colors":
# the bald old man (block at 544,160) for Mauville's five old men and Quinty Plump, each with his outfit tinted; the old
# man lying down (his body turned 90 degrees, head upright); the sitting boy (the youngster through Brennan's
# make_bw_sitting_boy.py); the Mystery Event deliveryman (the Black/White deliveryman, block at 608,544); the Union Room
# attendant (the Black/White Pokemon Center counter lady, block at 288,544 - Claude's pick, asked on the review);
# Leaf (his sheet, 11_From_Brennan_day14/leaf_bw_style.png). Teachy TV host and the FRLG deliveryman: asked first.
BWF = Image.open(P('graphics/prism/sources/sheets/9_More_from_Brennan/bw_friendly_characters_overworld_entities_barubary.png')).convert('RGBA')
LD14 = 'graphics/prism/sources/sheets/11_From_Brennan_day14/'
RMXP['Leaf'] = LD14 + 'leaf_bw_style.png'
BW_OLD_MAN = (544, 160)
# 2-column blocks: rows north (stand, step), south (stand, step), west (stand, step), west (second step); 3-column blocks
# (stand, step, step): rows north, south, west, east
BWF2 = {'UnionRoomAttendant': (288, 544)}
BWF3 = {'MysteryEventDeliveryman': (608, 544)}
# "Mauville's Bard - Old Man (Bald tint his outfit red/orange)" etc.: jacket -> the first colour, vest and trousers -> the second
OLD_TINT = {'Bard': ('red', 'orange'), 'Hipster': ('teal', 'purple'), 'Trader': ('tan', 'brown'),
            'Storyteller': ('blue', 'indigo'), 'Giddy': ('yellow', 'green'), 'QuintyPlump': ('green', 'grey')}
SHADES = {  # mid, light, dark
    'red': ((184, 56, 48), (232, 112, 96), (112, 32, 32)), 'orange': ((224, 120, 40), (248, 184, 104), (144, 72, 24)),
    'teal': ((40, 152, 152), (104, 208, 200), (24, 88, 96)), 'purple': ((136, 72, 176), (192, 136, 224), (80, 40, 112)),
    'tan': ((200, 168, 112), (232, 208, 160), (136, 104, 64)), 'brown': ((136, 88, 48), (184, 136, 88), (88, 56, 32)),
    'blue': ((56, 96, 200), (120, 160, 240), (32, 56, 128)), 'indigo': ((72, 56, 152), (128, 112, 208), (40, 32, 96)),
    'yellow': ((224, 192, 48), (248, 232, 128), (152, 120, 24)), 'green': ((72, 152, 64), (136, 208, 112), (40, 96, 40)),
    'grey': ((136, 136, 136), (192, 192, 192), (80, 80, 80)),
    'pink': ((224, 120, 168), (248, 176, 208), (160, 72, 112)), 'black': ((56, 56, 64), (88, 88, 104), (32, 32, 40))}
OM_SKIN = {(247, 207, 182), (207, 150, 111)}
OM_JACKET, OM_DARK, OM_VEST, OM_VEST_LIGHT, OM_TROUSERS = (109, 101, 43), (73, 48, 40), (163, 111, 49), (211, 172, 114), (141, 49, 50)
SPECIAL = {'OldManLyingDown', 'SittingBoy'}


def bwf_cell(bx, by, dx, dy, mirror=False):
    key = BWF.getpixel((bx, by))[:3]
    c = BWF.crop((bx + dx, by + dy, bx + dx + 32, by + dy + 32))
    px = c.load()
    for j in range(32):
        for i in range(32):
            if px[i, j][3] < 128 or px[i, j][:3] == key:
                px[i, j] = (0, 0, 0, 0)
    return c.transpose(Image.FLIP_LEFT_RIGHT) if mirror else c


def bwf2_frames(bx, by):
    g = lambda dx, dy, m=False: bwf_cell(bx, by, dx, dy, m)
    return [g(0, 32), g(0, 0), g(0, 64), g(32, 32), g(32, 32, True), g(32, 0), g(32, 0, True), g(32, 64), g(0, 96)]


def bwf3_frames(bx, by):
    g = lambda col, row: bwf_cell(bx, by, col * 32, row * 32)
    N, S, W = 0, 1, 2
    return [g(0, S), g(0, N), g(0, W), g(1, S), g(2, S), g(1, N), g(2, N), g(1, W), g(2, W)]


def comps(pts):
    pts, out = set(pts), []
    while pts:
        st = [pts.pop()]; c = set(st)
        while st:
            x, y = st.pop()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    q = (x + dx, y + dy)
                    if q in pts:
                        pts.discard(q); c.add(q); st.append(q)
        out.append(c)
    return out


def old_man_head(f):
    """the old man's head: his bald head and face (the skin piece at the top), the beard and eyebrows on it, the
    mouth - so a tint leaves his face alone"""
    px = f.load()
    col = lambda x, y: px[x, y][:3] if px[x, y][3] else None
    skin = [(x, y) for y in range(32) for x in range(32) if col(x, y) in OM_SKIN]
    head = min(comps(skin), key=lambda c: min(y for _, y in c))
    near = lambda c: any((x + dx, y + dy) in head for x, y in c for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    mask = set(head)
    for c in comps([(x, y) for y in range(32) for x in range(32) if col(x, y) in (OM_VEST, OM_VEST_LIGHT)]):
        if near(c):
            mask |= c                      # beard, eyebrows
    for c in comps([(x, y) for y in range(32) for x in range(32) if col(x, y) == OM_JACKET]):
        if len(c) <= 3 and near(c):
            mask |= c                      # eyebrows
    for x, y in [(x, y) for y in range(32) for x in range(32) if col(x, y) == OM_DARK]:
        if near({(x, y)}):
            mask.add((x, y))               # mouth
    return mask


def tint_old_man(frames, a, b):
    A, B = SHADES[a], SHADES[b]
    to = {OM_JACKET: A[0], OM_DARK: A[2], OM_VEST: B[0], OM_VEST_LIGHT: B[1], OM_TROUSERS: B[2]}
    out = []
    for f in frames:
        f = f.copy(); head = old_man_head(f); px = f.load()
        for y in range(32):
            for x in range(32):
                p = px[x, y]
                if p[3] and p[:3] in to and (x, y) not in head:
                    px[x, y] = to[p[:3]] + (255,)
        out.append(f)
    return out


def lying_old_man():
    """Day-16 note: "head is not turned and body is facing wrong way just take his whole sprite and turn it 90 degrees to
    the right": the front frame turned 90 degrees clockwise (head to the right, where the game's own sprite has it),
    centred and on the frame's bottom row like the game's own"""
    f = bwf2_frames(*BW_OLD_MAN)[0].rotate(-90)
    f = f.crop(f.getbbox())
    out = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    out.paste(f, ((32 - f.width) // 2, 32 - f.height), f)
    return [out] * 9


def sitting_boy():
    """Day-16 notes on the sitting boy: "use your before sprite for this." / "sprite looks bad use your sprite you had." and
    a red box on the Black-White youngster's standing frames: "use this one" - his standing frames, as they are
    (Brennan's make_bw_sitting_boy.py is kept in tools/prism, not used)"""
    # Brennan 2026-12-07 (day-22 gallery): "no hat, blonde hair, red shirt" - a boy without a cap (DiegoWT NPC07, the
    # Kanto boy's base), standing frames as before; hair and shirt coloured in tools/prism/people_edits.py
    yf = rmxp_frames(DW + 'NPC07.png')
    s, n, w = yf[0], yf[1], yf[2]
    return [s, n, w, s, s, n, n, w, w]


PEOPLE += list(OLD_TINT) + ['OldManLyingDown', 'SittingBoy'] + list(BWF2) + list(BWF3) + ['Leaf']
# Brennan 2026-12-04 14:02, "Teachy TV Host": ecto's sheet (signed "ecto") - a 2x "32-bit" set (4 columns x 2 rows of 64x64
# over a grey checkerboard: south stand, step, stand, step; north the same) and a 16-colour copy. The 2x set halved;
# the checkerboard taken off by a fill from each cell's edge (her grey shirt keeps its pixels); the drop shadow too.
# The sheet has no side frames: facing west shows her front until there is a side view.
TVHOST = LD14 + 'teachy_tv_host_ecto.png'


def tvhost_frames():
    sh = Image.open(P(TVHOST)).convert('RGBA')

    def cell(col, row):
        c = sh.crop((96 + col * 64, row * 64, 160 + col * 64, 64 + row * 64)).resize((32, 32), Image.NEAREST)
        px = c.load()
        bg = lambda q: px[q][3] < 255 or px[q][:3] in ((128, 128, 128), (191, 191, 191))
        st = [(x, y) for x in range(32) for y in (0, 31)] + [(x, y) for y in range(32) for x in (0, 31)]
        st = [q for q in st if bg(q)]
        seen = set(st)
        while st:
            x, y = st.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= q[0] < 32 and 0 <= q[1] < 32 and q not in seen and bg(q):
                    seen.add(q); st.append(q)
        for q in seen:
            px[q] = (0, 0, 0, 0)
        out = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        bb = c.getbbox()
        out.paste(c.crop(bb), (bb[0], 32 - (bb[3] - bb[1])))       # feet on the frame's bottom row
        return out
    S, N = 0, 1
    return [cell(0, S), cell(0, N), cell(0, S), cell(1, S), cell(3, S), cell(1, N), cell(3, N), cell(1, S), cell(3, S)]


PEOPLE += ['TeachyTVHost']

# Brennan 2026-12-04 14:34 (with the day-16 answers: question 1 "C", question 2 "A"; notes on the lying man, the sitting
# boy). LD16 = his pictures that afternoon.
LD16 = 'graphics/prism/sources/sheets/12_From_Brennan_day16/'
HGSS = Image.open(P(LD16 + 'hgss_trainers_overworld_dragoon.png')).convert('RGBA')   # TSR, ripped by Dragoon
# "Teachy tv Host" (his first picture = this HGSS block, same colours): in place of ecto's (which had no side view)
HGSS_AT = {'TeachyTVHost': (287, 256)}
# Trainer Tower man: "PWT / Black Tower Receptionist (Male) from the B2W2 Overworld Entities sheet (blue/black peaked
# cap and uniform, complete with all 4 directions)" - the blue peaked-cap uniform block (layout A, front frame here)
M['TrainerTowerDude'] = (672, 864)
# day-16 question 1 "C": the Kanto (FRLG) deliveryman takes the Clerk's look (the Black 2/White 2 clerk)
M['MGDeliveryman'] = M['Clerk']
# day-16 question 2 "A": the counter lady for Teala, the Cable Club receptionist and the Union Room receptionist too
BWF2.update({'Teala': (288, 544), 'CableClubReceptionist': (288, 544), 'UnionRoomReceptionist': (288, 544)})
# "third photo is Rival May": luckygirl88's sheet, cleaned by tools/prism/jpeg_sheets.py may(); her graphics also have
# running frames (9-17) - the sheet has none, so she runs with her walking frames
MAY_STRIP = LD16 + 'clean/RivalMayNormal.png'
# "4th picture - team aqua female": aveontrainer's "Aqua Grunt F" - a 1x RPG Maker sheet (4x4 cells of 32x48, rows S,
# W, E, N; columns stand/step/stand/step) whose person is 38 px tall, half again as tall as the Aqua man (24 px).
# Brennan found aveontrainer's Winona/Tate (40-42 px) "way too big", so each cell is shrunk to 28 px tall with
# nearest-pixel sampling (no blending - the eyes stay sharp; the day-12 blend blurred Tate and Liza's eyes)
AQUA_F = LD16 + 'aqua_grunt_f_aveontrainer.png'
AQUA_F_H = 28


def hgss_frames(bx, by):
    """HGSS overworld blocks (Dragoon's rip): 3x4 cells of 32x32 in the DS's own order - (col, row): south stand (2,1),
    steps (2,2) (2,3); north stand (0,0), steps (2,0) (1,3); west stand (0,2), steps (0,1) (0,3); east (col 1) unused.
    Stand frames: the narrowest legs of each direction's three (worked out on the Teachy TV host's block)."""
    key = HGSS.getpixel((bx, by))[:3]
    # the block's right edge: where its background colour stops along its top row (most blocks are 96 wide; a few
    # in the rip are 94, so the third column's last pixels would belong to the next block)
    right = next((x for x in range(bx + 60, min(bx + 96, HGSS.width)) if HGSS.getpixel((x, by + 1))[:3] != key),
                 min(bx + 96, HGSS.width))

    def g(c, r):
        f = HGSS.crop((bx + c * 32, by + r * 32, bx + c * 32 + 32, by + r * 32 + 32))
        px = f.load()
        for j in range(32):
            for i in range(32):
                if px[i, j][:3] == key or (bx + c * 32 + i) >= right:
                    px[i, j] = (0, 0, 0, 0)
        return f
    return [g(2, 1), g(0, 0), g(0, 2), g(2, 2), g(2, 3), g(2, 0), g(1, 3), g(0, 1), g(0, 3)]


def aqua_f_frames():
    sh = Image.open(P(AQUA_F)).convert('RGBA')

    def cell(row, col):
        c = sh.crop((col * 32, row * 48, col * 32 + 32, row * 48 + 48))
        c = seamcut(c.crop(c.getbbox()), *AQUA_F_CUT)
        f = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
        f.paste(c, ((32 - c.width) // 2, 32 - c.height), c)
        return f
    S, W, N = 0, 1, 3
    return [cell(S, 0), cell(N, 0), cell(W, 0), cell(S, 1), cell(S, 3), cell(N, 1), cell(N, 3), cell(W, 1), cell(W, 3)]


PEOPLE += ['TrainerTowerDude', 'MGDeliveryman', 'Teala', 'CableClubReceptionist', 'UnionRoomReceptionist',
           'RivalMayNormal', 'AquaMemberF']

# Brennan 2026-12-04 15:04 (day-17 answer 1 "A"; notes on the Aqua woman and May; "Mom - use 1st picture / rival mom -
# 2nd picture / sidney - 3rd picture / phoebe - 4th picture"; recipes for the Game Boy kid, tubers, contest judge).
LD17 = 'graphics/prism/sources/sheets/13_From_Brennan_day17/'
# 2x RPG Maker sheets (4x4 cells of 64x64, rows S, W, E, N; columns stand/step/stand/step), artists not named
RMXP['Mom'] = LD17 + 'mom_sheet.png'
RMXP['RivalMom'] = LD17 + 'rival_mom_sheet.png'
RMXP['Sidney'] = LD17 + 'sidney_sheet.png'
SHADOW = {'Sidney': (28, 36, 38)}   # his sheet draws a shadow under him in its own colour (only there): taken off
# The rival's mom has no sprite of her own: in both Littleroot houses she is OBJ_EVENT_GFX_WOMAN_4, the same sprite as
# 20 other women around Hoenn. So her sheet swaps Woman 4 only in those two houses (the rows with a map come first).
OWNER = {'RivalMom': 'Woman4'}
ONLY_IN = {'RivalMom': ('MAP_LITTLEROOT_TOWN_BRENDANS_HOUSE_1F', 'MAP_LITTLEROOT_TOWN_MAYS_HOUSE_1F')}
# Phoebe: jpeg_sheets.py phoebe(); the recipes: tools/prism/recipes.py
STRIP9.update({n: LD17 + 'clean/%s.png' % n for n in ('Phoebe', 'GameboyKid', 'TuberM', 'TuberF', 'ContestJudge', 'Scott')})
TUBER_ALSO = {'TuberFFrlg': 'TuberF', 'TuberMLand': 'TuberM', 'TuberMWater': 'TuberM', 'TuberMSwimming': 'TuberM'}
# day-17 answer 1 "A": the Link receptionist gets the counter lady like the other receptionists
BWF2['LinkReceptionist'] = (288, 544)
# day-17 note on May (box on her room): "find a way to make this look better so shes not coming through the top of the
# screen" - the game's own May is 20 px tall, this one 27; standing against the back wall of her room she reached above
# it into the black. 6 whole rows out (3 in the bandana/hair, 3 in the lower body - the rows most like the row above,
# as for Tate and Liza): 21 px standing (5 rows still reached 2 px above the wall).
MAY_CUT = (3, 3)
# day-17 notes on the Aqua woman: "bad sprite." / "this looks bad try making this better" - the nearest-pixel shrink
# broke her outlines. Now whole rows and columns come out instead (9 rows, 6 columns, each time the one most like its
# neighbour), so every line stays 1 pixel and unbroken: 29 px tall.
AQUA_F_CUT = (9, 6)


def rowcut_n(f, n_top, n_bottom):
    """take n_top rows out of the top 40% of the person and n_bottom out of 55-90%, each the row most like the row
    above it; rows move down so the feet stay on the bottom"""
    for band, n in ((0, n_top), (1, n_bottom)):
        for _ in range(n):
            px = f.load()
            bb = f.getbbox()
            top, h = bb[1], bb[3] - bb[1]
            a, b = (top + 1, top + h * 40 // 100) if band == 0 else (top + h * 55 // 100, top + h * 90 // 100)
            y0 = min(range(a, b), key=lambda y: (sum(1 for x in range(32) if px[x, y] != px[x, y - 1]), y))
            g = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
            gp = g.load()
            for i, y in enumerate(y for y in range(32) if y != y0):
                for x in range(32):
                    gp[x, i + 1] = px[x, y]
            f = g
    return f


def seamcut(img, nrows, ncols):
    """take whole rows, then whole columns, out of a picture: each time the one with the fewest pixels different from
    its neighbour (inside the person)"""
    import numpy as np
    a = np.array(img)
    for axis, n in ((0, nrows), (1, ncols)):
        for _ in range(n):
            nz = np.where((a[..., 3] > 0).any(axis=1 if axis == 0 else 0))[0]
            best = None
            for i in range(nz[0] + 1, nz[-1] + 1):
                d = ((a[i] != a[i - 1]) if axis == 0 else (a[:, i] != a[:, i - 1])).any(-1).sum()
                if best is None or d < best[0]:
                    best = (d, i)
            a = np.delete(a, best[1], axis=axis)
    return Image.fromarray(a, 'RGBA')


PEOPLE += ['Mom', 'RivalMom', 'Sidney', 'Phoebe', 'GameboyKid', 'TuberM', 'TuberF', 'ContestJudge', 'Scott',
           'LinkReceptionist'] + list(TUBER_ALSO)
# Brennan 2026-12-04 15:42 (day-18 marks: the remade Aqua woman "looks worse"; then a new sheet - "use for team aqua
# overworld sprite if this one is better"): yes - his sheet (2x, JPEG-compressed; jpeg_sheets.py aqua_f2()) is drawn
# at the Aqua man's size and needs no shrinking. aveontrainer's (and aqua_f_frames) no longer used.
STRIP9['AquaMemberF'] = 'graphics/prism/sources/sheets/14_From_Brennan_day18/clean/AquaMemberF.png'
# day-18 marks on May: "she looks to scrunched down" and, on her room, "dont like": the 6 rows go back in (full height,
# as on day 17) until Brennan picks how to handle the back wall (asked on the day-19 review)
MAY_CUT = (0, 0)
# Brennan 2026-12-04 15:42 / 15:43: Drake, Glacia and the Battle Frontier Brains from his recipes (tools/prism/recipes.py)
STRIP9.update({n: LD17 + 'clean/%s.png' % n for n in ('Drake', 'Glacia', 'Noland', 'Greta', 'Tucker', 'Lucy', 'Spenser',
                                                    'Brandon', 'Anabel')})
PEOPLE += ['Drake', 'Glacia', 'Noland', 'Greta', 'Tucker', 'Lucy', 'Spenser', 'Brandon', 'Anabel']

# Brennan 2026-12-04 18:54: the bug catcher recipe (tools/prism/recipes.py bug_catcher) for both bug catchers; "use the
# pictures above for Blue trainer or anyone for kanto" - the HGSS trainers sheet (Dragoon) again, his Blue picture (the
# same block, 4x), Lyra's and Ethan's HGSS sheets (Dazz; asked what they are for). Blocks matched by the sheet's own
# order: row 3 ends with the Elite Four (Will, Koga, Bruno, Karen), row 4 is Lance and the Kanto gym leaders (Lt. Surge,
# Sabrina, Misty, Erika, Janine, Brock, Blaine) and Blue; exact edges found by each block's background (96x128 each).
STRIP9['BugCatcher'] = LD17 + 'clean/BugCatcher.png'
STRIP9['BugCatcherFrlg'] = LD17 + 'clean/BugCatcher.png'
HGSS_AT.update({'Blue': (861, 512), 'LtSurge': (191, 512), 'Sabrina': (287, 512), 'Misty': (383, 512),
                'Erika': (479, 512), 'Janine': (575, 512), 'Blaine': (765, 512), 'Koga': (671, 384), 'Bruno': (765, 384)})
PEOPLE += ['BugCatcher', 'BugCatcherFrlg', 'Blue', 'LtSurge', 'Sabrina', 'Misty', 'Erika', 'Janine', 'Blaine', 'Koga',
           'Bruno']
# Brennan 2026-12-06 (day-20 review): question 1 "C" - "only daisy is in this list, ill send the other 3" with a red box
# on the HGSS index, row 6 column 9: "this is daisy"; question 2: "Lyra and Ethan are the protagonist for
# Heartgold/soulsilver for costumes in outfit case." (asked how on the day-21 review); marks: the Kanto beauties in
# Celadon Gym "wrong sprite needs different girl sprite." -> DiegoWT trBeauty (the Black/White Beauty; the Hoenn beauty
# keeps the B2W2 lady - asked); the Kanto picnicker "needs to be girl with green clothing" -> recipes.py picnicker_frlg;
# the gym guide "needs to be guy with blue and white shirt with glasses black hair" -> DiegoWT trScientist_M (black hair,
# glasses, white shirt with a blue tie); bug catcher "remove the wooden paddle, everything else is good" (recipes.py);
# Spenser "leave as before sprite." (recipes.py: the day-19 staff again).
HGSS_AT['Daisy'] = (861, 768)
RMXP['BeautyFrlg'] = DW + 'trBeauty.png'
RMXP['GymGuy'] = DW + 'trScientist_M.png'
STRIP9['PicnickerFrlg'] = LD17 + 'clean/PicnickerFrlg.png'
PEOPLE += ['Daisy']
# the cycling triathletes ride with sAnimTable_AcroBike in the game; as people they only ride about, so their new frames
# (a walk cycle on the bike, no wheelies) take the standard table, which plays the same frames for riding about
ANIMS_STANDARD = {'CyclingTriathleteM': 'sAnimTable_AcroBike', 'CyclingTriathleteF': 'sAnimTable_AcroBike',
                  'QuintyPlump': 'sAnimTable_QuintyPlump'}   # Quinty Plump's own table: his 7 frames in another order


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


HEAD_HB = {}                                          # body head heights where head_height() stops early (glasses)


def head_swapped(body, heads, hb=None):
    """another person's head (heads: their S, N, W stand frames) on these frames: the old head (every pixel above its
    chin) taken off, the new one's chin on the old chin and its centre on the old head's centre, frame by frame (so it
    bobs with the body); tools/prism/players_bw.py's way for the players"""
    import players_bw as PB
    hb = hb or PB.head_height(body[0])
    hh = {d: PB.head_height(heads[i]) for i, d in enumerate('SNW')}
    hh = {d: hh['S'] for d in 'SNW'}
    out = []
    for i, f in enumerate(body):
        d = 'SNWSSNNWW'[i % 9]
        g = f.copy()
        px = g.load()
        top = g.getbbox()[1]
        neck = top + hb
        xs = [x for y in range(top, neck) for x in range(32) if px[x, y][3]]
        ox0, ox1 = min(xs), max(xs)
        for y in range(0, neck):
            for x in range(32):
                px[x, y] = (0, 0, 0, 0)
        hf = heads['SNW'.index(d)]
        hp = hf.load()
        ht = hf.getbbox()[1]
        n = hh[d]
        hxs = [x for y in range(ht, ht + n) for x in range(32) if hp[x, y][3]]
        hx0, hx1 = min(hxs), max(hxs)
        dx = (ox1 - hx1) if d == 'W' else int(round((ox0 + ox1) / 2.0 - (hx0 + hx1) / 2.0))
        dy = neck - (ht + n)
        for y in range(ht, ht + n):
            for x in range(32):
                if hp[x, y][3] and 0 <= x + dx < 32 and 0 <= y + dy < 32:
                    px[x + dx, y + dy] = hp[x, y]
        out.append(g)
    return out


# day 23: Swimmer (land) "fix cap, use old sprite for reference." - the Black-White swimmer's own head (white swim cap and
# goggles, like today's) on the land body; Biker "needs to be only mohawk not back hair" - the bald roughneck's head on
# the motorcyclist (his long hair was the "back hair"), the pink mohawk drawn on it (people_edits.py)
HEAD_SWAP = {'Biker': DW + 'trRoughneck.png'}


def swimmer_cap(body):
    """Swimmer (land), day 24: "body is cut off and too short" / "sprite is wrong, needs to be taller as his body is cut
    off." (day 23 put the water swimmer's head, which is only cap and goggles, on the neck) - now the land swimmer keeps
    his own face and body; only his bowl of hair is taken off and the Black-White swimmer's white cap and goggles go on,
    the goggles on his eyes"""
    import people_edits as PE
    caps = rmxp_frames(DW + 'trSwimmer_M.png')[:3]
    hair = {(0x80, 0x50, 0x38), (0x60, 0x30, 0x28), (0xb8, 0x70, 0x50)}
    eS = PE.eye_row(body[0])
    off = eS - body[0].getbbox()[1]
    out = []
    for i, f in enumerate(body):
        d = 'SNWSSNNWW'[i % 9]
        g = f.copy()
        px = g.load()
        top = g.getbbox()[1]
        e = (PE.eye_row(g) if d != 'N' else None) or (top + off)
        # the bowl: every hair pixel, and above the eyes every outline pixel too (from behind, the hair below the cap
        # is the back of his neck)
        for y in range(0, e + 4):
            for x in range(32):
                c = px[x, y]
                if d == 'N' and y >= e - 1 and c[3] and c[:3] in hair:
                    px[x, y] = ((0xf8, 0xd0, 0xb8) if c[:3] != (0x60, 0x30, 0x28) else (0xd8, 0x98, 0x70)) + (255,)
                elif c[3] and (c[:3] in hair or (y < e - 1 and c[:3] == (0, 0, 0))):
                    px[x, y] = (0, 0, 0, 0)
        cf = caps['SNW'.index(d)]
        cp = cf.load()
        ct = cf.getbbox()[1]
        gr = next((y for y in range(ct + 6, 32) if any(cp[x, y][3] and cp[x, y][:3] == (0x70, 0x78, 0x90)
                                                        for x in range(32))), ct + 10)
        cxs = [x for y in range(ct, gr + 1) for x in range(32) if cp[x, y][3]]
        fxs = [x for x in range(32) if px[x, e][3]]
        dx = int(round((min(fxs) + max(fxs)) / 2.0 - (min(cxs) + max(cxs)) / 2.0)) if fxs else 0
        dy = e - gr - 2                                # the goggles on his forehead, his eyes showing (like today's)
        for y in range(ct, gr + 1):
            for x in range(32):
                if cp[x, y][3] and 0 <= x + dx < 32 and 0 <= y + dy < 32:
                    px[x + dx, y + dy] = cp[x, y]
        # outline again round the face where the hair was beside it
        src = g.copy().load()
        for y in range(0, 32):
            for x in range(32):
                if src[x, y][3]:
                    continue
                if any(0 <= x + a < 32 and 0 <= y + b < 32 and src[x + a, y + b][3] and src[x + a, y + b][:3] != (0, 0, 0)
                       for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = (0, 0, 0, 255)
        out.append(g)
    return out


# Brennan 2026-12-11 12:25: "nurse joy is too tall" - B2W2's nurse (31 rows with her hair loops; most people 25, the Lass
# 26) has rows taken out (top, lower body). 13:45, on 31 -> 27: "She still looks the same height wise." - now 24
# (Kanto's nurse the same way)
NURSE_CUT = {'Nurse': (4, 4), 'NurseFrlg': (3, 3)}


def frames(name):
    if name in NURSE_CUT:
        return [rowcut_n(f, *NURSE_CUT[name]) if f.getbbox() else f for f in frames_base(name)]
    if name == 'SwimmerMLand':
        return swimmer_cap(frames_base(name))
    if name in HEAD_SWAP:
        body = frames_base(name)
        return head_swapped(body, rmxp_frames(HEAD_SWAP[name])[:3], HEAD_HB.get(name))
    return frames_base(name)


def clean_lines(fr):
    """a few HGSS blocks' walking frames pick up a line of the next block's border along their bottom row (a run of
    one colour across the frame): that row is cleared"""
    for f in fr:
        px = f.load()
        w, h = f.size
        for y in (h - 1, h - 2):
            row = [px[x, y] for x in range(w) if px[x, y][3]]
            if len(row) >= 12 and len({p[:3] for p in row}) <= 2 and all(p[:3] != (0, 0, 0) for p in row):
                for x in range(w):
                    px[x, y] = (0, 0, 0, 0)
    return fr


def frames_base(name):
    if name in HGSS_AT:
        return clean_lines(frames_base2(name))
    return frames_base2(name)


def frames_base2(name):
    if name in BRAWL3X4:
        return brawl3x4_frames(BRAWL3X4[name])
    if name in PLAYERS:
        return [f.copy() for f in PLAYERS[name]]
    if name in HGSS_AT:
        return hgss_frames(*HGSS_AT[name])
    if name in TUBER_ALSO:
        return frames(TUBER_ALSO[name])
    if name == 'RivalMayNormal':
        sh = Image.open(P(MAY_STRIP)).convert('RGBA')
        walk = [rowcut_n(sh.crop((32 * i, 0, 32 * i + 32, 32)), *MAY_CUT) for i in range(9)]
        return walk + walk
    if name in SHADOW:
        out = []
        for f in rmxp_frames(RMXP[name]):
            px = f.load()
            for y in range(32):
                for x in range(32):
                    if px[x, y][3] and px[x, y][:3] == SHADOW[name]:
                        px[x, y] = (0, 0, 0, 0)
            g = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
            bb = f.getbbox()
            g.paste(f.crop(bb), (bb[0], 32 - (bb[3] - bb[1])))   # feet back on the bottom row
            out.append(g)
        return out
    if name == 'OldManLyingDown':
        return lying_old_man()
    if name == 'SittingBoy':
        return sitting_boy()
    if name in OLD_TINT:
        return tint_old_man(bwf2_frames(*BW_OLD_MAN), *OLD_TINT[name])
    if name in BWF2:
        return bwf2_frames(*BWF2[name])
    if name in BWF3:
        return bwf3_frames(*BWF3[name])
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


# Brennan 2026-12-06 19:28 (day-21 review, the gallery of everyone): "wrong sprite" marks get new bases (picked to look
# like today's sprite; shown on the day-22 review), "leave as emerald sprite" (Tucker, Greta, Spenser, Noland, Lucy,
# Brandon) and "get rid of this sprite" (Quinty Plump) go back to today's sprites; question 3 "A": the Kanto Game Boy
# kid uses the Hoenn one. The colour marks and drawn changes are in tools/prism/people_edits.py.
_SOURCES = ('HGSS_AT', 'TUBER_ALSO', 'SHADOW', 'OLD_TINT', 'BWF2', 'BWF3', 'WALK_RUN', 'SHRINK', 'RMXP1X', 'CELLS1X',
            'GRID35', 'STRIP9', 'GRID1X', 'RMXP', 'M')


def rebase(name, kind, value):
    for d in _SOURCES:
        globals().get(d, {}).pop(name, None)
    globals()[kind][name] = value


for _n, _f in {'Man5': 'NPC41_2', 'ReporterM': 'NPC37',
               'ReporterF': 'NPC45', 'MartEmployee': 'trDepotAgent', 'RooftopSaleWoman': 'trWaitress', 'Teala': 'NPC43',
               'TrainerTowerDude': 'trJanitor', 'WorkerM': 'NPC07', 'WorkerF': 'NPC44', 'Woman1Frlg': 'trSchoolKid_F',
               'SwimmerMLand': 'NPC05', 'SwimmerFLand': 'NPC45', 'Sidney': 'trBenga', 'Chef': 'trWaiter'}.items():
    rebase(_n, 'RMXP', DW + _f + '.png')
# Brennan 2026-12-11 (Project Prism - Change 1): the Poke Maniac used Cheren's sprite (DiegoWT trRival01) - "Use this
# picture for poke maniac": his sheet, made see-through by tools/prism/maniac_sheet.py (drawn 2x, cells 16x24 at 1x)
# ... 2026-12-11 17:27 (Change 3 answer 1 "D"): "this sprite was only meant for Pokemaniac do not change anyone else
# other than the pokemaniacs to this sprite" - Emerald's Maniac and FireRed's Poke Maniac sprites are shared with Bug
# Maniacs, Collectors, Burglars and townspeople, so the costume is a person of its own (PokeManiac, PokeManiacKanto,
# OWN_COPY below) that only Poke Maniac trainers get (src/event_object_movement.c Prism_TrainerGfx); the shared sprites
# themselves stay Emerald's/FireRed's until each person has a sprite he has checked.
for _n in ('PokeManiac', 'PokeManiacKanto'):
    rebase(_n, 'RMXP', 'graphics/prism/sources/sheets/18_From_Brennan_day58/poke_maniac_ow.png')
rebase('MGDeliveryman', 'M', (320, 864, 'look-alike', 'B2W2 man in a green cap and uniform'))
TUBER_ALSO['GBAKid'] = 'GameboyKid'
DROP = {'QuintyPlump', 'Tucker', 'Greta', 'Spenser', 'Noland', 'Lucy', 'Brandon'}
PEOPLE = [n for n in PEOPLE if n not in DROP] + ['GBAKid']

# Brennan 2026-12-11 16:39 (Project Prism - Change 2, answer 2 "C"): only the Poke Maniacs wear his Poke Maniac picture;
# the Bug Maniacs and Collectors, who share Emerald's Maniac sprite, get their own - brawlzilla's "Bug Maniac Overworld
# Sprites Revamped" and "DPPt Collector Overworld Sprites Revamped" (DeviantArt), the sheets he attached. They are not
# people of their own in Emerald: src/event_object_movement.c gives those trainers Prism's own graphics ids
# (PRISM_GFX_BUG_MANIAC / PRISM_GFX_COLLECTOR), keyed here on sPrismOwn_<name> (a copy of the Maniac's info), with the
# Maniac's palette and animations.
BRAWL3X4 = {'BugManiac': 'graphics/prism/sources/sheets/18_From_Brennan_day58/bug_maniac_brawlzilla.png',
            'Collector': 'graphics/prism/sources/sheets/18_From_Brennan_day58/collector_brawlzilla.png'}
OWN_COPY = set(BRAWL3X4) | {'PokeManiac', 'PokeManiacKanto'}
OWNER.update({n: 'Maniac' for n in BRAWL3X4})
OWNER.update({'PokeManiac': 'Maniac', 'PokeManiacKanto': 'PokeManiacFrlg'})
PEOPLE = [n for n in PEOPLE if n not in ('Maniac', 'PokeManiacFrlg')] + list(BRAWL3X4) + ['PokeManiac', 'PokeManiacKanto']

# Brennan 2026-12-11 19:29 (Project Prism - Change 4: 1-12 "A", 13-24 and 25-28 "B": "19, needs to be different sprite",
# "28, needs to be different sprite"): the townspeople who share the Maniac / FireRed Poke Maniac sprite each get the
# Black-White sprite he checked (docs/qa/prism_change4_proposals.txt), DiegoWT OW PACK sheets. TOWNSFOLK: Prism person ->
# (sheet, the shared sprite it stands in for); TOWNSFOLK_AT: who, by map and event script (their place in map.json);
# the Burglars by trainer class (src/event_object_movement.c). 19 and 28 wait for his pick (today's sprite meanwhile).
TOWNSFOLK = {
    'TownBackersM': ('trBackers_M', 'Maniac'), 'TownPokeFanM2': ('trPokeFan_M_2', 'Maniac'),
    'TownBackpackerM': ('trBackpacker_M', 'Maniac'), 'TownNpc13': ('NPC13', 'Maniac'), 'TownNpc23': ('NPC23', 'Maniac'),
    'TownBackersM2': ('trBackers_M_2', 'Maniac'), 'TownNpc31': ('NPC31', 'Maniac'), 'TownNpc18': ('NPC18', 'Maniac'),
    'TownInfielder': ('trInfielder', 'Maniac'), 'TownNpc15': ('NPC15', 'Maniac'), 'TownDancer': ('trDancer', 'Maniac'),
    'TownHiker': ('trHiker', 'Maniac'), 'TownBreederM': ('trBreeder_M', 'Maniac'), 'TownPilot': ('trPilot', 'Maniac'),
    'TownNpc11': ('NPC11', 'Maniac'), 'TownVeteranM': ('trVeteran_M', 'Maniac'), 'TownRangerM': ('trRanger_M', 'Maniac'),
    'TownWorker': ('trWorker', 'Maniac'), 'TownHarlequin': ('trHarlequin', 'Maniac'), 'TownHoopster': ('trHoopster', 'Maniac'),
    'TownNpc38': ('NPC38', 'Maniac'), 'TownGentleman': ('trGentleman', 'Maniac'), 'TownDoctor': ('trDoctor', 'Maniac'),
    'TownBurglar': ('NPC01', 'PokeManiacFrlg'), 'TownArtist': ('trArtist', 'PokeManiacFrlg'),
    'TownDoctorKanto': ('trDoctor', 'PokeManiacFrlg'),
    # Brennan 2026-12-11 19:54 (Project Prism - Change 5, question 2 "A"): number 28, Two Island's Super Nerd
    'TownScientistM': ('trScientist_M', 'PokeManiacFrlg'),
    # Brennan 2026-12-11 20:09 (Project Prism - Change 6, question 1 "A"): number 19, Route 116's glasses man - the
    # Black/White man in a blue shirt from Barubary's Black/White sheet (BWF block 288,160; set after the loop below)
    'TownBlueShirtMan': (None, 'Maniac'),
}
TOWNSFOLK_AT = [   # (number on the Change 4 page, map folder, event script, Prism person)
    (1, 'BattleFrontier_BattleDomeLobby', 'BattleFrontier_BattleDomeLobby_EventScript_Maniac', 'TownBackersM'),
    (2, 'BattleFrontier_BattlePalaceLobby', 'BattleFrontier_BattlePalaceLobby_EventScript_Maniac', 'TownPokeFanM2'),
    (3, 'BattleFrontier_Lounge2', 'BattleFrontier_Lounge2_EventScript_FrontierManiac', 'TownBackpackerM'),
    (4, 'BattleFrontier_Lounge2', 'BattleFrontier_Lounge2_EventScript_Maniac1', 'TownNpc13'),
    (5, 'BattleFrontier_Lounge2', 'BattleFrontier_Lounge2_EventScript_Maniac2', 'TownNpc23'),
    (6, 'BattleFrontier_Lounge2', 'BattleFrontier_Lounge2_EventScript_Maniac3', 'TownBackersM2'),
    (7, 'BattleFrontier_OutsideEast', 'BattleFrontier_OutsideEast_EventScript_Maniac1', 'TownNpc31'),
    (8, 'BattleFrontier_OutsideEast', 'BattleFrontier_OutsideEast_EventScript_Maniac2', 'TownNpc18'),
    (9, 'BattleFrontier_OutsideWest', 'BattleFrontier_OutsideWest_EventScript_Maniac1', 'TownInfielder'),
    (10, 'BattleFrontier_OutsideWest', 'BattleFrontier_OutsideWest_EventScript_Maniac2', 'TownNpc15'),
    (11, 'DewfordTown_Hall', 'DewfordTown_Hall_EventScript_SludgeBombMan', 'TownDancer'),
    (12, 'FortreeCity_House3', 'FortreeCity_House3_EventScript_Maniac', 'TownHiker'),
    (13, 'LilycoveCity_ContestHall', 'LilycoveCity_ContestHall_EventScript_SmartContestant3', 'TownBreederM'),
    (14, 'LilycoveCity_PokemonCenter_1F', 'LilycoveCity_PokemonCenter_1F_EventScript_Maniac', 'TownPilot'),
    (15, 'MauvilleCity', 'MauvilleCity_EventScript_Maniac', 'TownNpc11'),
    (16, 'MauvilleCity_GameCorner', 'MauvilleCity_GameCorner_EventScript_Maniac', 'TownVeteranM'),
    (17, 'OldaleTown', 'OldaleTown_EventScript_FootprintsMan', 'TownRangerM'),
    (18, 'Route114_FossilManiacsTunnel', 'Route114_FossilManiacsTunnel_EventScript_FossilManiac', 'TownWorker'),
    (19, 'Route116', 'Route116_EventScript_GlassesMan', 'TownBlueShirtMan'),
    (20, 'SSTidalRooms', 'SSTidalRooms_EventScript_SnatchGiver', 'TownHarlequin'),
    (21, 'SlateportCity', 'SlateportCity_EventScript_Maniac', 'TownHoopster'),
    (22, 'SlateportCity_OceanicMuseum_1F', 'SlateportCity_OceanicMuseum_1F_EventScript_MuseumPatron2', 'TownNpc38'),
    (23, 'SootopolisCity', 'SootopolisCity_EventScript_Maniac', 'TownGentleman'),
    (24, 'SootopolisCity_House5', 'SootopolisCity_House5_EventScript_Maniac', 'TownDoctor'),
    (26, 'CeladonCity_Condominiums_3F_Frlg', 'CeladonCity_Condominiums_3F_EventScript_GraphicArtist', 'TownArtist'),
    (27, 'CinnabarIsland_PokemonLab_ResearchRoom_Frlg', 'CinnabarIsland_PokemonLab_ResearchRoom_EventScript_MetronomeTutor', 'TownDoctorKanto'),
    (28, 'TwoIsland_Frlg', 'TwoIsland_EventScript_SuperNerd', 'TownScientistM'),
]
DW_PACK = 'graphics/prism/sources/sheets/1_DiegoWT_OW_PACK_v2/OW PACK/'
for _n, (_sheet, _shares) in TOWNSFOLK.items():
    if _sheet:
        rebase(_n, 'RMXP', DW_PACK + _sheet + '.png')
    OWNER[_n] = _shares
rebase('TownBlueShirtMan', 'BWF2', (288, 160))
# ... 2026-12-11 20:14 (Project Prism - Change 7): "make him a little shorter then hes good" - 29 px tall, the other
# townsmen 24-26: 2 rows out of his head and 2 out of his legs (25 px, as Mauville's and Oldale's men)
NURSE_CUT['TownBlueShirtMan'] = (2, 2)
OWN_COPY |= set(TOWNSFOLK)
PEOPLE += list(TOWNSFOLK)
PRISM_GFX_TOWN_FIRST = 0xD10   # (include/platform/prism_bw.h: 0xD00..0xDFF are Prism's)


def townsfolk_header():
    """src/data/object_events/prism_townsfolk.h: each Prism person's graphics id and the Emerald/FireRed sprite it
    stands in for, and who gets it (map, place in map.json)"""
    names = sorted(TOWNSFOLK)
    ids = {n: PRISM_GFX_TOWN_FIRST + i for i, n in enumerate(names)}
    h = ['// Project Prism (Brennan 2026-12-11 19:29, Project Prism - Change 4): townspeople who share the Maniac / FireRed',
         '// Poke Maniac sprite, each with the Black-White sprite he checked. Made by tools/prism/people_ow.py - do not edit.',
         '// Included by src/event_object_movement.c after prism_people_gfx.h. PC build only.', '']
    h += ['#define PRISM_GFX_%s 0x%X' % (re.sub(r'(?<!^)(?=[A-Z0-9][a-z])', '_', n).upper(), ids[n]) for n in names]
    h += ['', 'static const struct { u16 id, shares; struct ObjectEventGraphicsInfo *copy; } sPrismOwnTown[] = {']
    h += ['    {0x%X, OBJ_EVENT_GFX_%s, &sPrismOwn_%s},' % (ids[n], 'MANIAC' if TOWNSFOLK[n][1] == 'Maniac' else 'POKE_MANIAC_FRLG', n)
          for n in names]
    h += ['};', '', 'static const struct { u16 map; s16 x, y; u16 id; } sPrismTownsfolkAt[] = {']
    for num, folder, script, who in TOWNSFOLK_AT:
        m = json.load(open(P('data/maps', folder, 'map.json')))
        objs = [o for o in m['object_events'] if o.get('script') == script]
        assert len(objs) == 1, (folder, script)
        h.append('    {%s, %d, %d, 0x%X}, // %d %s' % (m['id'], objs[0]['x'], objs[0]['y'], ids[who], num, who))
    h += ['};', '']
    open(P('src/data/object_events/prism_townsfolk.h'), 'w').write('\n'.join(h))
    return ids



def brawl3x4_frames(path):
    """brawlzilla's sheets: 3x4 cells of 32x32 at 1x, see-through, frames mixed - facing down: stand (row 1, col 2),
    steps (2,2) (3,2); up: stand (0,0), steps (0,2) (3,1); left: stand (2,0), steps (1,0) (3,0) (the right-facing cells
    (0,1) (1,1) (2,1) are these mirrored; the game mirrors left for right)"""
    sh = Image.open(P(path)).convert('RGBA')
    g = lambda r, c: sh.crop((c * 32, r * 32, c * 32 + 32, r * 32 + 32))
    return [g(1, 2), g(0, 0), g(2, 0), g(2, 2), g(3, 2), g(0, 2), g(3, 1), g(1, 0), g(3, 0)]


# Brennan 2026-12-07 19:36 (day-22 review, his red boxes on the gallery again). New bases where a note asks for another
# person ("needs to be a girl/guy, use the original sprite for reference", "no hat", "remove briefcase", "should be old
# lady with apron on") and for the people he now asks to be made ("make sprite referencing old sprite": Tucker, Greta,
# Spenser, Noland, Lucy, Brandon, Ruby/Sapphire Brendan and May, Prof. Oak, Mr. Fuji, Celio, Agatha, Bill, the Kanto mom).
# Each base is the DiegoWT/HGSS person most like today's sprite; colours and drawn parts in tools/prism/people_edits.py.
for _n, _f in {'Girl2': 'NPC14', 'Boy3': 'NPC12', 'Cook': 'trWaiter', 'LinkReceptionist': 'trLady',
               'CableClubReceptionist': 'trLady', 'UnionRoomAttendant': 'trLady', 'UnionRoomReceptionist': 'trLady',
               'MartEmployee': 'NPC03', 'RooftopSaleWoman': 'NPC03', 'ContestJudge': 'NPC04', 'TuberF': 'trTwins',
               'TuberM': 'NPC09', 'Man4': 'trClerk_M1', 'ReporterM': 'trClerk_M0', 'Sidney': 'trRoughneck',
               'Blaine': 'trRoughneck_2', 'Spenser': 'NPC02', 'Tucker': 'trBlackBelt', 'Greta': 'trSmasher',
               'Noland': 'trArtist', 'Lucy': 'trBattleGirl', 'Brandon': 'NPC25', 'ProfOak': 'trDoctor', 'MrFuji': 'NPC11',
               'Celio': 'NPC40', 'Agatha': 'trSocialite', 'Scott': 'NPC21'}.items():
    rebase(_n, 'RMXP', DW + _f + '.png')
rebase('Bill', 'HGSS_AT', (96, 768))
rebase('MomFrlg', 'RMXP', LD17 + 'mom_sheet.png')
rebase('RubySapphireBrendan', 'RMXP', WALK_RUN['RivalBrendanNormal'][0])
rebase('RubySapphireMay', 'STRIP9', MAY_STRIP)
# Mauville's old men: "needs red spiked hair with some balding in the middle, use sprite for reference, red shirt brown
# pants" (and blue / green / pink-blue / yellow "red/yellow shirt red pants"); the two unused ones: "use same sprite for
# these 2 as you did for the storyteller, make left one have grey hair, grey shirt brown pants; right one have black
# hair blue shirt, black pants". (shirt = his jacket, pants = his vest and trousers; spiky hair in people_edits.py)
OLD_TINT.update({'Hipster': ('red', 'brown'), 'Bard': ('blue', 'brown'), 'Trader': ('green', 'brown'),
                 'Storyteller': ('pink', 'blue'), 'Giddy': ('yellow', 'red'), 'UnusedMauvilleOldMan1': ('grey', 'brown'),
                 'UnusedMauvilleOldMan2': ('blue', 'black')})
PEOPLE += [n for n in ('Tucker', 'Greta', 'Spenser', 'Noland', 'Lucy', 'Brandon', 'RubySapphireBrendan',
                       'RubySapphireMay', 'ProfOak', 'MrFuji', 'Celio', 'Agatha', 'Bill', 'MomFrlg',
                       'UnusedMauvilleOldMan1', 'UnusedMauvilleOldMan2') if n not in PEOPLE]   # (Quinty Plump stays
#                                                                                                          today's)

# --- day 23: Brennan 2026-12-07 20:58, his red boxes on the day-23 review ("overlook review thoroughly and fix what needs
# to be fixed before sending me a new one") - new bases where he asked for another person:
#   Boy 1 "needs to be guy" (the bowl-cut NPC05 read as a girl) -> NPC23, a boy with short hair;
#   Woman 1 "needs to be old lady" -> the HGSS old woman (hair kept brown, his day-21 note);
#   Kanto Rocker "needs to be a guy" (trGuitarist is a girl) -> trRival03, a spiky-haired young man (blonde, day 22);
#   Brock "needs new sprite, get rid of the sprite and create a new one" / "use another sprite to replace this one for a
#   better one" -> HGSS Brock (Dragoon's rip);
#   Rocket grunt "make sprite taller like al other black/white sprites" (the small FRLG-size strip) -> the HGSS Rocket
#   grunt, full Black-White height.
rebase('Boy1', 'RMXP', DW + 'NPC23.png')
rebase('Woman1', 'HGSS_AT', (96, 256))
rebase('Rocker', 'RMXP', DW + 'trRival03.png')
rebase('Brock', 'HGSS_AT', (671, 512))
rebase('RocketM', 'HGSS_AT', (96, 640))
# --- day 24: Brennan 2026-12-08 17:01, his red boxes on the day-24 review ("overlook the review"):
#   Boy 1 still "needs to be guy" (NPC23's round hair read as a girl) -> NPC22, a boy with short parted hair;
#   Mr. Fuji "needs to be old man" -> HGSS's bald old man with the white hair ring and moustache (0,256);
#   Captain "needs white beard." -> HGSS's sea captain, white beard and moustache (191,768);
#   Prof. Oak "fix hair, fix sprite doesnt look right, use old for reference." -> HGSS's Prof. Oak (383,384): his own
#   swept-up hair, lab coat (hair made dirty blonde in people_edits.py, his day-23 note).
rebase('Boy1', 'RMXP', DW + 'NPC22.png')
# Brennan 2026-12-08 21:10 (day-29 review), Noland: "research into this sprite, it still looks wrong and not good." -
# researched (Pokemon Wiki: a puffy crimson cap, short spiky brown hair, a long white sleeveless coat worn open over a
# black sleeveless top, black trousers, red shoes, grey gloves): the B2W2 scientist's long white coat for his body and
# the Pokemon Breeder boy's puffy red cap and brown hair for his head (head_swapped); colours in people_edits.py
rebase('Noland', 'RMXP', DW + 'trScientist_M.png')
HEAD_SWAP['Noland'] = DW + 'trBreeder_M.png'
HEAD_HB['Noland'] = 16                                # (the scientist's glasses stop head_height at his eyes)
# Brennan 2026-12-08 21:37 (day-30 review): Woman 4 "try finding a better sprite for this woman to better fit the
# original sprite"; Anabel, Tucker, Greta, Lucy, Brandon "show me a better sprite that looks more like what the character
# looks like, research the internet for the best comparison". Researched (Bulbapedia / Pokemon Wiki, and the Emerald
# battle pictures in graphics/trainers/front_pics): Anabel short messy lilac hair, light jacket, purple trousers; Tucker
# long pink hair with two thick locks sticking up, gold tiara, purple V-neck vest, white trousers, purple boots; Greta a
# short blonde bob, dark jacket with red trim, blue trousers, sneakers; Lucy very long black hair with red streaks, purple
# crop top, black trousers; Brandon a grown man with brown hair in green fatigues with a black belt and brown boots.
# Then (21:44) Brennan sent the Emerald art of all seven (sheets/16_From_Brennan_day30/frontier_brains_art.png): "use for
# reference when creating the sprites for all the frontier brains except for spencer and roland" (Spenser, Noland).
# New bases, the person whose shape is closest to that art (colours and drawn parts in people_edits.py):
rebase('Woman4', 'HGSS_AT', (575, 128))              # HGSS woman: wavy hair to the shoulders like hers, a dress
rebase('Anabel', 'RMXP', DW + 'trSchoolKid_M.png')    # short messy hair, boyish shirt and trousers
rebase('Tucker', 'RMXP', DW + 'trGymLeader08_2.png')  # Iris: two thick spiky locks sticking up, gold ornaments
rebase('Greta', 'RMXP', DW + 'trLass.png')            # a short bob
rebase('Lucy', 'HGSS_AT', (861, 384))                 # HGSS Karen: very long hair down her back (not used elsewhere)
rebase('Brandon', 'RMXP', DW + 'trGymLeader03.png')   # a grown man with full brown hair and green clothes
rebase('MrFuji', 'HGSS_AT', (0, 256))
rebase('Captain', 'HGSS_AT', (191, 768))
rebase('ProfOak', 'HGSS_AT', (383, 384))
# the players, every motion ("create all these based on other sprites, with these motions" over the pink "Player - not
# changed yet" tiles): made by tools/prism/players_bw.py (each one's own Black-White head on Ethan's or Lyra's body for
# that motion, the head following the body frame by frame); frames in the game's own picture-table order, so their own
# animations play. (The player's own sprite in the Outfit Case's Brendan / May / Red / Leaf comes from the same frames:
# src/data/object_events/prism_ow_gfx.h.) Filled in main().
PLAYERS = {}
PLAYER_NAMES = ['BrendanNormal', 'BrendanMachBike', 'BrendanAcroBike', 'BrendanSurfing', 'BrendanFieldMove',
                'BrendanUnderwater', 'BrendanFishing', 'BrendanWatering', 'BrendanDecorating',
                'MayNormal', 'MayMachBike', 'MayAcroBike', 'MaySurfing', 'MayFieldMove', 'MayUnderwater', 'MayFishing',
                'MayWatering', 'MayDecorating', 'RivalBrendanMachBike', 'RivalBrendanAcroBike', 'RivalBrendanSurfing',
                'RivalBrendanFieldMove', 'RivalMayMachBike', 'RivalMayAcroBike', 'RivalMaySurfing', 'RivalMayFieldMove',
                'LinkBrendan', 'LinkMay', 'RedNormal', 'RedBike', 'RedSurf', 'RedFieldMove', 'RedFish', 'RedVSSeeker',
                'RedVSSeekerBike', 'GreenNormal', 'GreenBike', 'GreenSurf', 'GreenFieldMove', 'GreenFish',
                'GreenVSSeeker', 'GreenVSSeekerBike']
BIG |= {'BrendanFishing', 'MayFishing', 'RedFish', 'GreenFish'}
PEOPLE += [n for n in PLAYER_NAMES if n not in PEOPLE]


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
    import players_bw
    PLAYERS.update({k: v for k, v in players_bw.people(REPO).items() if k in PLAYER_NAMES or k == 'RivalMayNormal'})
    for name in PEOPLE:
        pal_path, anims = cat.get(OWNER.get(name, name), ('', ''))
        want = 'sAnimTable_Nurse' if name.startswith('Nurse') else ANIMS_STANDARD[name] if name in ANIMS_STANDARD else \
            'sAnimTable_BrendanMayNormal' if name in WALK_RUN or name == 'RivalMayNormal' else 'sAnimTable_Standard'
        if name in PLAYER_NAMES:                                  # the players keep their own animations
            want = anims
        if anims != want or not pal_path.endswith('.pal'):
            print('SKIP', name, anims, pal_path)
            continue
        f = people_edits.apply(name, frames(name))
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
        # (the build's converted copy, build/assets/...png_mwidth_..4bpp, is not remade by Makefile.pc: after
        # tools/pc/hicolor.py has written this picture's pixels, run tools/prism/people_assets.py - see its notes)
        lst.append('graphics/prism/ow/people/%s.png graphics/prism/ow/game/people/%s.png %s' % (name, name, pal_path))
        hdr.append('static const u32 sPrismPeoplePic_%s[] = INCGFX_U32("graphics/prism/ow/game/people/%s.png", ".4bpp", '
                   '"-mwidth %d -mheight %d");' % (name, name, fs // 8, fs // 8))
        hdr.append('static const struct SpriteFrameImage sPrismPeopleTable_%s[] = {overworld_ascending_frames(sPrismPeoplePic_%s, %d, %d)};'
                   % (name, name, fs // 8, fs // 8))
        rows.append(name)
        print(name, len(f), 'frames,', len(set(p[:3] for p in strip.getdata() if p[3])), 'colours, palette', pal_path)
    hdr += ['', 'struct PrismPeopleSet', '{', '    const struct ObjectEventGraphicsInfo *own;',
            '    const struct SpriteFrameImage *images;', '    const union AnimCmd *const *anims; // NULL: the person\'s own',
            '    bool8 big; // 64x64 frames (taller sheets drawn at their own size)',
            '    u16 map0, map1; // only on these maps (0xFFFF: everywhere)', '};', '',
            '// people Emerald has no sprite of their own for (OWN_COPY): a copy of the person whose sprite they share, filled',
            '// by src/event_object_movement.c (PrismOwnCopy) before it is looked up',
            ] + ['static struct ObjectEventGraphicsInfo sPrismOwn_%s;' % n for n in sorted(OWN_COPY)] + [
            '', 'static const struct PrismPeopleSet sPrismPeople[] = {']
    rows.sort(key=lambda n: n not in ONLY_IN)   # map-only rows first: they win over the same sprite's everywhere row
    hdr += ['    {&%s, sPrismPeopleTable_%s, %s, %s, %s, %s},' % (
        ('sPrismOwn_' + n) if n in OWN_COPY else ('gObjectEventGraphicsInfo_' + OWNER.get(n, n)), n, 'sAnimTable_Standard' if n in ANIMS_STANDARD else 'NULL', 'TRUE' if n in BIG else 'FALSE',
        ONLY_IN[n][0] if n in ONLY_IN else '0xFFFF', ONLY_IN[n][1] if n in ONLY_IN else '0xFFFF') for n in rows]
    hdr += ['};', '', '// the person\'s own graphics info with the Black 2/White 2 frames (32x32), made once',
            'static struct ObjectEventGraphicsInfo sPrismPeopleInfo[ARRAY_COUNT(sPrismPeople)];',
            'static bool8 sPrismPeopleReady[ARRAY_COUNT(sPrismPeople)];', '',
            'static const struct ObjectEventGraphicsInfo *Prism_PeopleGfxInfo(const struct ObjectEventGraphicsInfo *own)',
            '{', '    extern bool32 Prism_OwOn(void);', '    if (own == NULL || !Prism_OwOn())', '        return NULL;',
            '    for (u32 i = 0; i < ARRAY_COUNT(sPrismPeople); i++)', '    {', '        if (sPrismPeople[i].own != own)',
            '            continue;',
            '        if (sPrismPeople[i].map0 != 0xFFFF)', '        {',
            '            u16 here = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;',
            '            if (here != sPrismPeople[i].map0 && here != sPrismPeople[i].map1)', '                continue;', '        }', '        if (!sPrismPeopleReady[i])', '        {',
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
    print(len(townsfolk_header()), 'townsfolk sprites')
    print('next: python3 tools/pc/hicolor.py graphics/hicolor/list.txt graphics/prism/ow/hicolor_list.txt '
          'graphics/prism/ow/people/hicolor_list.txt, then python3 -I tools/prism/people_assets.py ., then touch '
          'src/event_object_movement.c')


if __name__ == '__main__':
    main()
