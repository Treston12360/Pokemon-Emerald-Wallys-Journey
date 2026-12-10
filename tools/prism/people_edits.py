"""Project Prism: Brennan's marks on the people, as colour changes and small drawn changes (tools/prism/people_ow.py
calls apply() on every person's 9 frames: S, N, W, S step 1, S step 2, N step 1, N step 2, W step 1, W step 2).

Brennan 2026-12-06 19:28 (day-21 review, the gallery of every Hoenn and Kanto person, red boxes with notes). Each
entry below quotes his note. Colour changes keep each part's light and shade: the part's colours (its main colour
first) become the target colour made lighter or darker by the same amount (or, where a list of targets is given,
colour by colour). Regions: 'head' (the top 62% of the person, but not the face: the skin columns of each row are
left alone), 'hair' (the top 75%, face included: Brennan 2026-12-07 "all sprites have one line of miscolored hair" -
'head' skipped the band of hair level with the ears; the face is now only the skin in the middle half of each row, so the
ears no longer count), 'top' (the top 62%, face included), 'body' (below 62%), 'chest' (62-80%), 'legs' (the bottom
22%), 'left' (the left half: the lying man's body, not his head), 'back' (frames from behind, down to 88%: a hair
shade that is also the face's outline colour), 'all'.
"""
import os
import sys

from PIL import Image

hexc = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
SKIN = {hexc(h) for h in ('f8d0b8', 'd89870', 'd8a078', 'd09870', 'f0c0b0', 'd09078', 'e0a890', 'f7cfb6', 'f8d0c8',
                          'e8b898', 'e0b080', 'c08068', 'e8b080', 'f8b0b8', 'cf966f', 'e3b38f', 'f0c0b0', 'd09078',
                          'f0cbba', 'c6957e', 'ffd8bf', 'e3ab82', 'f5d0ba', 'e8b080', 'f0b888', 'd8a870')}
BLUE, RED, GREEN, PURPLE, YELLOW = '#5080D0', '#D84838', '#50A040', '#8858B8', '#E8C030'
PINK, BLACKH, BROWN, TAN, LBROWN, BLONDE = '#E888B0', '#383840', '#7A4A28', '#C8A070', '#A87848', '#E8C050'
WHITE3 = ['#C8C8D8', '#F0F0F8', '#8888A0']           # main, light, dark


def lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def table(src, target):
    src = [hexc(c) for c in src]
    if isinstance(target, list):
        return {c: hexc(t) for c, t in zip(src, target)}
    t = hexc(target)
    ref = max(1.0, lum(src[0]))
    return {c: tuple(max(0, min(255, round(v * lum(c) / ref))) for v in t) for c in src}


def person(f):
    bb = f.getbbox()
    if bb is None:
        return None
    return bb, bb[1] + (bb[3] - bb[1]) * 62 // 100


def recolour(frames, rules):
    for fi, f in enumerate(frames):
        pb = person(f)
        if pb is None:
            continue
        bb, split = pb
        px = f.load()
        src = f.copy().load()
        h = bb[3] - bb[1]
        face = {}
        for y in range(bb[1], split):
            row = [x for x in range(32) if src[x, y][3]]
            if not row:
                continue
            a, b = row[0] + (row[-1] - row[0]) // 4, row[-1] - (row[-1] - row[0]) // 4   # the middle half of the row:
            xs = [x for x in range(a, b + 1) if src[x, y][3] and src[x, y][:3] in SKIN]   # face, not the ears
            if xs:
                face[y] = (xs[0], xs[-1])
        for y in range(32):
            for x in range(32):
                p = src[x, y]
                if not p[3]:
                    continue
                zone = {'all': True, 'head': y < split, 'body': y >= split, 'top': y < split,
                        'hair': y < bb[1] + h * 75 // 100, 'legs': y >= bb[1] + h * 78 // 100,
                        'chest': split <= y < bb[1] + h * 80 // 100, 'left': x < (bb[0] + bb[2]) // 2,
                        'back': fi in (1, 5, 6) and y < bb[1] + h * 88 // 100}
                zone['low'] = y >= bb[1] + h * 85 // 100
                for region, tab in rules:
                    if p[:3] in tab and (zone[region] if isinstance(region, str) else region(x, y, fi, bb)):
                        if region == 'head' and y in face and face[y][0] <= x <= face[y][1]:
                            continue
                        px[x, y] = tab[p[:3]] + (255,)
                        break
    return frames


def R(region, src, target):
    return (region, table(src, target))


# --- colour marks (name: rules) ---------------------------------------------------------------------------------
COLOURS = {
    'FatMan': [R('all', ['f89828', 'c86808'], BLUE)],                                      # "blue shirt"
    'RichBoy': [R('body', ['b8b8d8', 'e8e8f8', '808090'], GREEN)],                         # "green shirt"
    'Boy3': [R('body', ['d06038', '904838'], PURPLE)],                                     # "purple shirt"
    'Girl3': [R('body', ['7098b0', 'a8c8d8', '385870'], YELLOW),                           # "yellow shirt, red dress"
              R('body', ['d85060', 'f890a8'], RED)],
    'Woman1': [R('hair', ['e0b850', 'f8e8b0', '988050'], BROWN)],                          # "brown hair"
    'PokefanF': [R('body', ['e880a0', 'a05878'], RED),                                     # "red shirt, yellow dress"
                 R('all', ['c07008', 'e8b048', '785810'], YELLOW)],
    'LittleGirl': [R('hair', ['705030', 'c88848', 'a06838', '886040', '403028'], '#5A2E20'),  # "red dress, brown hair"
                   R('body', ['709850', 'c0d858', '485838'], RED)],
    'LittleBoy': [R('hair', ['705030', 'c88848', 'a06838', '886040', '403028'],
                    ['#383840', '#606070', '#505058', '#454550', '#202028']),   # "black hair, white shirt"
                  R('body', ['982820', 'c84840', '501818'], WHITE3)],
    'Twin': [R('body', ['c0d858', '929b59'], ['#F0D040', '#C0A020']),                      # "yellow dress, red bow"
             R('hair', ['f88898', 'c06070'], ['#E84848', '#B02828'])],
    'PsychicM': [R('hair', ['405050', '586b6e', '243737'], PURPLE),                        # "purple hair, blue shirt"
                 R('body', ['b8b8d8', 'e8e8f8', '808090'], BLUE)],
    'Picnicker': [R('all', ['d04068', 'e85880', 'b03060'], GREEN)],                        # "green hat, green clothing"
    'OldWoman': [R('all', ['a04890', '683860'], GREEN)],                                   # "green clothing"
    'OldMan': [R('body', ['705828', 'a07840', '784830'], PURPLE)],                         # "purple shirt"
    'PokefanM': [R('all', ['5898b0', '487098'], RED)],                                     # "red shirt"
    'Man2': [R('hair', ['887038', 'b09050', '59512d', '484018'], '#7A3828')],              # "dark red/brown hair"
    'ExpertM': [R('head', ['907840', 'b8a050', '604810'], ['#D8D8E0', '#F8F8F8', '#A0A0B0']),  # "blue shirt with white
                R('body', ['907840', 'b8a050', '604810'], BLUE)],                          # facial hair"
    'Woman2': [R('body', ['b8b8d8', 'e8e8f8', '606878'], GREEN)],                          # "green dress"
    'Man3': [R('body', ['e0a850', 'e0d070', 'a08008'], RED)],                              # "red clothing"
    'Youngster': [R('hair', ['b83048', 'e05048', '602838'], BLUE),                         # "blue hair, white clothing"
                  R('all', ['308018', '40a020', '205810'], WHITE3)],
    'Hiker': [R('hair', ['a08030', 'c0a048', '686030', '504028'], PINK),                   # "pink hat, blue shirt"
              R('body', ['a08030', 'c0a048', '686030'], BLUE)],
    'RunningTriathleteM': [R('all', ['807840', 'b09848', '585040'], BLACKH)],             # "black hair"
    'Fisherman': [R('hair', ['d6bd8c', '9c8c5a', '6b6331'], RED),                          # "red hat, red clothing"
                  R('all', ['387058', '50a078', '284030'], RED)],
    'SchoolKidM': [R('all', ['a07850', 'd0a070', '604840', '605030', '383028'], BLACKH)],  # "black hair"
    'RubySapphireLittleBoy': [R('hair', ['886040', 'c08850', '584038'], BLUE)],            # "needs blue hair"
    'Glacia': [R('all', ['3058b8', '1e3880'], ['#C83838', '#902020'])],                    # "red dress"
    'Scott': [R('hair', ['282830', '181820', '404048'], TAN)],      # "change his hair color to tan instead of black."
    # "it looks to much like ash, try changing hair color to light brown and black sleeves on his arms"
    'Red': [R('hair', ['292929', '201f20', '353535', '37373b'], LBROWN),
            R('body', ['f8d0b8', 'd09870', 'c3865e'], ['#484850', '#303038', '#282830'])],
    'YoungsterFrlg': [R('hair', ['b83048', 'e05048', '602838'], YELLOW),                   # "make hat yellow, purple shirt"
                      R('all', ['308018', '40a020', '205810'], PURPLE)],
    'LassFrlg': [R('body', ['d0c8d8', 'f8f8f8', '685868', 'a890b8'], PURPLE)],             # "purple dress instead of white"
    'LittleGirlFrlg': [R('body', ['709850', 'c0d858', '485838'], BLUE),                    # "make shirt blue, hair pink"
                       R('hair', ['705030', 'c88848', 'a06838', '886040', '403028'], PINK)],
    'Boy': [R('hair', ['784040', '583010', '906048'], BLONDE),                             # "blonde hair, green clothing"
            R('body', ['42608e', '5878a8', '304870', 'a8a8d8'], GREEN)],
    'FatManFrlg': [R('all', ['f89828', 'c86808'], ['#F0F0F8', '#C8C8D8'])],                # "white shirt"
    'Woman2Frlg': [R('body', ['b8b8d8', 'e8e8f8', '606878', 'd098e0', 'a078c8', '785890'], RED)],  # "red dress"
    'BaldingMan': [R('all', ['f8e070', 'e0b818'], ['#505060', '#383840']),                # "black hair, white shirt"
                   R('body', ['704878', '483848'], ['#F0F0F8', '#B8B8C8'])],
    'CooltrainerF': [R('all', ['58b0d0', '70c0e0', '4088a0'], PURPLE)],                    # "purple hair"
    'CooltrainerM': [R('all', ['58b0d0', '70c0e0', '4088a0'], PURPLE)],                    # "purple hair"
    'TuberMLand': [R('all', ['f8d030', 'c8a020'], ['#B070D8', '#7848A8'])],                # "purple tube"
    'TuberMWater': [R('all', ['f8d030', 'c8a020'], ['#B070D8', '#7848A8'])],               # "purple tube"
    'TuberFFrlg': [R('all', ['f878a8', 'c85880', 'b05870'], ['#F8D030', '#C8A020', '#A88010'])],  # "yellow tube"
    'Clerk': [R('body', ['505050', '383838', '282828'], RED)],                             # "make red shirt"
    # day-21 marks on the day-20 fixes
    'BeautyFrlg': [R('hair', ['5878c0', '405088'], ['#F0D878', '#C8A848']),   # "take the band off her head, pink/blue
                   R('body', ['303038', '181828', '383858'], ['#E080A8', '#A04870', '#C06890'])],  # dress"
    'GymGuy': [R('body', ['b8b8d8', 'e8e8f8', '9898a0', '808090'], BLUE),                 # "blue clothes with red tie in
               R('body', ['5878a8', '304870'], ['#D83838', '#A02020'])],                   # middle"
    'BugCatcher': [R('body', ['488840', '325e2c', '23411f'], BLUE)],                       # "blue shirt"
    'BugCatcherFrlg': [R('body', ['488840', '325e2c', '23411f'], PURPLE)],                 # "purple shirt"
    # new bases for the "wrong sprite" marks, coloured like today's sprites
    'Man5': [R('all', ['a8d46d', '80a34d'], ['#DCD276', '#A5915C']),                       # "this should be a man"
             R('body', ['484850', '303038', '5078c8', '505888'], ['#C83838', '#902828', '#E85050', '#B03030'])],
    'Teala': [R('back', ['784040'], ['#3048A0']),          # day 22: "not all hair is blue" (her hair's darkest shade,
              R('all', ['f08088', 'f8b0b8', 'c84858', 'f8d0c8'], ['#5878D0', '#88A8E8', '#3850A0', '#A8C0F0']),
              R('body', ['b8b8d8', 'e8e8f8', '808090'], ['#E888B0', '#F8C8D8', '#B05878'])],
    'MartEmployee': [R('body', ['609858', '406048', '204840'], BLUE)],
    'RooftopSaleWoman': [R('all', ['f89828', 'c86808', '985008'], ['#78A0E0', '#4870C0', '#304890'])],
    'ReporterF': [R('hair', ['685040', '403030'], ['#404048', '#282830']),
                  R('body', ['a8c8d8', '7098b0', '385870'], ['#F0A8C8', '#D07098', '#904868'])],
    'Maniac': [R('hair', ['404868', '607088', '485878'], ['#303038', '#505060', '#404048'])],
    'PokeManiacFrlg': [R('hair', ['404868', '607088', '485878'], ['#303038', '#505060', '#404048'])],
    'TrainerTowerDude': [R('body', ['73a58c', 'bddebd', '217363', '3a5a6b'], TAN)],
    'WorkerM': [R('body', ['42608e', '5878a8', '304870', 'a8a8d8'], '#8A6038'),
                R('hair', ['583010', '906048', '784040'], ['#C8A040', '#E8C860', '#987028'])],      # day 22: "blonde hair"           # "brown hair no hat, brown
    'WorkerF': [R('body', ['b8b8d8', 'e8e8f8', '686870', '404048'], GREEN)],               # clothing" / "blond hair no
    'Woman1Frlg': [R('body', ['5878e8', '80a0f0', '404078'], '#E07898')],                  # hat, green clothing"
    # "try making a male/female sprite black slate into a swimmer": plain people in swimwear
    'SwimmerMLand': [R('body', ['588870', '305860', '284860', '183028'], ['#F8D0B8', '#D89870', '#B87850', '#784040']),
                     R('body', ['b0b0d0', '4870a0'], ['#3858A8', '#283878'])],
    'SwimmerFLand': [R('hair', ['685040', '403030'], ['#D05030', '#902818']),
                     R('body', ['a8c8d8', '7098b0', '385870'], ['#F890A8', '#E85878', '#A83050'])],
    'Sidney': [R('all', ['e7824d', 'a14c2b', '703020'], ['#E04830', '#A82818', '#701810']),   # red hair, black clothes
               R('body', ['686860', '504f48', '3a3a29'], ['#404048', '#303038', '#202028'])],
    'ReporterM': [R('hair', ['607088', '404868'], ['#505060', '#303038']),
                  R('body', ['403050', '403850', '504840', '787040'], ['#803050', '#702848', '#602040', '#A04868'])],
}


# --- drawn changes ------------------------------------------------------------------------------------------------
def head_box(f):
    bb, split = person(f)
    px = f.load()
    xs = [x for y in range(bb[1], split) for x in range(32) if px[x, y][3]]
    return bb[1], split, min(xs), max(xs)


def bald_stripe(frames, skin='#E0A890', shade='#D09078', hair=('b0b0a8', '909080', 'd0c8d8', '707068', 'e8e8f8')):
    """Man1: "needs bald down middle of hair" - a bald stripe from the front of his head over the top to the back"""
    hair = {hexc(h) for h in hair}
    for i, f in enumerate(frames):
        d = (0, 1, 2, 0, 0, 1, 1, 2, 2)[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        cx = (x0 + x1 + 1) // 2
        if d == 2:                                           # west: along the top, front half to the back
            cols, rows = range(x0 + 2, x1 - 1), range(top + 1, top + 3)
        else:
            cols, rows = range(cx - 2, cx + 2), range(top + 1, top + (6 if d == 0 else 9))
        for y in rows:
            for x in cols:
                if px[x, y][3] and px[x, y][:3] in hair:
                    edge = x in (cols[0], cols[-1]) or y == rows[-1]
                    px[x, y] = hexc(shade if edge else skin) + (255,)
    return frames


def white_ring(frames, white='#E8E8F0', grey='#B0B0C0'):
    """OldMan2: "needs white hair around the back and sides of head." - the bald old man with a ring of white hair:
    the outer two skin columns on each side of his head (front), the lower half of the back of his head (back), and
    the back half of his head below the top (side)"""
    for i, f in enumerate(frames):
        d = (0, 1, 2, 0, 0, 1, 1, 2, 2)[i]
        top, split, x0, x1 = head_box(f)
        h = split - top
        px = f.load()
        src = f.copy().load()
        for y in range(top + h * 30 // 100, top + h * 78 // 100):
            xs = [x for x in range(32) if src[x, y][3] and src[x, y][:3] in SKIN]
            if not xs:
                continue
            if d == 0:
                pick = [x for x in xs if x <= xs[0] + 1 or x >= xs[-1] - 1]
            elif d == 1:
                pick = xs if y >= top + h * 40 // 100 else [x for x in xs if x <= xs[0] + 1 or x >= xs[-1] - 1]
            else:
                mid = (xs[0] + xs[-1]) // 2
                pick = [x for x in xs if x >= mid + 1]
            for x in pick:
                edge = x in (xs[0], xs[-1])
                px[x, y] = hexc(grey if edge else white) + (255,)
    return frames


def camera(frames):
    """Cameraman: "add him holding up a camera" - a dark camera at his face (front) and in front of it (side); his
    back hides it"""
    body, dark, lens, glint = hexc('#303038'), hexc('#18181c'), hexc('#5878A8'), hexc('#C8D8F0')
    for i, f in enumerate(frames):
        d = (0, 1, 2, 0, 0, 1, 1, 2, 2)[i]
        if d == 1:
            continue
        top, split, x0, x1 = head_box(f)
        px = f.load()
        rows = [y for y in range(top, split) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in SKIN) >= 3]
        eye = (rows[0] + 2) if rows else top + (split - top) * 55 // 100
        if d == 0:
            cx = (x0 + x1 + 1) // 2
            for y in range(eye - 2, eye + 3):
                for x in range(cx - 3, cx + 3):
                    edge = y in (eye - 2, eye + 2) or x in (cx - 3, cx + 2)
                    px[x, y] = (dark if edge else body) + (255,)
            for (x, y), c in {(cx - 1, eye): lens, (cx, eye): lens, (cx - 1, eye - 1): lens, (cx, eye - 1): glint}.items():
                px[x, y] = c + (255,)
        else:
            x0 = min(x for x in range(32) if px[x, eye][3])     # the front of his face on the eye row
            for y in range(eye - 2, eye + 2):
                for x in range(x0 - 3, x0 + 2):
                    edge = y in (eye - 2, eye + 1) or x in (x0 - 3, x0 + 1)
                    px[x, y] = (dark if edge else body) + (255,)
            px[x0 - 3, eye - 1] = lens + (255,)
            px[x0 - 3, eye] = lens + (255,)
    return frames


def _b2w2_cell(fx, fy, dx, dy):
    repo = sys.argv[1]
    ent = Image.open(os.path.join(repo, 'graphics/prism/sources/sheets/5_SpritersResource_B2W2_Overworld_Entities/'
                                        'overworld_entities.png')).convert('RGBA')
    key = ent.getpixel((fx, fy))[:3]
    c = ent.crop((fx + dx, fy + dy, fx + dx + 32, fy + dy + 32))
    px = c.load()
    for j in range(32):
        for i in range(32):
            if px[i, j][3] < 128 or px[i, j][:3] == key:
                px[i, j] = (0, 0, 0, 0)
    return c


def chef_hat(frames, sink=3):
    """Chef: "needs to be a man" - the Black/White waiter (a man in a white shirt) with the B2W2 chef's white hat: the
    hat is the chef's rows above her hair (only white, grey and outline), set on his head 3 rows into his hair"""
    hats = {0: _b2w2_cell(64, 864, 0, 0), 1: _b2w2_cell(64, 864, -64, 0), 2: _b2w2_cell(64, 864, -64, 32)}
    for d, h in hats.items():
        px = h.load()
        bb = h.getbbox()
        rows = []
        for y in range(bb[1], bb[3]):
            cs = [px[x, y][:3] for x in range(32) if px[x, y][3]]
            if cs and all(max(c) - min(c) < 24 for c in cs):     # greys, whites, black
                rows.append(y)
            elif rows:
                break
        xs = [x for y in rows for x in range(32) if px[x, y][3]]
        hats[d] = (h.crop((min(xs), rows[0], max(xs) + 1, rows[-1] + 1)), (min(xs) + max(xs) + 1) / 2.0)
    for i, f in enumerate(frames):
        d = (0, 1, 2, 0, 0, 1, 1, 2, 2)[i]
        top, split, x0, x1 = head_box(f)
        hat, _ = hats[d]
        shift = 0
        hx = int(round((x0 + x1 + 1) / 2.0 - hat.width / 2.0))
        f.alpha_composite(hat, (hx, top + shift + sink - hat.height))
    return frames



# --- day 22: Brennan 2026-12-07 19:36, his red boxes on the day-22 review (each rule quotes its note) -------------------
HAIR_LADY = ['604040', '987058', '402820']                      # trLady's hair (main, light, dark)
DRESS_LADY = ['b8b8d8', 'e8e8f8', 'a078c8', '785890', 'd098e0']  # her white and lilac dress
HAIR_NPC = ['705030', 'c88848', 'a06838', '886040', '403028']    # the B2W2 kids' hair
BLACK4 = ['#383840', '#585868', '#2C2C34', '#202028']           # black hair: main, light, darker, darkest
COLOURS.update({
    'Girl1': [R('body', ['7098b0', 'a8c8d8', '385870'], RED), R('body', ['d85060'], YELLOW)],   # "red shirt, yellow
    'Woman3': [R('body', ['f07878', 'b04848', '825c5c'], YELLOW),                               # dress"
               R('body', ['e8e8f8', 'a8a0c8'], ['#E85848', '#B83830'])],
    'SwimmerF': [R('hair', ['c07050', '805040', '603828'], ['#D84030', '#A02818', '#701810'])],  # "red hair"
    'BlackBelt': [R('hair', ['282828', '404040', '686060'], ['#6A4024', '#8A5A30', '#A87848'])],  # "brown hair"
    'Beauty': [R('hair', ['303030', '505050', '787878', '181818'], ['#307838', '#48A050', '#70C070', '#205828']),
               R('body', ['b03048', 'e84868', '782030'], WHITE3)],               # "green hair, white clothing"
    'Scientist1': [R('top', ['384048', '182030'], ['#7A4A28', '#4A2C18'])],      # "brown hair"
    'Lass': [R('hair', ['a07038', 'c09858', '785030', '503828'], BLACK4)],      # "black hair"
    'Sailor': [R('body', ['282838', '404050', '081830'], ['#3860B8', '#5080D0', '#203878'])],   # "blue sailor outfit"
    'RunningTriathleteF': [R('legs', ['505060', '383840', '282830', '707888'],                 # "red shirt, yellow
                             ['#E8C030', '#C8A020', '#A88010', '#F0D860'])],                    # shorts"
    'Nurse': [R('all', ['f88080', 'f09088', 'b85058', 'c86858'], ['#78A0E0', '#88B0E8', '#4870C0', '#5880C8']),
              R('top', ['f8f8f8', 'b0a0b0'], ['#A8C8F0', '#7898D0'])],          # "blue clothing, and blue hat"
    'DevonEmployee': [R('top', ['303838', '505058', '707080'], ['#6A4024', '#8A5A30', '#A87848']),   # "brown hair, red
                      R('body', ['383848', '504070', '282030', '505058', '707080', '303838'],          # clothing"
                        ['#B83030', '#D84838', '#802020', '#C84040', '#E86060', '#902828'])],
    'Drake': [R('body', ['e8e8f8', 'f0f0f8', 'e8e8f0', 'd0c8e8', 'b8c0d0', 'a8a8b8'],          # "black shirt, brown
                ['#404048', '#484850', '#404048', '#303038', '#282830', '#202028']),              # hair, white mustache"
              R('top', ['686870', '484858'], ['#8A5A30', '#6A4024'])],
    'Roxanne': [R('hair', ['4f3e2d', '68583e', '3e241a', '907848', '685840', '504030', '402820', '917947'],
                  ['#303038', '#404048', '#202028', '#585868', '#404048', '#383840', '#282830', '#585868'])],  # "black hair"
    'Brawly': [R('all', ['3eb1c1', '60c9d1', '60c8d0', '40b0c0', '188898', '108999', '186060', '106060'],   # "grey hair"
                 ['#A0A0B0', '#C0C0D0', '#C0C0D0', '#A0A0B0', '#787888', '#787888', '#505060', '#505060'])],
    'Wattson': [R('body', ['71603e', '4f3e24', '482818', '472410'], ['#8A5A30', '#6A4024', '#4A2C18', '#4A2C18']),
                R('body', ['d9a92d', 'a9811a'], ['#F0C830', '#C8A020'])],       # "brown shirt, yellow pants"
    'Norman': [R('top', ['445157', '70787e', '31526b', '193142', '3e545e'], BLACK4 + ['#303038']),  # "black hair, brown
               R('body', ['993e3e', '812424'], ['#8A5A30', '#6A4024']),                            # shirt black pants"
               R('legs', ['445157', '31526b', '193142', '70787e'], ['#303038', '#282830', '#202028', '#404048'])],
    'ContestJudge': [R('body', ['e8e8f8', 'd0c8d8', '9890b0', '585878', '584040', '503030'],     # "no hat, green
                       ['#78C868', '#58A848', '#408838', '#286828', '#306828', '#285820'])],     # clothing"
    'Juan': [R('top', ['3e3e3e', '606060', '404040'], ['#8C8C98', '#B0B0B8', '#8C8C98']),          # "black suit,
             R('body', ['4789e1', '2468a9', '1a3e60', '2868a8'], ['#404048', '#303038', '#202028', '#303038'])],  # grey hair"
    'Anabel': [R('top', ['8868b8', '654d88', '503d6c', '886eae'], ['#E890B8', '#C06890', '#A05078', '#E898C0'])],  # "pink hair"
    'Policeman': [R('all', ['6890c8', '386098', '203860', '081830'], ['#405890', '#283868', '#182448', '#0C1430'])],
    'LittleBoyFrlg': [R('body', ['c84840', '982820', '501818'], ['#F0F0F8', '#C8C8D8', '#8888A0'])],  # "white clothing"
    'CrushGirl': [R('hair', ['505060', '383840', '707888', '282830'], ['#E8C050', '#C8A040', '#F0D878', '#987028'])],
    'FatManFrlg': COLOURS['FatManFrlg'] + [R('legs', ['605070', '403840'], ['#C83838', '#902828'])],   # "red pants"
    'OldMan1': [R('body', ['705828', 'a07840', '784830'], ['#3860B8', '#5080D0', '#304890']),          # "blue clothes,
                R('top', ['d8b870', 'a07840'], ['#F0F0F8', '#C8C8D8'])],                               # white facial hair"
    'Woman2Frlg': COLOURS['Woman2Frlg'] + [R('hair', ['604040', '987058', '402820', 'cf9265'],
                                             ['#C8A040', '#E8C860', '#987028', '#F0D878'])],           # "blonde hair"
    'Chef': [R('body', ['303030', '484848', '585050', '202020'], ['#E0E0E8', '#F0F0F8', '#F8F8F8', '#B8B8C8'])],
    'Cook': [R('body', ['303030', '484848', '585050', '202020'], ['#E0E0E8', '#F0F0F8', '#F8F8F8', '#B8B8C8'])],
    'OldMan2': [R('top', ['d8b870', 'a07840'], ['#F0F0F8', '#C8C8D8'])],                # "needs white mustache"
    'OldWomanFrlg': [R('all', ['a04890', '683860'], ['#E888B0', '#B05880'])],                     # "pink clothing"
    'BlackBeltFrlg': [R('hair', ['282828', '404040', '686060'], ['#C8A040', '#E8C050', '#F0D878']),  # "blonde hair,
                      R('all', ['c8b8a8', '988878'], ['#F0F0F8', '#C8C8D8']),                       # white clothing,
                      R('all', ['d84858', '882020'], ['#F0F0F8', '#C8C8D8'])],                      # white sweat band"
    'Scientist': [R('top', ['384048', '182030'], ['#E8C050', '#A88830'])],                       # "blondde hair"
    'SailorFrlg': [R('body', ['282838', '404050', '081830', '303030', '202020'], WHITE3 + ['#C8C8D8', '#A0A0B0'])],
    'Captain': [R('body', ['323241', '181828', '282830', '484858', '686870'],                     # "white clothing"
                  ['#C8C8D8', '#9898A8', '#B0B0C0', '#E0E0E8', '#F0F0F8'])],
    'Fisher': [R('hair', ['d6bd8c', '9c8c5a', '6b6331'], ['#D84838', '#A02828', '#701818']),     # "red hat, with white
               R('body', ['50a078', '387058', '284030'], WHITE3)],                                # circle ..., white clothing"
    'HikerFrlg': [R('all', ['489858', '306038'], ['#D84838', '#A02828'])],                       # "red backpack"
    'Biker': [R('top', ['b88888', '805058'], ['#F090C0', '#C06090'])],                            # "pink mohawk"
    'Rocker': [R('top', ['605038', '907050', '383030'], ['#C8A040', '#E8C860', '#987028'])],     # "blonde hair"
    'Man': [R('head', ['303030', '202020', '505050'], ['#D8B870', '#B89850', '#E8D090']),        # "light hair, red shirt"
            R('body', ['303030', '202020', '505050'], ['#C83838', '#902828', '#E05050'])],
    'Bruno': [R('head', ['707080', '484860', '484848', '282838'], ['#A87848', '#8A5A30', '#8A5A30', '#6A4024'])],
    'OldManLyingDown': [R('left', ['a36f31', '71482d', 'd3ac72'], ['#5080D0', '#3860A8', '#88B0E8'])],  # "blue shirt"
    'TrainerTowerDude': COLOURS['TrainerTowerDude'] + [R('head', ['98a8b0', 'c0d0d0', '738494'],
                                                         ['#383840', '#585868', '#282830'])],     # "needs black hair"
    'Erika': [R('hair', ['505050', '787068', '303030', '988878'], ['#383840', '#585868', '#202028', '#686878'])],
    'GBAKid': [R('hair', ['a07850', '604840', '605030', '383028', 'd0a070'], BLACK4 + ['#585868']),   # "black hair,
               R('body', ['509888', '386860'], ['#E888B0', '#B05880'])],                                # pink shirt"
    'RichBoy': COLOURS['RichBoy'] + [R('hair', ['886850', '604040', '472a23', 'd19470'],
                                       ['#7A3828', '#5A2418', '#3E160E', '#A85040'])],              # "dark red brown hair"
    'SwimmerM': [R('top', ['b8b8d8', 'e8e8f8', '808090'], ['#4878D0', '#78A8E8', '#3058A8'])],    # "needs blue cap"
    'CyclingTriathleteM': [R('all', ['8880c0', '686098', '484868', 'a098c0'],                     # "needs green bicycle
                             ['#50A048', '#388030', '#285820', '#78C070'])],                        # helmet"
    # new bases (people_ow.py): colours like today's sprites and his notes
    'Girl2': [R('hair', ['805038', 'b87050', '603028'], ['#A83820', '#D05838', '#702010']),
              R('body', ['70b8c8', '5888a0', '485878'], ['#58B048', '#409038', '#307028'])],
    'Boy3': [R('hair', ['485880', '383858', '404880'], ['#383840', '#202028', '#303038']),
             R('body', ['38a8e0', '6888a0', '4080c0'], ['#E06080', '#B04868', '#D05070'])],
    'LinkReceptionist': [R('hair', HAIR_LADY, ['#40A048', '#68C068', '#287030']),   # "needs brown dress, no top hat
                         R('body', DRESS_LADY, ['#8A5A30', '#A87848', '#6A4024', '#4A2C18', '#A87848'])],  # only green hair"
    'CableClubReceptionist': [R('hair', HAIR_LADY, ['#B8A050', '#D8C070', '#887030'])],           # "remove hat"
    'UnionRoomAttendant': [R('hair', HAIR_LADY, ['#40A048', '#68C068', '#287030'])],              # small hat drawn
    'UnionRoomReceptionist': [R('hair', HAIR_LADY, ['#D85030', '#F07850', '#A03018']),           # "white dress, small
                              R('body', DRESS_LADY, ['#E0E0E8', '#F8F8F8', '#C8C8D8', '#A0A0B0', '#E0E0E8'])],  # hat"
    'MartEmployee': [R('body', ['d858d8', '983898', '5f2a67'], ['#5080D0', '#3860A8', '#283878'])],  # blue shirt, apron
    'RooftopSaleWoman': [R('body', ['d858d8', '983898', '5f2a67'], ['#5080D0', '#3860A8', '#283878'])],
    'ReporterM': [R('body', ['484850', '303038', '606068'], ['#803050', '#602040', '#A04868'])],
    'Sidney': [R('chest', ['484850', '393939', '303038'], ['#D83830', '#A82820', '#802018']),   # "red shirt with black
               R('all', ['e85028', '904838'], ['#202028', '#181820']),                           # overalls and yellow
               R('legs', ['484850', '393939', '303038'], ['#E8C030', '#C8A020', '#A88010'])],     # pants"
    'Blaine': [R('chest', ['484850', '393939', '303038'], ['#F0F0F8', '#C8C8D8', '#A0A0B0']),   # "needs white shit and
               R('all', ['e85028', '904838'], ['#C8C8D8', '#A0A0B0']),                           # blue pants"
               R('legs', ['484850', '393939', '303038'], ['#5080D0', '#3860A8', '#283878'])],
    'Spenser': [R('top', ['b8a050', '907840', '604810'], ['#F8F8F8', '#D8D8E0', '#A8A8B8'])],    # white brows and beard
    'Tucker': [R('hair', ['504838', '786838', '302828'], ['#E888B0', '#F8B0D0', '#B05880']),    # "pink hair and a white
               R('all', ['e87060', 'b05048'], ['#F8F8F8', '#C8C8D8']),                            # sweat band ..., pink
               R('body', ['b8b5a8', 'e8e8e8', '686760'], ['#E888B0', '#F8B8D0', '#B05880']),    # clothing and white
               R('body', ['302828', '404048', '282828'], ['#F0F0F8', '#C8C8D8', '#C8C8D8'])],   # fighting belt"
    'Greta': [R('body', ['e8e8f8', 'a8a0c8'], ['#88B0E8', '#5880C8'])],                         # "blonde hair, blue"
    'Noland': [R('top', ['8c4252', '603040', '451727'], ['#C8A070', '#A07848', '#785030']),     # "light brown artist hat,
               R('body', ['ffef9c', 'c5ad73', '9c7b52', '5a4229'], ['#F8F8F8', '#D8D8E0', '#B0B0C0', '#888898']),  # white vest
               R('legs', ['b0b0d0', 'e8e8f8', '686890'], ['#8A5A30', '#A87848', '#5A3818'])],    # and brown pants"
    'Artist': [R('top', ['8c4252', '603040', '451727'], ['#B05898', '#884070', '#602850']),     # "a white cloak over
               R('body', ['ffef9c', 'c5ad73', '9c7b52', '5a4229', 'b0b0d0', '686890'],          # his clothing and an
                 ['#F8F8F8', '#E0E0E8', '#C8C8D8', '#A0A0B0', '#E0E0E8', '#A0A0B0'])],           # artists hat on top"
    'Lucy': [R('body', ['d85060', 'b83040', '882840'], ['#9868C8', '#7848A8', '#583088']),      # "purple crop top, black
             R('legs', ['505060', '383840', '707888'], ['#303038', '#202028', '#404048'])],      # hair, black pants"
    'Brandon': [R('hair', ['887038', 'b09050', '59512d', '484018'], ['#7A4A28', '#A06838', '#5A3418', '#3E2410']),
                R('legs', ['384040', '406888'], ['#6A4024', '#8A5A30'])],     # "brown hair, green clothing, brown shoes"
    'ProfOak': [R('top', ['2e6670', '4c8e90', '29434f', 'a3c9c8'], ['#A09080', '#C0B0A0', '#706050', '#D8D0C8']),
                R('body', ['d0f1e5', 'a3c9c8', '4c8e90', '2e6670', '29434f'],
                  ['#F0F0F8', '#C8C8D8', '#9090A0', '#C83838', '#383840'])],
    'MrFuji': [R('all', ['50a078', '387058'], ['#9A8858', '#706038'])],
    'MomFrlg': [R('hair', ['9f5555', '673636', 'b77777', '341b1b', '945452'],
                  ['#504080', '#382860', '#7060A0', '#201838', '#504080']),
                R('body', ['ff9bb0', 'ec7d90'], ['#E05848', '#B83830'])],
    'Brock': [R('body', ['c96104', '884406'], ['#58A048', '#387830']), R('legs', ['51728e', '3d5674'], ['#8A5A30', '#6A4024'])],
    'RubySapphireBrendan': [R('all', ['99e17b', '70a363'], ['#F07060', '#C03830'])],
    'RubySapphireMay': [R('all', ['81a56d', '4d6058'], ['#E05048', '#A02828'])],
    'Scott': [R('hair', ['886040', 'b08038', '584038'], ['#C8A070', '#E0C090', '#987048']),      # tan hair
              R('body', ['8868d8', '6048a0'], ['#58A8D8', '#3878A8']), R('legs', ['303858'], ['#B89868'])],
    'SittingBoy': [R('hair', ['784040', '583010', '906048'], ['#E8C050', '#C8A040', '#F0D878']),   # "no hat, blonde
                   R('body', ['42608e', '5878a8', '304870', 'a8a8d8'], ['#C83838', '#D84838', '#902828', '#E87060'])],
    'TuberM': [R('body', ['d85850', 'a03830'], ['#F0C0B0', '#D09078'])],                         # "no hat"
    'TuberMLand': [R('body', ['d85850', 'a03830'], ['#F0C0B0', '#D09078'])],
    'TuberMWater': [R('body', ['d85850', 'a03830'], ['#F0C0B0', '#D09078']),
                    R('hair', ['886040', 'c08850', '584038'], ['#E8C050', '#F0D878', '#B89038'])],   # "no hat, blonde hair"
    'TuberFFrlg': [R('hair', ['b08040', '785830', '4b432b'], ['#C8C8D0', '#9898A8', '#686878'])],   # "no hat, grey hair"
})


# --- day-22 drawn changes -------------------------------------------------------------------------------------------
DIRS = (0, 1, 2, 0, 0, 1, 1, 2, 2) + (0,) * 9                   # S, N, W for each of the 9 frames
OUT = hexc('#000000')


def put(px, x, y, c):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = (hexc(c) if isinstance(c, str) else c) + (255,)


def face_top(f):
    """the first row of his face: 3 or more skin pixels in the middle half of the row (None from behind)"""
    top, split, x0, x1 = head_box(f)
    px = f.load()
    for y in range(top, split):
        row = [x for x in range(32) if px[x, y][3]]
        if not row:
            continue
        a, b = row[0] + (row[-1] - row[0]) // 4, row[-1] - (row[-1] - row[0]) // 4
        if sum(1 for x in range(a, b + 1) if px[x, y][:3] in SKIN) >= 3:
            return y
    return None


def eye_row(f):
    """the eye row: of the first six face rows, the one with the most dark pixels between skin"""
    px = f.load()
    ft = face_top(f)
    if ft is None:
        return None
    best, score = ft + 2, 0
    for y in range(ft, ft + 6):
        xs = [x for x in range(32) if px[x, y][3] and px[x, y][:3] in SKIN]
        if not xs:
            continue
        n = sum(1 for x in range(xs[0], xs[-1]) if px[x, y][3] and px[x, y][:3] not in SKIN and lum(px[x, y][:3]) < 70)
        if n > score:
            best, score = y, n
    return best


def mustache(frames, white='#F0F0F8', grey='#B8B8C8'):
    """OldMan2 "needs white mustache", Drake "white mustache": 4 pixels under his nose (front), 2 (side)"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 1:
            continue
        top, split, x0, x1 = head_box(f)
        e = eye_row(f)
        if e is None:
            continue
        px = f.load()
        y = e + 3
        if d == 0:
            cx = (x0 + x1 + 1) // 2
            for x in range(cx - 2, cx + 2):
                put(px, x, y, white)
            put(px, cx - 3, y, grey)
            put(px, cx + 2, y, grey)
        else:
            xs = [x for x in range(32) if px[x, y][3]]
            for x in (xs[0] + 1, xs[0] + 2):
                put(px, x, y, white)
            put(px, xs[0] + 3, y, grey)
    return frames


def glasses(frames, frame='#383848', dark=False):
    """PokeManiac "needs glasses" (Scott: "black sunglasses"): a dark frame across the eye row round his eyes (the
    eyes stay); sunglasses fill the lenses and the row under them too"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 1:
            continue
        e = eye_row(f)
        if e is None:
            continue
        px = f.load()
        xs = [x for x in range(32) if px[x, e][3] and px[x, e][:3] in SKIN]
        if not xs:
            continue
        a, b = (xs[0] + 1, xs[-1] - 1) if d == 0 else (xs[0], xs[0] + 3)
        for x in range(a, b + 1):
            if px[x, e][:3] in SKIN or dark:
                put(px, x, e, '#181820' if dark else frame)
    return frames


def hand(f, side):
    """(x, y) of his hand on one side of the frame ('left' or 'right' of the picture): the lowest skin pixel beside his
    body below the head"""
    top, split, x0, x1 = head_box(f)
    px = f.load()
    pts = [(x, y) for y in range(split, 32) for x in range(32) if px[x, y][3] and px[x, y][:3] in SKIN]
    if not pts:
        return None
    pts.sort(key=lambda q: q[0] if side == 'left' else -q[0])
    return pts[0]


def microphone(frames, body='#383840', head='#606070', shine='#A0A0B0'):
    """Reporters: "make a microphone holding in right hand" - in his right hand (the left of the picture from the front,
    the right from behind, in front of him from the side): a 1-pixel handle 3 tall under a 2x2 head"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        side = 'left' if d in (0, 2) else 'right'
        h = hand(f, side)
        if h is None:
            continue
        px = f.load()
        x, y = h
        x = x - 1 if side == 'left' else x + 1
        for yy in (y - 1, y - 2, y - 3):
            put(px, x, yy, body)
        for dx in (0, 1 if side == 'right' else -1):
            put(px, x + dx, y - 4, head)
            put(px, x + dx, y - 5, head)
        put(px, x, y - 5, shine)
    return frames


def camera_right(frames):
    """Cameraman: "camera needs to be on right side of body with arms holding it up." / "try using the original sprite
    for reference" - like today's: the camera up at his face on his right (the left of the picture from the front, in
    front of him from the side), his arm under it; from behind it shows past his head on the right"""
    body, dark, lens, glint = hexc('#303038'), hexc('#18181c'), hexc('#5878A8'), hexc('#C8D8F0')
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        e = eye_row(f) if d != 1 else top + (split - top) * 55 // 100
        if e is None:
            e = top + (split - top) * 55 // 100
        if d == 0:
            cx = (x0 + x1 + 1) // 2
            ax = cx - 7                                       # 6 wide, half over his face, half beside it
            box = [(x, y) for y in range(e - 2, e + 3) for x in range(ax, ax + 6)]
            lx = ax + 1
        elif d == 2:
            xs = [x for x in range(32) if px[x, e][3]]
            ax = xs[0] - 3
            box = [(x, y) for y in range(e - 2, e + 2) for x in range(ax, ax + 5)]
            lx = ax
        else:
            ax = x1 - 1
            box = [(x, y) for y in range(e - 2, e + 2) for x in range(ax, ax + 4)]
            lx = None
        xs_, ys_ = [q[0] for q in box], [q[1] for q in box]
        for x, y in box:
            edge = x in (min(xs_), max(xs_)) or y in (min(ys_), max(ys_))
            put(px, x, y, dark if edge else body)
        if lx is not None:
            put(px, lx, e, lens)
            put(px, lx + 1, e, lens)
            put(px, lx + 1, e - 1, glint)
        # his arm up to it: two sleeve-coloured pixels under the camera, from the shoulder
        sleeve = None
        for y in range(split, 32):
            for x in range(32):
                if px[x, y][3] and px[x, y][:3] not in SKIN and px[x, y][:3] != (0, 0, 0):
                    sleeve = px[x, y][:3]
                    break
            if sleeve:
                break
        if sleeve and d != 1:
            arm_x = min(xs_) + 2
            for y in range(max(ys_) + 1, split + 2):
                put(px, arm_x, y, sleeve)
                put(px, arm_x - 1, y, OUT)
    return frames


def mohawk_bald(colour, light, dark):
    """Sidney: "needs to be bald guy with reed mohawk down middle" / "a red mohawk instead of full head of hair." -
    on the bald Black/White roughneck: a mohawk 3 pixels wide down the middle of his head, spiking 2 pixels above it"""
    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, split, x0, x1 = head_box(f)
            px = f.load()
            cx = (x0 + x1 + 1) // 2
            if d == 2:
                cols = range(x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 5)
                for x in cols:
                    tip = top - (2 if (x - cols[0]) % 2 == 0 else 1)
                    put(px, x, tip, OUT)
                    for y in range(tip + 1, top + 2):
                        put(px, x, y, light if y == tip + 1 else colour)
                    put(px, x, top + 2, dark)
            else:
                rows = range(top - 2, top + (5 if d == 0 else 9))
                for y in rows:
                    put(px, cx - 2, y, OUT)
                    put(px, cx + 2, y, OUT)
                    for x in (cx - 1, cx, cx + 1):
                        put(px, x, y, light if x == cx - 1 else (dark if y == rows[-1] else colour))
                for x in (cx - 1, cx + 1):
                    put(px, x, top - 3, OUT)
                put(px, cx, top - 2, OUT)
        return frames
    return draw


def overall_straps(frames, strap='#202028'):
    """Sidney's black overalls over the red shirt: two straps from the shoulders (front and back)"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 2:
            continue
        top, split, x0, x1 = head_box(f)
        bb = f.getbbox()
        px = f.load()
        cx = (bb[0] + bb[2]) // 2
        for y in range(split, bb[1] + (bb[3] - bb[1]) * 80 // 100):
            for x in (cx - 3, cx + 2):
                if px[x, y][3] and px[x, y][:3] not in SKIN:
                    put(px, x, y, strap)
    return frames


def hair_to_mohawk(frames, skin='#F7CFB6', shade='#CF966F'):
    """Biker: "pink mohawk" - his hair kept down the middle of his head only; the rest of his head bare"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        ft = face_top(f) if d != 1 else None
        cx = (x0 + x1 + 1) // 2
        last = ft if ft is not None else top + (split - top) * 70 // 100
        for y in range(top, last):
            row = [x for x in range(32) if px[x, y][3]]
            if not row:
                continue
            for x in row:
                c = px[x, y][:3]
                if c == (0, 0, 0) or c in SKIN:
                    continue
                keep = (abs(x - cx) <= 1) if d != 2 else (y <= top + 2)
                if not keep:
                    edge = x in (row[0], row[-1])
                    put(px, x, y, OUT if edge else (shade if x in (row[0] + 1, row[-1] - 1) else skin))
    return frames


def apron(long_hair=False):
    """Mart employee / rooftop sale woman: "should be old lady with apron on and blue shirt underneath" (the rooftop one
    "with long hair") - a white apron over the front of her blue shirt (front), its band and bow behind (back), its edge
    in front (side); the long hair hangs down her back"""
    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, split, x0, x1 = head_box(f)
            bb = f.getbbox()
            px = f.load()
            cx = (bb[0] + bb[2]) // 2
            bottom = bb[3] - 3
            if d == 0:
                for y in range(split + 1, bottom):
                    for x in range(cx - 3, cx + 3):
                        if px[x, y][3] and px[x, y][:3] not in SKIN and px[x, y][:3] != (0, 0, 0):
                            put(px, x, y, '#C8C8D8' if x in (cx - 3, cx + 2) or y == bottom - 1 else '#F8F8F8')
            elif d == 1:
                y = split + (bottom - split) // 2
                for x in range(bb[0] + 2, bb[2] - 2):
                    if px[x, y][3] and px[x, y][:3] not in SKIN and px[x, y][:3] != (0, 0, 0):
                        put(px, x, y, '#F0F0F8')
                for x, yy in ((cx - 1, y - 1), (cx - 2, y - 1), (cx, y - 1), (cx - 1, y + 1), (cx, y + 1)):
                    put(px, x, yy, '#F8F8F8')
            else:
                for y in range(split + 1, bottom):
                    xs = [x for x in range(32) if px[x, y][3] and px[x, y][:3] != (0, 0, 0)]
                    if xs:
                        put(px, xs[0], y, '#F8F8F8')
                        put(px, xs[0] + 1, y, '#C8C8D8')
            if long_hair:
                hair = [px[x, y][:3] for y in range(top, split) for x in range(32)
                        if px[x, y][3] and px[x, y][:3] not in SKIN and px[x, y][:3] != (0, 0, 0)]
                if hair:
                    main = max(set(hair), key=hair.count)
                    if d == 1:
                        for y in range(split - 1, split + 5):
                            for x in range(cx - 3, cx + 3):
                                put(px, x, y, OUT if x in (cx - 3, cx + 2) or y == split + 4 else main)
                    elif d == 2:
                        for y in range(split - 1, split + 4):
                            for x in (x1 - 3, x1 - 2, x1 - 1):
                                put(px, x, y, OUT if x == x1 - 1 or y == split + 3 else main)
                    else:
                        for y in range(split - 2, split + 2):
                            for x in (x0, x1):
                                put(px, x, y, main)
        return frames
    return draw


def small_hat(frames, white='#F8F8F8', grey='#B8B8C8'):
    """Union Room receptionists: "needs only a small hat on top of head" / "small hat in middle of hair" - a little white
    cap sitting on the top of her head, 6 wide and 2 tall, outlined"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        cx = (x0 + x1 + 1) // 2 + (1 if d == 2 else 0)
        for x in range(cx - 2, cx + 2):
            put(px, x, top - 2, OUT)
        for x in range(cx - 3, cx + 3):
            put(px, x, top - 1, OUT if x in (cx - 3, cx + 2) else white)
        for x in range(cx - 4, cx + 4):
            put(px, x, top, OUT if x in (cx - 4, cx + 3) else (grey if x in (cx - 3, cx + 2) else white))
        for x in range(cx - 4, cx + 4):
            put(px, x, top + 1, OUT)
    return frames


def heart(frames, pink='#F870A8', dark='#C04878'):
    """Nurse: "blue hat with pink heart on it in the middle of the front" """
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 1:
            continue
        top, split, x0, x1 = head_box(f)
        px = f.load()
        cx = (x0 + x1 + 1) // 2 if d == 0 else x0 + (x1 - x0) // 3
        y = top + 2
        for dx, dy in ((-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
            put(px, cx + dx, y + dy, dark if dy == 2 else pink)
    return frames


def hat_circle(frames, white='#F8F8F8'):
    """Fisher: "red hat, with white circle on middle of top of hat" """
    for i, f in enumerate(frames):
        top, split, x0, x1 = head_box(f)
        px = f.load()
        cx = (x0 + x1 + 1) // 2
        y = top + 1
        for dx, dy in ((0, 0), (-1, 0), (0, 1), (-1, 1)):
            put(px, cx + dx, y + dy, white)
    return frames


def rocket_r(frames, red='#D82020'):
    """Rocket grunt: "make sprite referencing old sprite, with R in middle of clothing" - a red R on his chest (front)"""
    pattern = ('110', '101', '110', '101', '101')
    for i, f in enumerate(frames):
        if DIRS[i] != 0:
            continue
        top, split, x0, x1 = head_box(f)
        bb = f.getbbox()
        px = f.load()
        cx = (bb[0] + bb[2]) // 2 - 1
        for dy, row in enumerate(pattern):
            for dx, c in enumerate(row):
                if c == '1':
                    put(px, cx + dx, split + 1 + dy, red)
    return frames


def cane(frames, edge='#503010', wood='#A07040'):
    """Spenser: "bald guy, with white eyebrows, and chin beard, with cane on right side" - a wooden cane in his right hand
    (the left of the picture from the front, the right from behind, in front of him from the side), from his hand to the
    ground"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        bb = f.getbbox()
        px = f.load()
        h = hand(f, 'left' if d in (0, 2) else 'right')
        x = (bb[0] - 1) if d in (0, 2) else bb[2]
        y0 = (h[1] - 1) if h else bb[1] + (bb[3] - bb[1]) * 55 // 100
        for y in range(y0, bb[3]):
            put(px, x, y, edge)
            put(px, x + (1 if d in (0, 2) else -1), y, wood) if y == y0 else None
        put(px, x, y0 - 1, wood)
    return frames


def spiky_sides(name_colour):
    """Mauville's old men: "needs <colour> spiked hair with some balding in the middle, use sprite for reference" - like
    today's: thick spiky hair round the sides and back of his head (3 pixels each side from the front), bald on top"""
    mid, light, dark = {'red': ('#B83830', '#E87060', '#702020'), 'blue': ('#3860C8', '#78A0F0', '#203880'),
                        'green': ('#489840', '#88D070', '#286028'), 'pink': ('#E078A8', '#F8B0D0', '#A04870'),
                        'yellow': ('#E0C030', '#F8E880', '#987818'), 'grey': ('#888888', '#C0C0C0', '#505050'),
                        'black': ('#383840', '#585868', '#202028')}[name_colour]
    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, split, x0, x1 = head_box(f)
            px = f.load()
            src = f.copy().load()
            h = split - top
            y0, y1 = top + h * 22 // 100, top + h * 76 // 100
            for y in range(y0, y1):
                xs = [x for x in range(32) if src[x, y][3] and src[x, y][:3] in SKIN]
                if not xs:
                    continue
                if d == 0:
                    pick = [x for x in xs if x <= xs[0] + 2 or x >= xs[-1] - 2]
                elif d == 1:
                    pick = xs if y >= top + h * 34 // 100 else [x for x in xs if x <= xs[0] + 2 or x >= xs[-1] - 2]
                else:
                    pick = [x for x in xs if x >= (xs[0] + xs[-1]) // 2]
                for x in pick:
                    put(px, x, y, light if y == y0 else (dark if y >= y1 - 2 else mid))
                spike = (y - y0) % 2 == 0
                sides = [(-1, xs[0]), (1, xs[-1])] if d in (0, 1) else [(1, xs[-1])]
                for sgn, edge in sides:
                    if spike:
                        put(px, edge + sgn, y, mid)
                        put(px, edge + 2 * sgn, y, mid)
                        put(px, edge + 3 * sgn, y, OUT)
                    else:
                        put(px, edge + sgn, y, dark)
                        put(px, edge + 2 * sgn, y, OUT)
                if d == 1 and y == y0:                      # the edge of the bald patch
                    for x in pick:
                        put(px, x, y - 1, dark) if px[x, y - 1][:3] in SKIN else None
        return frames
    return draw


def tube(colour, shade, waist=False):
    """tubers: the swim ring round the waist (3 rows ending one above the feet, 2 wider than the body), like the recipe;
    waist=True (Hoenn 128, day 23 "needs yellow tube around body"): round his middle, 70% of the way down"""
    def draw(frames):
        for f in frames:
            px = f.load()
            bb = f.getbbox()
            r0 = (bb[1] + (bb[3] - bb[1]) * 68 // 100) if waist else bb[3] - 4
            xs = [x for x in range(32) if px[x, r0 + 1][3]]
            if not xs:
                continue
            a0, a1 = xs[0] - 2, xs[-1] + 2
            for dy, (a, b) in enumerate(((a0 + 1, a1 - 1), (a0, a1), (a0 + 1, a1 - 1))):
                for x in range(a, b + 1):
                    put(px, x, r0 + dy, '#303038' if x in (a, b) else (shade if dy == 2 else colour))
        return frames
    return draw


def cap_over_hair(colour, light, dark, below_face=0, dome=False):
    """a cap over the top of his hair: every hair pixel above his face (above the middle of his head from behind)
    in the cap's colours - SwimmerMLand "needs swim cap on head, like the original sprite." (white), the cyclists'
    "needs green / pink bicycle helmet" (dome: a rounded helmet shape, the spikes of hair above it taken off)"""
    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, split, x0, x1 = head_box(f)
            px = f.load()
            ft = face_top(f) if d != 1 else None
            last = (ft + below_face) if ft is not None else top + (split - top) * 55 // 100
            if dome:
                r = last - 1
                row = [x for x in range(32) if px[x, r][3]]
                if not row:
                    continue
                xa, xb = row[0], row[-1]
                insets = (0, 0, 1, 1, 2, 3, 5)
                for y in range(0, r + 1):
                    k = r - y
                    for x in range(32):
                        c = px[x, y]
                        if not c[3] or (c[:3] in SKIN and k == 0):
                            continue
                        if k >= len(insets) or not (xa + insets[k] <= x <= xb - insets[k]):
                            px[x, y] = (0, 0, 0, 0)          # spikes of hair above the helmet
                    if k < len(insets):
                        a, b = xa + insets[k], xb - insets[k]
                        for x in range(a, b + 1):
                            edge = x in (a, b) or k == len(insets) - 1
                            put(px, x, y, OUT if edge else (light if k >= len(insets) - 3 else (dark if k == 0 else colour)))
                continue
            for y in range(top, last):
                for x in range(32):
                    c = px[x, y]
                    if not c[3] or c[:3] in SKIN or c[:3] == (0, 0, 0):
                        continue
                    l = lum(c[:3])
                    put(px, x, y, light if l > 150 else (colour if l > 80 else dark))
        return frames
    return draw


def hawaiian(frames, dot='#F8E878'):
    """Scott's shirt: light blue with yellow flowers (dots), as in the recipe"""
    blue = {hexc('#58A8D8'), hexc('#3878A8')}
    for f in frames:
        px = f.load()
        for y in range(32):
            for x in range(32):
                if px[x, y][3] and px[x, y][:3] in blue and (x + 2 * y) % 4 == 0:
                    put(px, x, y, dot)
    return frames


def chef_hat_low(frames):
    """Chef / Cook: "white clothing with red tie, fix chef hat" - the hat set lower, 6 rows down over his hair"""
    return chef_hat(frames, sink=6)


def chain(*fns):
    def run(frames):
        for fn in fns:
            frames = fn(frames)
        return frames
    return run


DRAWN22 = {
    'OldMan': white_ring, 'OldMan2': white_ring, 'Drake': mustache, 'PokeManiacFrlg': glasses,
    'ReporterM': microphone, 'ReporterF': microphone, 'Cameraman': camera_right,
    'Sidney': chain(mohawk_bald('#D83828', '#F06040', '#902018'), overall_straps), 'Biker': hair_to_mohawk,
    'MartEmployee': apron(), 'RooftopSaleWoman': apron(long_hair=True),
    'UnionRoomAttendant': small_hat, 'UnionRoomReceptionist': small_hat, 'Nurse': heart, 'Fisher': hat_circle,
    'RocketM': rocket_r, 'Spenser': cane,
    'Hipster': spiky_sides('red'), 'Bard': spiky_sides('blue'), 'Trader': spiky_sides('green'),
    'Storyteller': spiky_sides('pink'), 'Giddy': spiky_sides('yellow'), 'UnusedMauvilleOldMan1': spiky_sides('grey'),
    'UnusedMauvilleOldMan2': spiky_sides('black'),
    'TuberM': tube('#F8D030', '#C8A020'), 'TuberF': tube('#F878A8', '#C85880'),
    'TuberMLand': tube('#B070D8', '#7848A8'), 'TuberMWater': tube('#B070D8', '#7848A8'),
    'TuberFFrlg': tube('#F8D030', '#C8A020'),
    'SwimmerMLand': cap_over_hair('#E0E0E8', '#F8F8F8', '#B0B0C0', 1),
    'CyclingTriathleteM': cap_over_hair('#50A048', '#78C070', '#306828', dome=True),
    'CyclingTriathleteF': cap_over_hair('#E880A8', '#F8B0C8', '#B05078', dome=True),
    'Scott': chain(hawaiian, lambda fr: glasses(fr, dark=True)),
    'Chef': chef_hat_low, 'Cook': chef_hat_low,
}

DRAWN = {'Man1': bald_stripe, 'OldMan2': white_ring, 'Cameraman': camera, 'Chef': chef_hat}
DRAWN.update(DRAWN22)



# --- day 23: Brennan 2026-12-07 20:58, his red boxes on the day-23 review ("overlook review thoroughly and fix what
# needs to be fixed before sending me a new one"); each rule quotes his note ---------------------------------------------
# "dirty blonde": the Kanto sprites' own hair (today's khaki: light CDAC62, mid 7B7341, dark 393918) made a little
# lighter for the Black-White look - main, light, dark, darkest
DIRTY = ['#A89A58', '#CDB86A', '#7B7341', '#5A5430']
D_MAIN, D_LIGHT, D_DARK, D_DARKEST = DIRTY
BLONDE4 = ['#E0B840', '#F0D870', '#B08828', '#806018']          # Man 3 "blonde hair" (today's bright yellow)
DKBROWN = ['#5A3420', '#7A4A2C', '#3E2214', '#2A160C']          # "dark brown hair"
GREEN4 = ['#50A040', '#80C868', '#307828', '#205818']
YELLOW3 = ['#E8C030', '#F0D860', '#B89020']
BLUE4 = ['#5A8BBD', '#94C5F6', '#3A6898', '#1E3E68']            # today's blue shirts


def x_lt(n):
    return lambda x, y, fi, bb: x < n


def x_ge(n):
    return lambda x, y, fi, bb: x >= n


COLOURS.update({
    # "dirty blonde" / "dirty blonde hair"
    'SittingBoy': [R('hair', ['784040', '583010', '906048'], [D_MAIN, D_DARK, D_LIGHT])] + COLOURS['SittingBoy'][1:],
    'WorkerM': [COLOURS['WorkerM'][0], R('hair', ['583010', '906048', '784040'], [D_DARK, D_LIGHT, D_MAIN])],
    'CrushGirl': [R('hair', ['505060', '383840', '707888', '282830'], [D_MAIN, D_DARK, D_LIGHT, D_DARKEST])],
    'Woman3Frlg': [R('all', ['6e4646', '503140', '825c5c'], [D_MAIN, D_DARK, D_LIGHT]),
                   R('hair', ['303030'], [D_DARKEST])],
    'Woman2Frlg': COLOURS['Woman2Frlg'][:1] + [R('all', ['987058', '604040', '402820', 'cf9265'],
                                                 [D_MAIN, D_DARK, D_DARKEST, D_LIGHT])],
    'CableClubReceptionist': [R('all', ['987058', '604040', '402820', 'cf9265'], [D_MAIN, D_DARK, D_DARKEST, D_LIGHT])],
    'BlackBeltFrlg': [R('hair', ['282828', '404040', '686060'], [D_DARK, D_MAIN, D_LIGHT])] + COLOURS['BlackBeltFrlg'][1:],
    # Scientist "dirty blonde hair, get rid of circle in middle of hair" (the circle: the hair's light shade, 586878)
    'Scientist': [R('top', ['384048', '182030', '586878'], [D_MAIN, D_DARK, D_MAIN])],
    'Man': [R('head', ['303030', '202020', '505050', '383838'], [D_MAIN, D_DARK, D_LIGHT, D_DARK])] + COLOURS['Man'][1:],
    'Bruno': [R('head', ['707080', '484860', '484848', '282838'], [D_MAIN, D_DARK, D_DARK, D_DARKEST])],
    # Prof. Oak "dirty blonde hair, use old sprite for reference"
    'ProfOak': [R('top', ['2e6670', '4c8e90', '29434f', 'a3c9c8'], [D_MAIN, D_LIGHT, D_DARK, '#E0D090'])] +
               COLOURS['ProfOak'][1:],
    # Hoenn
    'Man3': [R('hair', ['a07850', '604840', '403030', 'd0a070'], [BLONDE4[0], BLONDE4[2], BLONDE4[3], BLONDE4[1]])] +
            COLOURS['Man3'],                                                           # "blonde hair"
    'Woman2': COLOURS['Woman2'] + [R('all', ['987058', '604040', '402820', 'cf9265'],   # "brown hair" (today's darker
                                     [DKBROWN[1], DKBROWN[0], DKBROWN[2], '#A06840'])],  # brown, not the light tan)
    # Scientist 1 "remove circle on top of head" / "remove circle in middle of head" (the hair's light shade)
    'Scientist1': [R('top', ['384048', '182030', '586878'], ['#7A4A28', '#4A2C18', '#7A4A28'])],
    # Running triathlete "yellow shorts" (her shorts are the red rows under her hands)
    'RunningTriathleteF': [R('low', ['882840', 'b83040', 'd85060'], [YELLOW3[2], YELLOW3[0], YELLOW3[1]])],
    # Girl 1 "yellow dress" / "yellow dress not there" (the skirt: the white and blue rows at the bottom)
    'Girl1': [R('low', ['e8e8f8', 'b0b0b8', '385870', '7098b0'], ['#F0D040', '#D0B030', '#A08018', '#D0B030'])] +
             COLOURS['Girl1'],
    'Brandon': [R('hair', ['887038', 'b09050', '59512d', '484018'], DKBROWN)] + COLOURS['Brandon'][1:],   # "dark brown hair"
    # Game Boy kid "green hair, brown shorts"
    'GameboyKid': [R('hair', ['a07850', '604840', 'd0a070'], [GREEN4[0], GREEN4[2], GREEN4[1]]),
                   R('low', ['383028', '605030'], ['#6A4024', '#8A5A30'])],
    # Kanto 44 (swimmer in the water) "green hair"
    'SwimmerFWater': [R('all', ['c07050', '805040', '603828'], [GREEN4[0], GREEN4[2], GREEN4[3]])],
    # Ruby/Sapphire Brendan "black head band"
    'RubySapphireBrendan': [R('all', ['99e17b', '70a363'], ['#585868', '#303038'])],
    # the old man lying down: "facial hair needs to be white" (his beard is the tan beside his face, x 12-15; the blue
    # shirt is left of it)
    'OldManLyingDown': [R(x_lt(12), ['a36f31', '71482d', 'd3ac72'], ['#5080D0', '#3860A8', '#88B0E8']),
                        R(x_ge(12), ['a36f31', 'd3ac72'], ['#C8C8D8', '#F0F0F8'])],
    # Nurse: her hair keeps its own colours (the day-22 blue hit the hair's shine); dress blue; the cap is drawn below
    'Nurse': [R('all', ['f09088', 'c86858'], ['#88B0E8', '#5880C8']), R('body', ['f88080', 'b85058'], ['#78A0E0', '#4870C0']),
              R('body', ['f8f8f8', 'b0a0b0'], ['#A8C8F0', '#7898D0']),
              R('top', ['f8f8f8', 'b0a0b0', '707098'], ['#B85058', '#702838', '#702838'])],   # her white band: under the cap
    # Spenser "use old sprite for reference": today's blue shirt and khaki trousers, white brows and beard
    # Noland: "dark brown, no hair on back of head , needs hair, dark brown pants" / "dark brown hair around back of
    # head, use old sprite for reference" (the hair on top dark brown too; more hair drawn below)
    'Noland': [R('top', ['8c4252', '603040', '451727'], [DKBROWN[1], DKBROWN[0], DKBROWN[2]]), COLOURS['Noland'][1],
               R('legs', ['b0b0d0', 'e8e8f8', '686890'], [DKBROWN[0], DKBROWN[1], DKBROWN[2]])],
    # Hoenn 128 (tuber in the water) "needs yellow tube around body" - no hat like Tuber M, ring drawn below
    'TuberMSwimming': COLOURS['TuberM'],
    # new bases (people_ow.py day 23), coloured like today's sprites and his notes
    'Boy1': [R('hair', ['404870', '302828', '5868a8'], ['#943929', '#521000', '#CD624A']),
             R('body', ['904838', 'd06038'], ['#6A6AA0', '#9C9CBD']),
             R('low', ['b07850', '705040'], ['#4E9010', '#2E5808'])],
    # Woman 1 "needs to be old lady": the HGSS old woman keeps her own white hair (an old lady; his day-21 "brown hair"
    # was for the young woman - asked on the day-24 review, brown shown there too: WOMAN1_BROWN)
    'Woman1': [R('all', ['d86848', '905848'], [BLUE4[0], BLUE4[2]])],
    'Rocker': [R('hair', ['384058', '282838', '485878'], [BLONDE4[0], BLONDE4[2], BLONDE4[1]]),
               R('body', ['c02030', '902028', '502030'], ['#E07030', '#B04820', '#702810'])],
    'Brock': [R('body', ['c86000', 'e09028', '904000'], ['#58A048', '#78C060', '#387830']),
              R('legs', ['385040'], ['#6A4024'])],
})
WOMAN1_BROWN = [R('hair', ['f8f8f8', 'c0c0d0', 'a8a0c8', '505060'], ['#A06840', '#7A4A28', '#5A3418', '#3E2410'])]
COLOURS.pop('Hiker', None)                                     # done by hiker_hat below (the hat and the shirt share colours)
COLOURS.pop('Biker', None)                                     # his hair is gone (the bald head), the mohawk is drawn
DRAWN.pop('SwimmerMLand', None)                                # the swimmer's own capped head now (people_ow.py)


# --- day-23 drawn changes -------------------------------------------------------------------------------------------
def head_anchor(f):
    """(top, cx, x0, x1) of the head: its top row, centre and sides from its first 8 rows"""
    px = f.load()
    bb = f.getbbox()
    xs = [x for y in range(bb[1], min(32, bb[1] + 8)) for x in range(32) if px[x, y][3]]
    return bb[1], (min(xs) + max(xs)) / 2.0, min(xs), max(xs)


def stamp(px, x0, y0, rows, pal):
    """draw a little picture: each character a colour from pal ('.' leaves the pixel, 'x' clears it)"""
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == '.':
                continue
            x, y = x0 + i, y0 + j
            if not (0 <= x < 32 and 0 <= y < 32):
                continue
            px[x, y] = (0, 0, 0, 0) if ch == 'x' else (hexc(pal[ch]) if isinstance(pal[ch], str) else pal[ch]) + (255,)


def reoutline(f, near=None):
    """black outline round the person again where a part was taken away: an empty pixel next to a coloured one"""
    px = f.load()
    src = f.copy().load()
    for y in range(32):
        for x in range(32):
            if src[x, y][3] or (near and not near(x, y)):
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + dx, y + dy)
                if 0 <= q[0] < 32 and 0 <= q[1] < 32 and src[q][3] and src[q][:3] != (0, 0, 0):
                    px[x, y] = (0, 0, 0, 255)
                    break
    return f


def hair_mask(f, mk, mid, light, dark):
    """paint hair where mk (a 32x32 'L' image) is set: its top edge light, its bottom edge and sides dark, the rest mid;
    a black outline where it meets empty space, its dark shade where it meets his bare head"""
    mk_img = mk
    mk = mk.load()
    px = f.load()
    src = f.copy().load()
    ys = [y for y in range(32) for x in range(32) if mk[x, y]]
    if not ys:
        return f
    low = max(ys)
    inm = lambda x, y: 0 <= x < 32 and 0 <= y < 32 and mk[x, y]
    for y in range(32):
        for x in range(32):
            if mk[x, y]:
                if not inm(x, y - 1):
                    c = light
                elif not inm(x, y + 1) or y >= low:
                    c = dark
                elif (not inm(x - 1, y) or not inm(x + 1, y)) and (x + y) % 2:
                    c = dark
                else:
                    c = mid
                px[x, y] = hexc(c) + (255,)
    for (q, ux, uy) in getattr(mk_img, 'strands', []):
        for t in (-1, -2, -3):
            x, y = int(round(q[0] + ux * t)), int(round(q[1] + uy * t))
            if inm(x, y) and inm(x, y - 1):
                px[x, y] = hexc(dark) + (255,)
    for y in range(32):
        for x in range(32):
            if mk[x, y]:
                continue
            if any(inm(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                if not src[x, y][3] or src[x, y][:3] == (0, 0, 0):
                    px[x, y] = (0, 0, 0, 255)
                elif src[x, y][:3] in SKIN:
                    px[x, y] = hexc(dark) + (255,)
    return f


def spiky_mask(f, keep, base, cx, cy, angles, every=3):
    """the hair's shape: the head (rows up to base) one pixel bigger, where keep(x, y); spikes 2 and 3 pixels long
    pointing out from (cx, cy) at every third pixel of its edge whose angle (degrees, 0 = right, 90 = up) is in
    angles"""
    import math
    px = f.load()
    head = {(x, y) for y in range(0, base + 1) for x in range(32) if px[x, y][3]}
    grown = set(head)
    for (x, y) in head:
        for dx, dy in ((1, 0), (-1, 0), (0, -1)):
            grown.add((x + dx, y + dy))
    hair = {(x, y) for (x, y) in grown if 0 <= x < 32 and 0 <= y < 32 and keep(x, y)}
    edge = [(x, y) for (x, y) in hair if any((x + dx, y + dy) not in grown for dx, dy in ((1, 0), (-1, 0), (0, -1)))]
    ang = lambda q: math.degrees(math.atan2(cy - q[1], q[0] - cx)) % 360
    edge = sorted((q for q in edge if any(lo <= ang(q) <= hi for lo, hi in angles)), key=ang)
    m = Image.new('L', (32, 32), 0)
    mp = m.load()
    for (x, y) in hair:
        mp[x, y] = 255
    strands = []
    for k, q in enumerate(edge):
        if k % every:
            continue
        a = math.radians(ang(q))
        ux, uy = math.cos(a), -math.sin(a)
        ln = 4 if (k // every) % 2 else 3
        for t in range(0, ln + 1):
            w = 1.6 if t <= 1 else (0.9 if t < ln else 0.4)
            for o in (-1, 0, 1):
                if abs(o) > w:
                    continue
                x = int(round(q[0] + ux * t - uy * o * 0.9))
                y = int(round(q[1] + uy * t + ux * o * 0.9))
                if 0 <= x < 32 and 0 <= y < 32:
                    mp[x, y] = 255
        strands.append((q, ux, uy))
    m.strands = strands
    return m


def mauville_hair(name_colour):
    """Mauville's old men, day 23: "raise back of hair higher than top of head" / "hair needs to be higher up ion the back
    of head going upright." - like today's sprite: spiky hair standing up round his bald head, its spikes pointing up and
    out above the top of his head (front: round the sides of the dome, bald down the middle and the face left clear;
    behind: the whole back of his head with spikes over the top; side: the back half of his head)"""
    mid, light, dark = {'red': ('#B83830', '#E87060', '#702020'), 'blue': ('#3860C8', '#78A0F0', '#203880'),
                        'green': ('#489840', '#88D070', '#286028'), 'pink': ('#E078A8', '#F8B0D0', '#A04870'),
                        'yellow': ('#E0C030', '#F8E880', '#987818'), 'grey': ('#888888', '#C0C0C0', '#505050'),
                        'black': ('#383840', '#585868', '#202028')}[name_colour]

    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, cx, x0, x1 = head_anchor(f)
            ft = face_top(f) if d != 1 else None
            if d == 0:
                fe = ft if ft is not None else top + 7
                keep = lambda x, y: (abs(x + 0.5 - cx) >= 4 and y <= fe + 3) or (abs(x + 0.5 - cx) >= 6 and y <= fe + 5)
                m = spiky_mask(f, keep, fe + 5, cx, top + 7, [(0, 75), (105, 180)])
            elif d == 1:
                keep = lambda x, y: True
                m = spiky_mask(f, keep, top + 11, cx, top + 7, [(0, 180)])
            else:
                fe = ft if ft is not None else top + 7
                keep = lambda x, y: x + 0.5 >= cx - 1 and y <= fe + 5
                m = spiky_mask(f, keep, fe + 5, cx - 1, top + 7, [(-1, 135)])
            hair_mask(f, m, mid, light, dark)
        return frames
    return draw


def square_glasses(frames, frame='#101018'):
    """Scott "fix glasses still wrong needs to be black squares on left and right with small line connecting them";
    PokeManiac "fix glasses use original sprite for reference": a black square over each eye (3 wide, 2 tall) joined by a
    one-pixel bridge (front); one square at the front of the face and the arm back to the ear (side)"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 1:
            continue
        e = eye_row(f)
        if e is None:
            continue
        px = f.load()
        xs = [x for x in range(32) if px[x, e][3] and px[x, e][:3] in SKIN]
        if not xs:
            continue
        if d == 0:
            cx = (xs[0] + xs[-1] + 1) // 2
            pic = ['ooo.ooo', 'oooxooo'.replace('x', '.')]
            pic = ['ooooooo', 'ooo.ooo']
            stamp(px, cx - 4, e, ['ooo', 'ooo'], {'o': frame})
            stamp(px, cx + 1, e, ['ooo', 'ooo'], {'o': frame})
            stamp(px, cx - 1, e, ['oo'], {'o': frame})
        else:
            fx = xs[0]
            stamp(px, fx, e, ['ooo', 'ooo'], {'o': frame})
            stamp(px, fx + 3, e, ['oooo'], {'o': frame})
    return frames


def helmet(colour, light, dark, stripe):
    """cyclists, day 23: "middle is too tall, and head is squished down" / "not correct" - a rounded bike helmet as wide
    as his head with a stripe down the middle (like today's), sitting over the top of his hair: the head keeps its own
    height (the helmet's top is the top of his hair, at most 9 rows above his face); the hair below its rim stays"""
    pal = {'o': '#000000', 'M': colour, 'L': light, 'D': dark, 'S': stripe}

    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, split, hx0, hx1 = head_box(f)
            px = f.load()
            ft = face_top(f) if d != 1 else None
            rim = (ft - 1) if ft is not None else top + (split - top) * 50 // 100
            row = [x for x in range(32) if px[x, rim][3]]
            if not row:
                continue
            xa, xb = row[0], row[-1]
            if d == 2:
                xb = min(xb, xa + 13)
            if d == 1:                                        # behind: as wide as his head from the front
                fw = frames[0].getbbox()
                ftop, fcx, fx0, fx1 = head_anchor(frames[0])
                c0 = (xa + xb) / 2.0
                half = min((xb - xa) / 2.0, (fx1 - fx0) / 2.0)
                xa, xb = int(round(c0 - half)), int(round(c0 + half))
            h = max(6, min(9, rim - top, int(round((xb - xa) / 2.0 + 1))))   # day 25 "more round": as tall as half wide
            yt = rim - h
            # take off the hair above the helmet and beside it (above the rim)
            for y in range(0, rim):
                for x in range(32):
                    if px[x, y][3] and px[x, y][:3] not in SKIN:
                        px[x, y] = (0, 0, 0, 0)
            w = (xb - xa) / 2.0
            c = (xa + xb) / 2.0
            for k, y in enumerate(range(yt, rim + 1)):
                t = (rim - y) / float(h)                      # 1 at the top, 0 at the rim
                half = w * max(0.0, 1 - t ** 2) ** 0.5                   # a half circle (day 25 "try making this more round")
                half = max(half, 1.5)
                a, b = int(round(c - half)), int(round(c + half))
                for x in range(a, b + 1):
                    if y == yt or x in (a, b) or y == rim:
                        ch = 'o'
                    elif y == rim - 1:
                        ch = 'D'
                    elif d != 2 and abs(x - c) < 1.0:
                        ch = 'S'
                    elif d == 2 and y == yt + 2:
                        ch = 'S'
                    elif y <= yt + 2 and x < c:
                        ch = 'L'
                    else:
                        ch = 'M'
                    px[x, y] = hexc(pal[ch]) + (255,)
            if d != 2:                                        # the stripe's highlight on top
                for x in range(int(round(c - 1)), int(round(c + 1))):
                    px[x, yt + 1] = hexc(pal['S']) + (255,)
        return frames
    return draw


def nurse_cap(frames):
    """Nurse, day 23: "hat needs to be 3D" - a real nurse's cap on top of her head (the day-22 blue only coloured her
    hair's shine): a light top, the blue front with the pink heart, a shaded band at the bottom, standing 3 rows above
    her hair"""
    pal = {'o': '#283868', 'L': '#B8D0F8', 'M': '#78A0E0', 'S': '#4870C0', 'H': '#F870A8', 'h': '#C04878'}
    FRONT = ['...ooooo...',
             '..oLLLLLo..',
             '.oLLLLLLLo.',
             'oMMMHMHMMMo',
             'oMMMHHHMMMo',
             'oSMMMhMMMSo',
             'oSSSSSSSSSo',
             '.ooooooooo.']
    BACK = ['...ooooo...',
            '..oLLLLLo..',
            '.oLLLLLLLo.',
            'oMMMMMMMMMo',
            'oMMMMMMMMMo',
            'oSMMMMMMMSo',
            'oSSSSSSSSSo',
            '.ooooooooo.']
    SIDE = ['..oooo....',
            '.oLLLLoo..',
            'oLLLLLLLo.',
            'oHMMMMMMMo',
            'ohMMMMMMMo',
            'oSMMMMMMSo',
            'oSSSSSSSSo',
            '.oooooooo.']
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, cx, x0, x1 = head_anchor(f)
        px = f.load()
        pic = (FRONT, BACK, SIDE)[d]
        x = int(round(cx - len(pic[0]) / 2.0)) + (0 if d != 2 else 0)
        stamp(px, x, top - 3, pic, pal)
    return frames


def spenser(frames, edge='#503010', wood='#A07040', flip=False):
    """Spenser, day 23: "use old sprite for reference still wrong" / "right hand needs to be on cane in each frame, and
    only left hand behind his back, use old sprite for reference" - like today's sprite: white beard, blue shirt, khaki
    trousers; the cane stands where today's does (the right of the picture from the front, the left from behind, in
    front of him from the side) with his hand on its top and his arm down to it; his other hand stays behind his back"""
    beard_c = {hexc(h) for h in ('907840', 'b8a050', '604810')}
    white = {hexc('b8a050'): hexc('#F8F8F8'), hexc('907840'): hexc('#D8D8E0'), hexc('604810'): hexc('#A8A8B8')}
    shirt = {hexc('907840'): hexc(BLUE4[0]), hexc('604810'): hexc(BLUE4[2]), hexc('493028'): hexc(BLUE4[3]),
             hexc('b8a050'): hexc(BLUE4[1])}
    khaki = {hexc('907840'): hexc('#B4A462'), hexc('604810'): hexc('#7B7341'), hexc('493028'): hexc('#5A5430'),
             hexc('902028'): hexc('#7B7341'), hexc('502030'): hexc('#5A5430'), hexc('403028'): hexc('#393918'),
             hexc('b8a050'): hexc('#C8B878')}
    sk, sh = hexc('#F8D0B8'), hexc('#D89870')
    for i, f in enumerate(frames):
        d = DIRS[i]
        px = f.load()
        bb = f.getbbox()
        top, split, hx0, hx1 = head_box(f)
        h = bb[3] - bb[1]
        beard = set()
        if d != 1:
            e = eye_row(f) or (top + 8)
            stack = [(x, y) for y in range(e + 2, bb[3]) for x in range(32) if px[x, y][3] and px[x, y][:3] in beard_c
                     and any(px[x + dx, y + dy][:3] in SKIN and px[x + dx, y + dy][3]
                             for dx, dy in ((0, -1), (1, 0), (-1, 0)) if 0 <= x + dx < 32 and 0 <= y + dy < 32)]
            stack = [q for q in stack if q[1] <= split + 2]
            while stack:
                x, y = stack.pop()
                if (x, y) in beard or not (0 <= x < 32 and 0 <= y < 32) or not px[x, y][3] or px[x, y][:3] not in beard_c:
                    continue
                beard.add((x, y))
                stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        for y in range(top, 32):
            for x in range(32):
                c = px[x, y]
                if not c[3]:
                    continue
                if (x, y) in beard:
                    px[x, y] = white[c[:3]] + (255,)
                elif y >= split - 1:
                    tab = khaki if y >= bb[1] + h * 82 // 100 else shirt
                    if c[:3] in tab:
                        px[x, y] = tab[c[:3]] + (255,)
        # the cane, the hand on it and the arm down to it
        hy = bb[1] + h * 60 // 100
        if d == 0:
            side, x = (-1, bb[0]) if flip else (1, bb[2] - 1)   # his arm's outer edge on the right of the picture
        elif d == 1:
            side, x = (1, bb[2] - 1) if flip else (-1, bb[0])
        else:
            side, x = -1, bb[0] + 1               # in front of him
        sl, sd = hexc(BLUE4[0]), hexc(BLUE4[2])
        if d == 1:                                # behind: that hand leaves his back (the other stays)
            for y in range(split, bb[3]):
                for xx in range(32):
                    if px[xx, y][3] and px[xx, y][:3] in SKIN and ((xx >= (bb[0] + bb[2]) // 2) if flip
                                                                 else (xx < (bb[0] + bb[2]) // 2)):
                        px[xx, y] = sl + (255,)
        for y in range(split - 1, hy):            # the sleeve, 2 wide, outlined outside
            put(px, x, y, sl if y < hy - 1 else sd)
            put(px, x - side, y, sd)
            put(px, x + side, y, OUT)
        cx = x + side
        for (dx, dy, c) in ((0, 0, sk), (-side, 0, sk), (0, 1, sh), (-side, 1, sh)):
            put(px, cx + dx, hy + dy, c)
        put(px, cx + side, hy, OUT)
        put(px, cx + side, hy + 1, OUT)
        put(px, cx, hy + 2, OUT)
        put(px, cx - side, hy + 2, OUT)
        put(px, cx, hy - 1, wood)
        put(px, cx, hy - 2, OUT)
        for y in range(hy + 2, bb[3] + 1):
            put(px, cx, y, edge if y > hy + 2 else wood)
    return frames


def even_heads(frames):
    """Blaine, day 23: "3 seperate heights need to be all same" - the Black-White roughneck's head is 2 rows shorter
    from behind and 3 from the side than from the front: those heads are made as tall as the front one (a row of the
    crown copied upwards), so all three directions stand the same height"""
    tops = [frames[k].getbbox()[1] for k in (0, 1, 2)]
    want = sorted(tops)[1]
    for i, f in enumerate(frames):
        d = DIRS[i]
        n = tops[d] - want                                 # > 0: grow the crown by n rows, < 0: take -n rows off it
        if n == 0:
            continue
        top = f.getbbox()[1]
        src = f.copy()
        px = f.load()
        cut = top + 3                                      # a crown row
        if n > 0:
            for y in range(0, cut + 1):
                for x in range(32):
                    px[x, max(0, y - n)] = src.getpixel((x, y))
            for k in range(n):
                for x in range(32):
                    px[x, cut - k] = src.getpixel((x, cut))
        else:
            m = -n
            for y in range(cut, -1, -1):
                for x in range(32):
                    px[x, y] = src.getpixel((x, y - m)) if y - m >= 0 else (0, 0, 0, 0)
    return frames


def mohawk_only(frames, skin='#F7CFB6', shade='#CF966F'):
    """Biker, day 23: "remove this part of hair should only be Mohawk for hair" / "needs to be only mohawk not back hair" -
    only the pink mohawk down the middle of his head stays: the rest of his hair above his face is bare head, his long
    hair beside and below it goes (front, side) and the back of his head is bare down to his neck (behind)"""
    pink = {hexc('#F090C0'), hexc('#C06090')}
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        ft = face_top(f) if d != 1 else None
        cx = (x0 + x1 + 1) // 2
        hair = set()
        for y in range(top, split):
            for x in range(32):
                c = px[x, y]
                if c[3] and c[:3] not in SKIN and c[:3] != (0, 0, 0) and (lum(c[:3]) < 170 or c[:3] in pink):
                    if c[:3] in pink or c[:3] in {hexc(h) for h in ('b88888', '805058', '987078', '604048', '583848',
                                                                       'a07880', '785060')}:
                        hair.add((x, y))
        cut = []
        for (x, y) in hair:
            keep = (abs(x - cx) <= 1) if d != 2 else (y <= top + 2)
            if keep:
                continue
            below = ft is not None and y >= ft
            if below:
                px[x, y] = (0, 0, 0, 0)
                cut.append((x, y))
            else:
                px[x, y] = hexc(skin) + (255,)
        reoutline(f, near=lambda x, y: any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in cut))
    return frames


def bigger_circle(frames, white='#F8F8F8', grey='#C8C8D8'):
    """Fisher, day 23: "bigger circle on top of head" - the white circle on top of his red hat, 6 wide and 3 tall"""
    pic = ['.gwwg.', 'gwwwwg', '.gwwg.']
    for i, f in enumerate(frames):
        top, cx, x0, x1 = head_anchor(f)
        px = f.load()
        stamp(px, int(round(cx - 3)), top + 1, pic, {'w': white, 'g': grey})
    return frames


def bald_top(frames, skin='#E0A890', shade='#D09078', light='#F0C0A8',
             hair=('b0b0a8', '909080', 'd0c8d8', '707068', 'e8e8f8')):
    """Man 1, day 23: "make bald spot bigger" - bald over the whole top of his head (front: the middle 8 columns down to
    3 rows above his eyes; behind: the top half; side: the front two thirds of the top), hair left round the sides"""
    hair = {hexc(h) for h in hair}
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        ft = face_top(f) if d != 1 else None
        last = (ft - 1) if ft is not None else top + (split - top) * 45 // 100
        for y in range(top, last + 1):
            xs = [x for x in range(32) if px[x, y][3] and px[x, y][:3] in hair]
            if not xs:
                continue
            a, b = xs[0], xs[-1]
            if d == 0 or d == 1:
                inset = 1 if y < top + 3 else 2
                cols = range(a + inset, b - inset + 1)
            else:
                cols = range(a, a + (b - a) * 2 // 3 + 1)
            for x in cols:
                if px[x, y][:3] in hair:
                    edge = x in (cols[0], cols[-1]) or y == last
                    px[x, y] = hexc(shade if edge else (light if y <= top + 1 and x < (a + b) // 2 else skin)) + (255,)
    return frames


def hair_round_back(colour, light, dark):
    """Noland, day 23: "no hair on back of head, needs hair" / "dark brown hair around back of head, use old sprite for
    reference" - like today's: dark brown hair round the sides of his head (front: 2 columns each side down to his ears),
    the whole back of his head (behind) and the back half (side), under the hair already on top"""
    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, split, x0, x1 = head_box(f)
            h = split - top
            px = f.load()
            src = f.copy().load()
            for y in range(top + h * 20 // 100, top + h * 80 // 100):
                xs = [x for x in range(32) if src[x, y][3] and src[x, y][:3] in SKIN]
                if not xs:
                    continue
                if d == 0:
                    pick = [x for x in xs if x <= xs[0] + 1 or x >= xs[-1] - 1]
                elif d == 1:
                    pick = xs
                else:
                    mid = (xs[0] + xs[-1]) // 2
                    pick = [x for x in xs if x >= mid]
                for x in pick:
                    edge = x in (xs[0], xs[-1])
                    px[x, y] = hexc(dark if edge or y >= top + h * 74 // 100 else (light if y == top + h * 20 // 100
                                                                                     else colour)) + (255,)
        return frames
    return draw


def slick_right(frames, grey='#B0B0B8', light='#D8D8E0', dark='#787880'):
    """Contest judge, day 23: "grey hair with slick to right side hair" - like today's: his hair combed over to the right
    of the picture: a parting line on the left of the top of his head and the hair swept down past his right temple
    (front), swept back into a point behind his head (side), combed lines to the right (behind)"""
    pal = {'o': '#000000', 'G': grey, 'L': light, 'D': dark}
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, cx, x0, x1 = head_anchor(f)
        px = f.load()
        if d == 0:
            # parting: a dark line 2 left of the centre, then the hair falls to the right beyond the head's edge
            for y in range(top + 1, top + 4):
                put(px, int(cx) - 2, y, dark)
            for y in range(top, top + 3):
                put(px, int(cx) - 1, y, light)
            stamp(px, x1 - 1, top + 2, ['GLo.', 'GGGo', 'GGGo', 'GGDo', 'GDo.', 'Do..'], pal)
        elif d == 1:
            for k in range(3):
                for t in range(4):
                    put(px, int(cx) - 3 + k * 3 + t, top + 2 + t, light if t == 0 else grey)
        else:
            stamp(px, x1 - 2, top + 1, ['LGo.', 'GGGo', 'GGGGo', 'GGGDo', 'GGDo.', 'GDo..'], pal)
    return frames


def long_hair_back(frames):
    """Rooftop sale woman, day 23 ("fix this" on her long hair behind): the hair hangs down her back in the hair's own
    colours, narrowing to a rounded end, outlined only at its sides (day 22 drew a flat outlined box)"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 0:
            continue
        top, split, x0, x1 = head_box(f)
        bb = f.getbbox()
        px = f.load()
        hair = [px[x, y][:3] for y in range(top, split) for x in range(32)
                if px[x, y][3] and px[x, y][:3] not in SKIN and px[x, y][:3] != (0, 0, 0)]
        if not hair:
            continue
        main = max(set(hair), key=hair.count)
        darker = tuple(max(0, v * 7 // 10) for v in main)
        lighter = tuple(min(255, v + 40) for v in main)
        cx = (bb[0] + bb[2]) // 2 if d == 1 else x1 - 3
        widths = (6, 6, 6, 5, 4, 2) if d == 1 else (4, 4, 3, 2)
        for k, w in enumerate(widths):
            y = split - 1 + k
            a = cx - w // 2
            for x in range(a, a + w):
                put(px, x, y, darker if x in (a, a + w - 1) or k == len(widths) - 1 else (lighter if x == a + 1 else main))
            put(px, a - 1, y, OUT)
            put(px, a + w, y, OUT)
        y = split - 1 + len(widths)
        a = cx - widths[-1] // 2
        for x in range(a, a + widths[-1]):
            put(px, x, y, OUT)
    return frames


def swim_cap(frames, white='#F0F0F8', light='#FFFFFF', grey='#B8B8C8', strap='#686878', lens='#78B8E8'):
    """Swimmer (land), day 23: "fix cap, use old sprite for reference." - like today's: a white swim cap fitting his head
    (no brown hair showing under it from behind), goggles on the front of the cap"""
    hairs = {hexc(h) for h in ('805038', '603028', 'b87050', '504030')}
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        ft = face_top(f) if d != 1 else None
        for y in range(top, split + 2):
            for x in range(32):
                c = px[x, y]
                if c[3] and (c[:3] in hairs or c[:3] in {hexc('#E0E0E8'), hexc('#F8F8F8'), hexc('#B0B0C0')}):
                    l = lum(c[:3]) if c[:3] in hairs else lum(c[:3]) / 2
                    px[x, y] = hexc(light if y <= top + 1 else (white if y < (ft or split) - 2 else grey)) + (255,)
        if ft is not None:
            g = ft - 2
            xs = [x for x in range(32) if px[x, g][3]]
            if xs:
                for x in range(xs[0] + 1, xs[-1]):
                    put(px, x, g, strap)
                if d == 0:
                    cx = (xs[0] + xs[-1] + 1) // 2
                    for x in (cx - 3, cx - 2, cx + 1, cx + 2):
                        put(px, x, g, lens)
                else:
                    put(px, xs[0] + 1, g, lens)
                    put(px, xs[0] + 2, g, lens)
    return frames


def back_band(frames):
    """Kanto black belt, day 23: "fix back of hair" - from behind, the hair below his band was the old sprite's black (it
    was black hair): there it is his dirty blonde hair's dark shade now, only the outer outline stays black; the band's
    white knot and tails stay"""
    for i, f in enumerate(frames):
        if DIRS[i] != 1:
            continue
        top, split, x0, x1 = head_box(f)
        px = f.load()
        src = f.copy().load()
        for y in range(top + 6, split + 4):
            for x in range(1, 31):
                if src[x, y][3] and src[x, y][:3] == (0, 0, 0) and all(
                        src[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = hexc(D_DARK if (x + y) % 3 else D_DARKEST) + (255,)
    return frames


def teala_hair(frames, blue='#3048A0'):
    """Teala, day 23: "wrong bottom of hair color" / "all of hair needs to be blue, its not blue on the bottom half" - the
    hair's darkest shade (784040) is also the outline of her face; every 784040 pixel not touching her skin is hair"""
    dk = hexc('#784040')
    for f in frames:
        px = f.load()
        src = f.copy().load()
        for y in range(32):
            for x in range(32):
                if src[x, y][3] and src[x, y][:3] == dk:
                    near = any(0 <= x + dx < 32 and 0 <= y + dy < 32 and src[x + dx, y + dy][3] and
                               src[x + dx, y + dy][:3] in SKIN for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    if not near:
                        px[x, y] = hexc(blue) + (255,)
    return frames


def hiker_hat(frames):
    """Hiker, day 23: "top of shirt is pink, needs to be blue" - his hat and his shirt are the same colours in the
    Black-White sprite: the hat is the patch of them joined to the top of his head (pink), every other one is shirt
    (blue)"""
    cols = {hexc(h) for h in ('a08030', 'c0a048', '686030', '504028')}
    band = {hexc(h) for h in ('d86838', '985030')}
    pink = table(['a08030', 'c0a048', '686030', '504028'], PINK)
    blue = table(['a08030', 'c0a048', '686030', '504028'], BLUE)
    for f in frames:
        px = f.load()
        bb = f.getbbox()
        seen = set()
        stack = [(x, y) for y in range(bb[1], bb[1] + 3) for x in range(32) if px[x, y][3] and px[x, y][:3] in cols]
        while stack:
            x, y = stack.pop()
            if (x, y) in seen or not (0 <= x < 32 and 0 <= y < 32):
                continue
            c = px[x, y]
            if not c[3] or not (c[:3] in cols or c[:3] in band) or y > bb[1] + 9:
                continue
            seen.add((x, y))
            stack += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        for y in range(32):
            for x in range(32):
                c = px[x, y][:3]
                if px[x, y][3] and c in cols:
                    px[x, y] = (pink if (x, y) in seen else blue)[c] + (255,)
    return frames


def crest(colour, light, dark):
    """Biker, day 23 ("needs to be only mohawk not back hair"): on the bald head (people_ow.py HEAD_SWAP), a full pink
    mohawk crest like today's - 5 wide down the middle of his head, rising 3 rows above it to a point (front and back,
    down to the back of his neck from behind), a row of spikes along the top of his head from the side"""
    pal = {'o': '#000000', 'M': colour, 'L': light, 'D': dark}
    FRONT = ['...o...', '..oLo..', '.oLMMo.', 'oLLMMDo', 'oLLMMDo', 'oLMMMDo', 'oLMMDDo', '.oMMDo.', '..oDo..']
    BACK = FRONT[:5] + ['oLMMMDo'] * 5 + ['.oMMDo.', '..oDo..']

    def draw(frames):
        for i, f in enumerate(frames):
            d = DIRS[i]
            top, cx, x0, x1 = head_anchor(f)
            px = f.load()
            if d == 2:
                for k, x in enumerate(range(int(cx) - 3, x1 - 1)):
                    tip = top - (3 if k % 2 == 0 else 1)
                    put(px, x, tip, OUT)
                    for y in range(tip + 1, top + 3):
                        put(px, x, y, light if y == tip + 1 else (dark if y == top + 2 else colour))
            else:
                stamp(px, int(round(cx - 3.5)), top - 3, FRONT if d == 0 else BACK, pal)
        return frames
    return draw


DRAWN.update({
    'Hipster': mauville_hair('red'), 'Bard': mauville_hair('blue'), 'Trader': mauville_hair('green'),
    'Storyteller': mauville_hair('pink'), 'Giddy': mauville_hair('yellow'), 'UnusedMauvilleOldMan1': mauville_hair('grey'),
    'UnusedMauvilleOldMan2': mauville_hair('black'),
    'Scott': chain(hawaiian, square_glasses), 'PokeManiacFrlg': square_glasses,
    'CyclingTriathleteM': helmet('#50A048', '#78C070', '#306828', '#A8E098'),
    'CyclingTriathleteF': helmet('#E880A8', '#F8B0C8', '#B05078', '#F8D8E8'),
    'Nurse': chain(nurse_cap), 'Spenser': spenser, 'Blaine': even_heads, 'Fisher': bigger_circle,
    # Biker: the bald roughneck's head on the motorcyclist (people_ow.py HEAD_SWAP), the pink mohawk down its middle
    'Biker': crest('#F090C0', '#F8B8D8', '#C06090'),
    'Man1': bald_top, 'Noland': hair_round_back(DKBROWN[0], DKBROWN[1], DKBROWN[2]), 'ContestJudge': slick_right,
    'RooftopSaleWoman': chain(apron(), long_hair_back), 'BlackBeltFrlg': back_band,
    'Teala': teala_hair, 'Hiker': hiker_hat, 'TuberMSwimming': tube('#F8D030', '#C8A020', waist=True),
})



# --- day 24: Brennan 2026-12-08 17:01, his red boxes on the day-24 review ("overlook the review"); each rule quotes him -
PINK3 = ['#E878A0', '#B05078', '#F8A8C8']
BROWN3 = ['#7A4A28', '#5A3418', '#A06840', '#3E2410']
YELLOW_P = ['#E8C030', '#B89020', '#F0D860', '#A08018']                 # "yellow pants"
lower = lambda pct: (lambda x, y, fi, bb: y < bb[1] + (bb[3] - bb[1]) * pct // 100)
for _n, _r in {
    'NinjaBoy': [R('top', ['504030', '382020', '706040'], PINK3)],                                # "pink hair"
    # Woman 1: "dirty blonde hair" (the later of your two notes: question 1 had said white - asked again)
    'Woman1': [R('hair', ['f8f8f8', 'c0c0d0', 'a8a0c8', '505060'], [D_LIGHT, D_MAIN, D_DARK, D_DARKEST])],
    'PokefanM': [R('legs', ['404058'], ['#D8B028'])],                                          # "yellow pants"
    # Woman 4 and 5: "should have no hat, only her hair, remove headset as well." - the visor and headset in her hair's
    # colours (and the visor's point off the side view, hiding_visor below)
    'Woman4': [R('top', ['e8e8f8', 'd0c8e8', 'a8a8d8', '484868', '70b8c8', 'd85060'],
                 ['#684838', '#684838', '#472c23', '#302828', '#472c23', '#472c23'])],
    'Woman5': [R('low', ['a8a8d8', 'e8e8f8', 'd0c8e8', '484868'], [YELLOW_P[0], YELLOW_P[2], YELLOW_P[2], YELLOW_P[3]]),
               R('top', ['e8e8f8', 'd0c8e8', 'a8a8d8', '484868', '70b8c8', 'd85060'],
                 ['#784040', '#784040', '#583010', '#481818', '#583010', '#583010']),
               R('body', ['a8a8d8', 'e8e8f8', 'd0c8e8'], ['#B83040', '#D85060', '#D85060'])],        # "red shirt"
    # Hex Maniac "black hair, black shirt, purple pants"
    'HexManiac': [R('low', ['b8b8d8', 'e8e8f8', '303050', '4b4775'], ['#6A4088', '#8A58A8', '#4A2868', '#6A4088']),
                  R('all', ['5c445c', '754d82', '383040'], ['#383840', '#585868', '#202028']),
                  R('body', ['b8b8d8', 'e8e8f8', '808090', '687088'], ['#383840', '#585868', '#282830', '#383840'])],
    'RunningTriathleteF': [R(lower(82), ['505060', '383840', '707888', '282830'], BROWN3)],    # "brown hair"
    'ReporterF': [R('top', ['a8c8d8', '7098b0', '385870'], ['#606070', '#404048', '#282830'])],     # "remove headband"
    'MartEmployee': [R('hair', ['888890', 'c0c0c8', '505060'], [D_MAIN, D_LIGHT, D_DARK])],  # "dirty blonde hair"
    'RooftopSaleWoman': [R('hair', ['888890', 'c0c0c8', '505060'], [D_MAIN, D_LIGHT, D_DARK])],
    'Sidney': [R('low', ['603838', '202028'], ['#C89818', '#A88010'])],                           # "yellow pants."
    # Anabel "bottom of hair is not same color as other hair": its purple ends and the light purple shine made pink
    'Anabel': [R('top', ['bc8ffe'], ['#F8B8D8']), R('chest', ['503d6c', '654d88'], ['#A05078', '#C06890'])],
    'Woman1Frlg': [R('hair', ['805038', '603028', 'b87050'], [D_MAIN, D_DARK, D_LIGHT])],     # "dirty blonde hair"
    'Bill': [R('hair', ['a07850', '604840', 'd0a070'], [D_MAIN, D_DARK, D_LIGHT])],           # "dirty blonde hair"
    # Nurse "bright pink hair" (her white band under the cap pink too)
    'Nurse': [R('top', ['f8f8f8', 'b0a0b0', '707098', 'b85058', 'f88080'],
                ['#F8A0C0', '#F070A0', '#F070A0', '#F8A0C0', '#F8A0C0']),
              R('all', ['702838', '502818'], ['#F070A0', '#C04878'])],
}.items():
    COLOURS[_n] = _r + [r for r in COLOURS.get(_n, []) if not (_n == 'Nurse' and r is COLOURS['Nurse'][-1])]
# Noland "artist hat needs to be red" (day 23 had made the beret dark brown with his hair)
COLOURS['Noland'] = [R('top', ['8c4252', '603040', '451727'], ['#E85848', '#C83030', '#882020'])] + COLOURS['Noland'][1:]
# new bases (people_ow.py day 24)
COLOURS['MrFuji'] = [R('all', ['88a858', '608040', '303820'], ['#9A8858', '#706038', '#403020'])]
COLOURS['ProfOak'] = [R('hair', ['e8e8f8', 'c0c0c8', '888888', '606060'], [D_MAIN, D_LIGHT, D_DARK, D_DARKEST]),
                      R('all', ['5878a8', '304870'], ['#E8E8F0', '#A8A8B8'])]         # today's white lab coat
COLOURS['Boy1'] = [R('hair', ['505850', '303038', '808868'], ['#943929', '#521000', '#CD624A']),
                   R('low', ['486888', '4898b0'], ['#2E5808', '#4E9010']),
                   R('body', ['803848', '582828', 'c05070'], ['#6A6AA0', '#4A4A7B', '#9C9CBD'])]
COLOURS.pop('Captain', None)                                   # HGSS's captain: white already, beard his own


def bald_brown(frames):
    """Man 1 "change hair color to brown" / "brown hair": the ring of hair round his bald patch brown (today's)"""
    tab = table(['b0b0a8', '909080', 'd0c8d8', '707068', 'e8e8f8'], ['#A06840', '#7A4A28', '#C08858', '#5A3418', '#C08858'])
    for f in frames:
        top, split, x0, x1 = head_box(f)
        px = f.load()
        for y in range(top, split + 1):
            for x in range(32):
                c = px[x, y]
                if c[3] and c[:3] in tab:
                    px[x, y] = tab[c[:3]] + (255,)
    return frames


def hiding_visor(frames):
    """Woman 4 and 5, side view: the visor's point sticking up off the front of her head goes - the top of her head is
    round (as wide as her head at the face, as tall as it was), the visor's edge lines inside her hair are hair"""
    for i, f in enumerate(frames):
        if DIRS[i] != 2:
            continue
        px = f.load()
        bb = f.getbbox()
        ft = next((y for y in range(bb[1], bb[3]) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in SKIN) >= 2), None)
        if ft is None:
            continue
        xs = [x for x in range(32) if px[x, ft - 1][3]]
        cx, rx = (xs[0] + xs[-1]) / 2.0, (xs[-1] - xs[0]) / 2.0
        top = bb[1] + 1
        ry = ft - 1 - top
        cy = ft - 1
        cols = [px[x, y][:3] for y in range(top, ft) for x in range(32) if px[x, y][3] and px[x, y][:3] != (0, 0, 0)]
        main = max(set(cols), key=cols.count)
        dark_line = min(set(cols), key=lambda c: sum(c))
        for y in range(0, ft - 1):
            for x in range(32):
                inside = ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2 <= 1.0
                if not inside:
                    px[x, y] = (0, 0, 0, 0)
                elif not px[x, y][3] or px[x, y][:3] in ((0, 0, 0), dark_line):
                    px[x, y] = main + (255,)
        reoutline(f)
    return frames


def straw_brim(frames, light='#E8C858', mid='#B89030', dark='#816522'):
    """Bug catchers "needs to be a straw hat that circles around the head": the hat gets a brim all the way round, 2
    pixels wider than the hat each side (front and back) and front and back from the side, light on top, dark under"""
    hat = {hexc(h) for h in ('b89030', 'e8c858', '816522', 'f89828')}
    for i, f in enumerate(frames):
        top, split, x0, x1 = head_box(f)
        px = f.load()
        rows = [y for y in range(top, split) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in hat) >= 8]
        if not rows:
            continue
        yb = max(rows)
        xs = [x for x in range(32) if px[x, yb][3]]
        a, b = min(xs) - 2, max(xs) + 2
        for x in range(a, b + 1):
            outside = x < min(xs) or x > max(xs)
            if outside:
                put(px, x, yb - 2, OUT)
                put(px, x, yb + 1, OUT)
            put(px, x, yb - 1, light if a < x < b else OUT)
            put(px, x, yb, dark if a < x < b else OUT)
    return frames


def dark_hair_ends(hair_dark):
    """Black belt "bottom of hair is black needs to be brown like rest of hair": black pixels inside his hair (all
    their neighbours hair or black, none skin) are hair"""
    def draw(frames):
        for f in frames:
            top, split, x0, x1 = head_box(f)
            px = f.load()
            src = f.copy().load()
            for y in range(top, split):
                for x in range(1, 31):
                    if not (src[x, y][3] and src[x, y][:3] == (0, 0, 0)):
                        continue
                    nb = [src[x + dx, y + dy] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                    if all(q[3] for q in nb) and not any(q[:3] in SKIN for q in nb) and \
                            sum(1 for q in nb if q[:3] != (0, 0, 0)) >= 2:
                        px[x, y] = hexc(hair_dark) + (255,)
        return frames
    return draw


def white_circle(frames):
    """Fisherman "needs medium white circle on top of hat middle of it" (like the Fisher's)"""
    return bigger_circle(frames)


def grey_back_hair(frames):
    """Artist "should be grey hair flowing from the back of head": grey hair round the sides and back of his head
    under his beret (as Noland's), hanging a little lower at the back"""
    return hair_round_back('#A8A8B0', '#D0D0D8', '#707078')(frames)


def buzzcut(frames):
    """Scott "hair needs to be buzzcut, reference original sprite for this": like his Emerald sprite - short round hair
    on top, his forehead showing under it (front and side), smooth (no strands) and darker than his skin"""
    hair = {hexc('#C8A070'), hexc('#E0C090'), hexc('#987048')}
    main, light, dark = hexc('#B08850'), hexc('#C8A070'), hexc('#7A5A38')     # short tan hair, darker than skin
    sk, sh = hexc('#F8D0B8'), hexc('#D89870')
    for i, f in enumerate(frames):
        d = DIRS[i]
        px = f.load()
        ft = face_top(f)
        e = eye_row(f) if d != 1 else None
        stop = (e - 4) if e is not None else (ft if ft is not None else 20)
        # forehead: the hair over it, from three rows above the eyes down, is skin
        if e is not None:
            xs = [x for x in range(32) if px[x, e + 1][3] and px[x, e + 1][:3] in SKIN]
            if xs:
                for y in range(e - 4, e):
                    inset = max(0, e - 2 - y)
                    for x in range(xs[0] + inset, xs[-1] + 1 - inset):
                        c = px[x, y]
                        if c[3] and (c[:3] in hair or c[:3] == (0, 0, 0)) and c[:3] not in SKIN:
                            px[x, y] = (sh if x in (xs[0] + inset, xs[-1] - inset) else sk) + (255,)
        # smooth: strands (dark lines inside) are hair; light on the top two hair rows, dark on the lowest at the sides
        hair |= {main, light, dark}
        ys = [y for y in range(32) for x in range(32) if px[x, y][3] and px[x, y][:3] in hair]
        if not ys:
            continue
        t, bot = min(ys), max(ys)
        for y in range(t, bot + 1):
            for x in range(32):
                if px[x, y][3] and px[x, y][:3] in hair:
                    side = not (px[x - 1, y][3] and px[x - 1, y][:3] in hair) or \
                        not (px[x + 1, y][3] and px[x + 1, y][:3] in hair)
                    px[x, y] = (light if y <= t + 1 and not side else (dark if side or y == bot else main)) + (255,)
    return frames


def bowtie(frames, red='#D83030', dark='#901818'):
    """Contest judge "needs red bowtie.": a red bow tie under his chin (front; a corner of it from the side)"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 1:
            continue
        px = f.load()
        ft = face_top(f)
        if ft is None:
            continue
        chin = max(y for y in range(ft, 32) if any(px[x, y][3] and px[x, y][:3] in SKIN
                                                   for x in range(32)) and y < ft + 8)
        xs = [x for x in range(32) if px[x, chin][3] and px[x, chin][:3] in SKIN]
        cx = (xs[0] + xs[-1] + 1) // 2 if xs else 16
        if d == 0:
            stamp(px, cx - 3, chin + 1, ['RR.RR', 'RRDRR', 'RR.RR'], {'R': red, 'D': dark})
        else:
            stamp(px, xs[0] if xs else cx, chin + 1, ['RD', 'RR'], {'R': red, 'D': dark})
    return frames


def mirror_s_arms(frames):
    """Blaine "hands need to be down by side." / "hands need to be down at his sides like the other frames": in the
    standing front frame his left arm was raised to his face; that side is his other side mirrored (arm down)"""
    f = frames[0]
    bb = f.getbbox()
    src = f.copy().load()
    px = f.load()
    c = (bb[0] + bb[2] - 1) / 2.0
    for y in range(bb[1], bb[3]):
        for x in range(bb[0] - 1, int(c)):
            mx = int(round(2 * c - x))
            px[x, y] = src[mx, y] if 0 <= mx < 32 else (0, 0, 0, 0)
    return frames


def wide_gba(frames):
    """GBA kid "make GBA cube wider as if hes playing it, reference original sprite.": a Game Boy Advance held in both
    hands, 10 wide with its green screen (front); from the side the one he holds out already shows"""
    pal = {'o': '#000000', 'P': '#7858C8', 'L': '#9880E0', 'G': '#98E078', 'g': '#58A048'}
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d != 0:
            continue
        px = f.load()
        bb = f.getbbox()
        h = bb[3] - bb[1]
        y = bb[1] + h * 70 // 100
        if d == 0:
            cx = (bb[0] + bb[2]) // 2
            stamp(px, cx - 5, y, ['.oooooooo.', 'oLPGGGGPLo', 'oPPgGGgPPo', '.oooooooo.'], pal)

    return frames


def spenser_hand_on_top(frames):
    """Spenser, day 24: "their only needs to be one hand behind his back being his right hand, the left hand needs to be
    on top of the cane in each frame" - the cane stays where it is (his left hand); his hand now sits ON its top (the
    cane starts under his hand), a 3x2 hand with its outline; his right hand stays behind his back"""
    sk, sh = hexc('#F8D0B8'), hexc('#D89870')
    wood = {hexc('#A07040'), hexc('#503010')}
    for i, f in enumerate(frames):
        px = f.load()
        cane = [(x, y) for y in range(32) for x in range(32) if px[x, y][3] and px[x, y][:3] in wood]
        if not cane:
            continue
        xs = {}
        for x, y in cane:
            xs[x] = xs.get(x, 0) + 1
        cx = max(xs, key=xs.get)
        ys = [y for x, y in cane if x == cx]
        ct = min(ys)
        # the cane's top 3 rows become the hand gripping it
        for y in range(ct - 2, ct + 2):
            for x in range(cx - 1, cx + 2):
                put(px, x, y, (0, 0, 0))
        for (dx, dy, c) in ((-1, -1, sk), (0, -1, sk), (1, -1, sh), (-1, 0, sh), (0, 0, sk), (1, 0, sh)):
            put(px, cx + dx, ct + dy, c)
        put(px, cx, ct + 1, '#A07040')
        if DIRS[i] == 1:
            # from behind: only his right hand (your right) on his back - the left one there goes (it is on the cane)
            bb = f.getbbox()
            mid = (bb[0] + bb[2]) // 2
            hand = {hexc('#784040'), sk, sh}
            body = [y for y in range(32) if px[mid, y][3] and px[mid, y][:3] in {hexc('#3A6898'), hexc('#5A8BBD')}]
            for y in range(min(body), max(body) + 1):
                row = [x for x in range(cx + 2, mid) if px[x, y][3]]
                for x in row:
                    if px[x, y][:3] in hand:
                        nx = next((q for q in range(x + 1, mid + 1) if px[q, y][:3] not in hand), mid)
                        px[x, y] = px[nx, y]
    return frames


def long_hair_back2(frames):
    """long hair down the back (Rooftop sale woman: "fix 3rd frame sprite" / "3 frame body looks off"; trainer tower
    man: "long hair down back"): behind, the hair hangs down the middle of the back; from the side it hangs behind the
    back of the head (3 wide, over the back edge of the body), never across the body"""
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 0:
            continue
        top, split, x0, x1 = head_box(f)
        bb = f.getbbox()
        px = f.load()
        hair = [px[x, y][:3] for y in range(top, top + 6) for x in range(32)
                if px[x, y][3] and px[x, y][:3] not in SKIN and px[x, y][:3] != (0, 0, 0)]
        if not hair:
            continue
        main = max(set(hair), key=hair.count)
        darker = tuple(max(0, v * 7 // 10) for v in main)
        lighter = tuple(min(255, v + 40) for v in main)
        if d == 1:
            cx = (bb[0] + bb[2]) // 2
            widths = (6, 6, 6, 5, 4, 2)
        else:
            # the back of her head where it meets her neck (not a bun sticking out above it)
            hx = max(x for y in range(split - 3, split) for x in range(32) if px[x, y][3])
            cx = hx - 2
            widths = (3, 3, 3, 2)
        for k, w in enumerate(widths):
            y = split - 2 + k
            a = cx - w // 2
            for x in range(a, a + w):
                put(px, x, y, darker if x in (a, a + w - 1) or k == len(widths) - 1 else (lighter if x == a + 1 else main))
            put(px, a - 1, y, OUT) if d == 1 else None
            put(px, a + w, y, OUT)
        y = split - 2 + len(widths)
        a = cx - widths[-1] // 2
        for x in range(a, a + widths[-1]):
            put(px, x, y, OUT)
    return frames


DRAWN.update({
    'Man1': chain(bald_top, bald_brown), 'Woman4': hiding_visor, 'Woman5': hiding_visor,
    'BugCatcher': straw_brim, 'BugCatcherFrlg': straw_brim, 'BlackBelt': dark_hair_ends('#6A4024'),
    'Fisherman': white_circle, 'Artist': grey_back_hair, 'Scott': chain(hawaiian, buzzcut, square_glasses),
    'ContestJudge': chain(slick_right, bowtie), 'Blaine': chain(even_heads, mirror_s_arms), 'GBAKid': wide_gba,
    'Spenser': chain(spenser, spenser_hand_on_top), 'RooftopSaleWoman': chain(apron(), long_hair_back2),
    'TrainerTowerDude': long_hair_back2,
})



# --- day 25: Brennan 2026-12-08 18:57, his red boxes on the day-25 review ("overlook review"); each rule quotes him ---
SENT = '#FF00FF'                                     # a headset pixel to be filled from what is around it
HEADSET = ['70b8c8', 'd85060', 'd0c8e8', '383838']
W5 = COLOURS['Woman5']
# Woman 4: "dirty blonde" and both: "the headphone is still on the front of her face needs removed"
head17 = lambda x, y, fi, bb: y < bb[1] + 17          # her head down to the chin (the headset's cord too)
COLOURS['Woman4'] = [R(head17, HEADSET, [SENT] * 4),
                     R('top', ['e8e8f8', 'a8a8d8', '484868'], [D_MAIN, D_DARK, D_DARKEST]),
                     R('top', ['684838', '472c23', '302828'], [D_MAIN, D_DARK, D_DARKEST])] + COLOURS['Woman4'][1:]
COLOURS['Woman5'] = [W5[0], R(head17, HEADSET, [SENT] * 4),
                     R('top', ['e8e8f8', 'a8a8d8', '484868'], ['#784040', '#583010', '#481818']), W5[2]] + W5[3:]
# Link receptionist "bottom hair is brown needs to be green": the last brown in her hair
COLOURS['LinkReceptionist'] = [R('top', ['cf9265', 'a86e48', '8a5a38'], ['#90D890', '#40A048', '#287030'])] + \
    COLOURS['LinkReceptionist']


def fill_sentinel(frames):
    """the headset's pixels take the colour of what is next to them (her hair, her face, her shirt), from the outside
    in; one with only background round it goes"""
    sent = hexc(SENT)
    for f in frames:
        px = f.load()
        peeled = []
        while True:                                   # the ear cups and cord at her edge go (outlined again below)
            edge = [(x, y) for y in range(32) for x in range(32) if px[x, y][3] and px[x, y][:3] == sent and any(
                not (0 <= x + dx < 32 and 0 <= y + dy < 32) or not px[x + dx, y + dy][3] or
                (px[x + dx, y + dy][:3] == (0, 0, 0) and any(not (0 <= x + dx + ex < 32 and 0 <= y + dy + ey < 32) or
                 not px[x + dx + ex, y + dy + ey][3] for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            if not edge:
                break
            for q in edge:
                px[q] = (0, 0, 0, 0)
                peeled.append(q)
        for y in range(32):                           # outline pixels left standing alone out there go too
            for x in range(32):
                if px[x, y][3] and px[x, y][:3] == (0, 0, 0) and any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in peeled):
                    if not any(0 <= x + dx < 32 and 0 <= y + dy < 32 and px[x + dx, y + dy][3] and
                               px[x + dx, y + dy][:3] not in ((0, 0, 0), sent) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        px[x, y] = (0, 0, 0, 0)
        reoutline(f, near=lambda x, y: any(abs(x - a) <= 1 and abs(y - b) <= 1 for a, b in peeled))
        for _ in range(12):
            todo = [(x, y) for y in range(32) for x in range(32) if px[x, y][3] and px[x, y][:3] == sent]
            if not todo:
                break
            src = f.copy().load()
            for x, y in todo:
                nb = [src[x + dx, y + dy][:3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                      if 0 <= x + dx < 32 and 0 <= y + dy < 32 and src[x + dx, y + dy][3]
                      and src[x + dx, y + dy][:3] not in (sent, (0, 0, 0))]
                if nb:
                    px[x, y] = max(set(nb), key=nb.count) + (255,)
        for x, y in [(x, y) for y in range(32) for x in range(32) if px[x, y][3] and px[x, y][:3] == sent]:
            px[x, y] = (0, 0, 0, 0)
    return frames


def slit_eyes(frames):
    """Woman 4 and 5 "eyes need to be fixed, you made them brown, they need to be black up and down slits, reference old
    sprite with this": her eye rows are face again, with a black slit 1 wide and 2 tall for each eye (two from the
    front, one from the side), as Emerald's"""
    sk = hexc('#F8D0B8')
    for i, f in enumerate(frames):
        d = DIRS[i]
        if d == 1:
            continue
        px = f.load()
        ft = face_top(f) if d == 0 else next((y for y in range(32) if sum(
            1 for x in range(32) if px[x, y][3] and px[x, y][:3] in SKIN) >= 2), None)
        if ft is None:
            continue
        xs = [x for x in range(32) if px[x, ft + 2][3] and px[x, ft + 2][:3] in SKIN]
        if not xs:
            continue
        x0, x1 = xs[0], xs[-1]
        for y in (ft, ft + 1):
            for x in range(x0 + 1, x1):
                if px[x, y][3] and px[x, y][:3] not in SKIN:
                    px[x, y] = sk + (255,)
        for ex in ((x0 + 2, x1 - 2) if d == 0 else (x0 + 2,)):
            for y in (ft, ft + 1):
                px[ex, y] = (0, 0, 0, 255)
    return frames


def straw_hat(frames, light='#E8C858', mid='#C8A040', dark='#816522'):
    """Bug catchers, day 25 "try and fix this differently" (day 24: "needs to be a straw hat that circles around the
    head"): the brim is a ring round the crown - an oval 3 pixels wider than the hat each side, its back half behind
    the crown and its front half over his forehead, outlined, light behind and darker at the front edge; the cap's peak
    goes under it"""
    hat = {hexc(h) for h in ('b89030', 'e8c858', '816522', 'f89828')}
    for i, f in enumerate(frames):
        top, split, x0, x1 = head_box(f)
        px = f.load()
        rows = [y for y in range(top, split) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in hat) >= 8]
        if not rows:
            continue
        crown = max(rows, key=lambda y: sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in hat))
        xs = [x for x in range(32) if px[x, crown][3] and px[x, crown][:3] in hat]
        cx = (xs[0] + xs[-1]) / 2.0
        rx = (xs[-1] - xs[0]) / 2.0 + 3
        cy = max(rows) - 1
        ry = 1.6
        inside = lambda x, y: ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (ry + 0.5)) ** 2 <= 1.0
        src = f.copy().load()
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(32):
                if not (0 <= y < 32) or not inside(x, y):
                    continue
                edge = not all(inside(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                if y < cy:                                       # the back of the brim: behind the crown
                    if src[x, y][3] and src[x, y][:3] in hat:
                        continue
                    if src[x, y][3] and not edge and src[x, y][:3] != (0, 0, 0):
                        continue
                    c = OUT if edge else hexc(light)
                else:
                    c = OUT if edge else (hexc(dark) if not inside(x, y + 1) or y >= cy + ry - 0.5 else hexc(mid))
                px[x, y] = c + (255,)
    return frames


def back_hair_dark(hair):
    """Black belt from behind, day 25 "bottom of hair needs to be brown like the top": the black at the bottom of his hair
    (inside his head, not its outline) is hair"""
    def draw(frames):
        for i, f in enumerate(frames):
            if DIRS[i] != 1:
                continue
            top, split, x0, x1 = head_box(f)
            px = f.load()
            src = f.copy().load()
            for y in range(top, split):
                for x in range(1, 31):
                    if src[x, y][3] and src[x, y][:3] == (0, 0, 0) and all(
                            0 <= y + dy < 32 and src[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        px[x, y] = hexc(hair) + (255,)
        return frames
    return draw


def glasses_up(frames):
    """Scott "glasses look to be falling off, put in the middle of his face.": the glasses one row higher, over his eyes"""
    for i, f in enumerate(frames):
        if DIRS[i] == 1:
            continue
        px = f.load()
        src = f.copy().load()
        g = hexc('#101018')
        pts = [(x, y) for y in range(32) for x in range(32) if src[x, y][3] and src[x, y][:3] == g]
        if not pts:
            continue
        under = {}
        for x, y in pts:
            if (x, y + 1) not in pts:
                under[(x, y)] = src[x, y - 1] if src[x, y - 1][:3] != g else (248, 208, 184, 255)
        for x, y in pts:
            px[x, y - 1] = src[x, y]
        bottom = max(y for x, y in pts)
        for x, y in pts:
            if y == bottom or (x, y + 1) not in pts:
                px[x, y] = hexc('#F8D0B8') + (255,) if src[x, y + 1][:3] in SKIN or src[x, y + 1][3] == 0 else src[x, y + 1]
    return frames


def bowtie_right(frames):
    """Contest judge "move bowtie to the right a little to make it more in the middle.": one pixel to your right"""
    red, dark = hexc('#D83030'), hexc('#901818')
    for i, f in enumerate(frames):
        if DIRS[i] != 0:
            continue
        px = f.load()
        src = f.copy().load()
        pts = [(x, y) for y in range(32) for x in range(32) if src[x, y][3] and src[x, y][:3] in (red, dark)]
        if not pts:
            continue
        left = min(x for x, y in pts)
        for x, y in sorted(pts, reverse=True):
            px[x + 1, y] = src[x, y]
        for y in {y for x, y in pts}:
            row = [x for x, yy in pts if yy == y]
            if min(row) == left:
                px[left, y] = src[left - 1, y] if src[left - 1, y][3] else src[left + 1, y]
    return frames


def wider_beret(frames):
    """Noland "make the hat wider.": the red beret one pixel wider each side, on every row but its top"""
    beret = {hexc('#E85848'), hexc('#C83030'), hexc('#882020')}
    for i, f in enumerate(frames):
        px = f.load()
        src = f.copy().load()
        ys = [y for y in range(32) if any(src[x, y][3] and src[x, y][:3] in beret for x in range(32))]
        if not ys:
            continue
        for y in ys[1:]:
            xs = [x for x in range(32) if src[x, y][3] and src[x, y][:3] in beret]
            a, b = xs[0], xs[-1]
            for x, out_x in ((a, a - 1), (b, b + 1)):
                if 0 <= out_x < 32:
                    px[out_x, y] = hexc('#882020') + (255,)
                if 0 <= 2 * out_x - x < 32 and (not src[2 * out_x - x, y][3] or src[2 * out_x - x, y][:3] == (0, 0, 0)
                                                 or src[2 * out_x - x, y][:3] not in SKIN):
                    px[2 * out_x - x, y] = (0, 0, 0, 255)
        top = ys[0]
        xs = [x for x in range(32) if px[x, top + 1][3] and px[x, top + 1][:3] in beret]
        for x in range(xs[0], xs[-1] + 1):
            if not px[x, top][3]:
                px[x, top] = (0, 0, 0, 255)
    return frames


def spenser_back_arm(frames):
    """Spenser from behind, day 25 "remove this arm": his left sleeve hanging down his back (his left hand is on the
    cane) is his back's blue"""
    back = hexc('#3A6898')
    arm = {hexc('#5A8BBD'), hexc('#1E3E68'), hexc('#784040'), (0, 0, 0)}
    for i, f in enumerate(frames):
        if DIRS[i] != 1:
            continue
        px = f.load()
        bb = f.getbbox()
        mid = (bb[0] + bb[2]) // 2
        body = [y for y in range(32) if px[mid, y][3] and px[mid, y][:3] in {back, hexc('#1E3E68')}]
        if not body:
            continue
        y0 = min(body) + 1
        src = f.copy().load()
        for y in range(y0, max(body) + 1):
            row = [x for x in range(32) if src[x, y][3] and src[x, y][:3] in (back, hexc('#5A8BBD'))]
            if not row:
                continue
            for x in range(min(row), mid):
                c = src[x, y]
                if not c[3] or c[:3] not in arm:
                    continue
                if c[:3] == (0, 0, 0) and any(not src[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    continue
                px[x, y] = back + (255,)
    return frames


DRAWN.update({
    'Woman4': chain(fill_sentinel, hiding_visor, slit_eyes), 'Woman5': chain(fill_sentinel, hiding_visor, slit_eyes),
    'BugCatcher': straw_hat, 'BugCatcherFrlg': straw_hat,
    'BlackBelt': chain(DRAWN['BlackBelt'], back_hair_dark('#6A4024')),
    'Scott': chain(DRAWN['Scott'], glasses_up), 'ContestJudge': chain(DRAWN['ContestJudge'], bowtie_right),
    'Noland': chain(DRAWN['Noland'], wider_beret), 'Spenser': chain(DRAWN['Spenser'], spenser_back_arm),
})



# --- day 26: Brennan 2026-12-08 19:37, his red boxes on the day-26 review ("overlook the review") ------------------
# Woman 4 "not all hair is same collor, fix it.": her hair's own shading and the old visor in the same few blondes
COLOURS['Woman4'] = [COLOURS['Woman4'][0],
                     R('top', ['e8e8f8', 'a8a8d8', '484868'], [D_MAIN, '#928A50', D_DARK]),
                     R('top', ['684838', '472c23', '302828'], [D_MAIN, '#928A50', D_DARK])] + COLOURS['Woman4'][3:]


def face_side_fill(frames):
    """Woman 4 and 5, day 26: Woman 4 front "this needs to be fixed." (bits of the headset's outline left by her right
    cheek) and Woman 5 side "this needs to be filled in" (a hole in her hair behind her eye): black pixels with hair or
    face on both sides (left and right, or up and down) become what is round them"""
    for i, f in enumerate(frames):
        if DIRS[i] == 1:
            continue
        px = f.load()
        top, split, x0, x1 = head_box(f)
        for _ in range(2):
            src = f.copy().load()
            for y in range(top + 2, split + 2):
                for x in range(1, 31):
                    if not (src[x, y][3] and src[x, y][:3] == (0, 0, 0)):
                        continue
                    pairs = [((x - 1, y), (x + 1, y)), ((x, y - 1), (x, y + 1))]
                    for a, b in pairs:
                        ca, cb = src[a], src[b]
                        if ca[3] and cb[3] and ca[:3] != (0, 0, 0) and cb[:3] != (0, 0, 0):
                            px[x, y] = ca if ca[:3] in SKIN and cb[:3] in SKIN else (cb if cb[:3] not in SKIN else ca)
                            break
    return frames


def helmet_back_line(frames):
    """Cycling triathlete M from behind, day 26 "dont like this the black line": the black line under his helmet that
    reached out past it on both sides is gone - only as wide as the helmet"""
    for i, f in enumerate(frames):
        if DIRS[i] != 1:
            continue
        px = f.load()
        green = {hexc(h) for h in ('#50A048', '#78C070', '#306828', '#A8E098')}
        top, split, hx0, hx1 = head_box(f)
        ys = [y for y in range(top, split) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in green) >= 6]
        if not ys:
            continue
        rim = max(ys)
        xs = [x for x in range(32) if px[x, rim][3] and px[x, rim][:3] in green]
        a, b = xs[0], xs[-1]
        for y in (rim + 1, rim + 2):
            row = [x for x in range(32) if px[x, y][3]]
            if not row:
                continue
            for x in row:
                if (x < a - 1 or x > b + 1) and px[x, y][:3] == (0, 0, 0):
                    below = px[x, y + 1] if y + 1 < 32 else (0, 0, 0, 0)
                    px[x, y] = (0, 0, 0, 0) if not below[3] else below
        # the second black row under it is his hair (one outline row under the helmet, not a thick band)
        hair = [px[x, y][:3] for y in (rim + 3, rim + 4) for x in range(32)
                if px[x, y][3] and px[x, y][:3] != (0, 0, 0) and px[x, y][:3] not in SKIN]
        if hair:
            main = max(set(hair), key=hair.count)
            y = rim + 2
            row = [x for x in range(32) if px[x, y][3]]
            for x in row[1:-1]:
                if px[x, y][:3] == (0, 0, 0):
                    px[x, y] = main + (255,)
    return frames


def glasses_right(frames):
    """Scott, day 26 "glasses are still to far to the left needs to be more centered on face.": one pixel to your right"""
    g = hexc('#101018')
    for i, f in enumerate(frames):
        if DIRS[i] != 0:
            continue
        px = f.load()
        src = f.copy().load()
        pts = [(x, y) for y in range(32) for x in range(32) if src[x, y][3] and src[x, y][:3] == g]
        if not pts:
            continue
        for x, y in sorted(pts, reverse=True):
            px[x + 1, y] = src[x, y]
        for y in {y for x, y in pts}:
            left = min(x for x, yy in pts if yy == y)
            nb = src[left - 1, y]
            px[left, y] = hexc('#F8D0B8') + (255,) if nb[:3] in SKIN or not nb[3] else nb
    return frames


def noland_look(frames):
    """Noland, day 26 "reference the original sprite, this just doesnt look like him and needs fixing.": like his
    Emerald sprite - a big flat red beret wider than his head (1 pixel over each side), sitting low on it with his dark
    brown hair showing under it at the sides, and a blue bib over his white shirt (front; its edge from the side)"""
    beret = {hexc('#E85848'), hexc('#C83030'), hexc('#882020')}
    L, M, D = hexc('#E85848'), hexc('#C83030'), hexc('#882020')
    for i, f in enumerate(frames):
        d = DIRS[i]
        px = f.load()
        bys = [y for y in range(32) if any(px[x, y][3] and px[x, y][:3] in beret for x in range(32))]
        if not bys:
            continue
        yt, yb = bys[0], bys[-1]
        for y in range(0, yb + 1):                    # the old beret (and the outline round it) goes
            for x in range(32):
                if px[x, y][3] and (px[x, y][:3] in beret or px[x, y][:3] == (0, 0, 0)):
                    px[x, y] = (0, 0, 0, 0)
        hrow = [x for y in range(yb + 1, yb + 4) for x in range(32) if px[x, y][3]]
        hx0, hx1 = min(hrow), max(hrow)
        cx = (hx0 + hx1) / 2.0
        rx = (hx1 - hx0) / 2.0 + 1
        top, bot = yt, yb
        H = bot - top
        for y in range(top, bot + 1):
            t = (bot - 1 - y) / float(H)
            half = rx * max(0.0, 1 - max(0.0, t) ** 2) ** 0.5 if y < bot else rx - 1
            half = max(half, 2.5)
            a, b = int(round(cx - half)), int(round(cx + half))
            for x in range(a, b + 1):
                if not (0 <= x < 32 and 0 <= y < 32):
                    continue
                if y == top or x in (a, b) or y == bot:
                    c = OUT
                elif y >= bot - 1:
                    c = D
                elif (x - cx) < -half * 0.2 and y <= top + 2:
                    c = L
                else:
                    c = M
                px[x, y] = c + (255,)
        if y + 1 < 32:                                # the rows above the beret are clear
            pass
        # the blue bib (front) / its front edge (side)
        if d == 1:
            continue
        bb = f.getbbox()
        shirt = {hexc(h) for h in ('f8f8f8', 'd8d8e0', 'b0b0c0', 'e8e8f8', 'b0b0d0', '888898')}
        rows = [y for y in range(bot + 6, 32) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in shirt) >= 3]
        if not rows:
            continue
        r0, r1 = rows[0], rows[-1]
        if d == 0:
            mid = (bb[0] + bb[2] - 1) / 2.0
            for y in range(r0, r1 + 1):
                for x in range(int(mid - 3), int(mid + 4)):
                    if px[x, y][3] and px[x, y][:3] in shirt:
                        edge = x in (int(mid - 3), int(mid + 3))
                        px[x, y] = hexc('#485890' if edge or y == r1 else '#6878B0') + (255,)
        else:
            for y in range(r0 + 1, r1 + 1):
                xs = [x for x in range(32) if px[x, y][3] and px[x, y][:3] in shirt]
                for x in xs[:2]:
                    px[x, y] = hexc('#6878B0' if x == xs[0] + 1 else '#485890') + (255,)
    return frames


DRAWN.update({
    'Woman4': chain(fill_sentinel, hiding_visor, face_side_fill, slit_eyes),     # (the eyes after the filling)
    'Woman5': chain(fill_sentinel, hiding_visor, face_side_fill, slit_eyes),
    'CyclingTriathleteM': chain(DRAWN['CyclingTriathleteM'], helmet_back_line),
    'Scott': chain(DRAWN['Scott'], glasses_right),
    'ContestJudge': chain(slick_right, bowtie),       # "the tie is too bulky i like the before tie": day 25's tie back
    'Noland': chain(hair_round_back(DKBROWN[0], DKBROWN[1], DKBROWN[2]), noland_look),
})



# --- day 27: Brennan 2026-12-08 20:31 (day-27 review): Woman 4 and 5 "there is a gap on the right of her head." -------
def earcup_mirror(frames):
    """where the headset's ear cup was taken off, the side of her head had a dent (facing you: on your right) or a bump
    of filled-in hair (from behind: on your left). That side's outer four columns, from her eyebrows to her chin, are
    now the other side's, mirrored; from the side the hole where the ear cup was is her hair"""
    f0 = frames[0]
    ft0 = face_top(f0)
    top0 = f0.getbbox()[1]
    for i, f in enumerate(frames):
        d = DIRS[i]
        px = f.load()
        bb = f.getbbox()
        if ft0 is None:
            continue
        y0, y1 = ft0 - 3 + (bb[1] - top0), ft0 + 4 + (bb[1] - top0)
        if d in (0, 1):
            hx = [x for y in range(bb[1], bb[1] + 6) for x in range(32) if px[x, y][3]]
            c2 = min(hx) + max(hx)                    # twice the middle
            src = f.copy().load()
            for y in range(y0, y1 + 1):
                row = [x for x in range(32) if src[x, y][3]]
                if not row:
                    continue
                if d == 0:                            # your right from your left
                    good = [x for x in row if 2 * x < c2]
                    edge = min(good) if good else None
                    if edge is None:
                        continue
                    for x in range(32):
                        if 2 * x > c2:
                            mx = c2 - x
                            if mx < edge + 4 and 0 <= mx < 32:
                                px[x, y] = src[mx, y]
                else:                                 # from behind: your left from your right
                    good = [x for x in row if 2 * x > c2]
                    edge = max(good) if good else None
                    if edge is None:
                        continue
                    for x in range(32):
                        if 2 * x < c2:
                            mx = c2 - x
                            if mx > edge - 4 and 0 <= mx < 32:
                                px[x, y] = src[mx, y]
        else:
            for _ in range(3):
                src = f.copy().load()
                for y in range(y0, y1 + 1):
                    for x in range(1, 31):
                        if src[x, y][3]:
                            continue
                        lft = [q for q in range(max(0, x - 3), x) if src[q, y][3]]
                        rgt = [q for q in range(x + 1, min(32, x + 4)) if src[q, y][3]]
                        if lft and rgt:
                            hair = [src[q, y] for q in range(x + 1, min(32, x + 6)) if src[q, y][3] and
                                    src[q, y][:3] != (0, 0, 0) and src[q, y][:3] not in SKIN]
                            if hair:
                                px[x, y] = hair[0]
    for f in frames:                                  # outline pixels left standing alone (nothing coloured next to them)
        px = f.load()
        for _ in range(2):
            src = f.copy().load()
            for y in range(32):
                for x in range(32):
                    if src[x, y][3] and src[x, y][:3] == (0, 0, 0) and not any(
                            0 <= x + dx < 32 and 0 <= y + dy < 32 and src[x + dx, y + dy][3] and
                            src[x + dx, y + dy][:3] != (0, 0, 0) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        px[x, y] = (0, 0, 0, 0)
    return frames


DRAWN.update({
    'Woman4': chain(fill_sentinel, hiding_visor, earcup_mirror, face_side_fill, slit_eyes),
    'Woman5': chain(fill_sentinel, hiding_visor, earcup_mirror, face_side_fill, slit_eyes),
})



# Noland, day 27 "face looks too scrunched, hat doesnt look like a artist hat anymore": a real artist's beret - puffy,
# drooping over one side, a little stalk on top, one pixel wider than his head each side - sitting where his old beret
# sat (its band on the same row), so his face is its full height again; the bib and his hair stay
BERET_FRONT = ['........ooo........',
               '.....oooLMooo......',
               '...ooLLLMMMMMMoo...',
               '..oLLLMMMMMMMMMMo..',
               '.oLLMMMMMMMMMMMMMo.',
               'oLMMMMMMMMMMMMMMMDo',
               '.oDDDDDDDDDDDDDDDo.',
               '..ooooooooooooooo..']
BERET_SIDE = ['......ooo........',
              '....ooLMoooo.....',
              '..ooLLMMMMMMoo...',
              '.oLLMMMMMMMMMMo..',
              'oLMMMMMMMMMMMMMo.',
              'oMMMMMMMMMMMMMMDo',
              '.oDDDDDDDDDDDDDo.',
              '..ooooooooooooo..']


def noland_beret(frames):
    beret = {hexc('#E85848'), hexc('#C83030'), hexc('#882020')}
    pal = {'o': '#000000', 'L': '#E85848', 'M': '#C83030', 'D': '#882020'}
    for i, f in enumerate(frames):
        d = DIRS[i]
        px = f.load()
        bys = [y for y in range(32) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in beret) >= 3]
        if not bys:
            continue
        yb = bys[-1]
        if d == 1 or d == 0:
            pass
        for y in range(0, yb + 2):                    # the big flat one goes (and its outline)
            for x in range(32):
                if px[x, y][3] and (px[x, y][:3] in beret or px[x, y][:3] == (0, 0, 0)):
                    px[x, y] = (0, 0, 0, 0)
        hrow = [x for y in range(yb + 2, yb + 5) for x in range(32) if px[x, y][3]]
        cx = (min(hrow) + max(hrow)) / 2.0
        pic = BERET_SIDE if d == 2 else BERET_FRONT
        w = len(pic[0])
        x0 = int(round(cx - (w - 1) / 2.0)) + (1 if d == 2 else 0)
        # his face a row taller: the row under the old beret is the face's top row again (a forehead), the beret
        # one row higher
        for x in range(32):
            px[x, yb + 1] = px[x, yb + 2]
        stamp(px, x0, yb - (len(pic) - 1), pic, pal)
        reoutline(f, near=lambda x, y: y > yb - 2 and y < yb + 4)
    return frames


_old_noland = noland_look


def noland_look2(frames):
    frames = _old_noland(frames)                      # (its bib and hair; its flat beret is replaced next)
    return noland_beret(frames)


DRAWN['Noland'] = chain(hair_round_back(DKBROWN[0], DKBROWN[1], DKBROWN[2]), noland_look2)



# --- day 28: Brennan 2026-12-08 20:54 ("overlook.") ---------------------------------------------------------------
# Woman 4 "bottom color of hair is stil wrong": the ends of her hair (below the old headset rows) were still brown
COLOURS['Woman4'] = [R(lambda x, y, fi, bb: y < bb[1] + (17 if DIRS[fi] == 1 else 16), ['472c23', '302828'],
                       ['#928A50', D_DARK])] + COLOURS['Woman4']


def noland_outfit(frames):
    """Noland "still doesnt look like Noland research into how his sprite is supposed to be": his Emerald look (Pokemon
    Wiki: a puffy crimson cap, short spiky brown hair, a long white sleeveless coat worn open over a black sleeveless
    top, black trousers with a belt, red shoes, grey gloves) - the bib black, the sleeves bare arms with grey gloves,
    the coat's tails white down the sides of his legs, trousers black, shoes red"""
    blk, blk2, blk3 = hexc('#383840'), hexc('#202028'), hexc('#505060')
    red, red2 = hexc('#C83030'), hexc('#882020')
    skin, skin2 = hexc('#F8D0B8'), hexc('#D89870')
    glove, glove2 = hexc('#B0B0B8'), hexc('#787880')
    white = hexc('#E8E8F0')
    shirt = {hexc(h) for h in ('f8f8f8', 'd8d8e0', 'b0b0c0', '888898', '686890', 'e8e8f8', 'b0b0d0')}
    bib = {hexc('6878b0'): blk, hexc('485890'): blk2}
    pants = {hexc('5a3420'): blk, hexc('3e2214'): blk2, hexc('7a4a2c'): blk3}
    shoes = {hexc('451727'), hexc('603040')}
    for i, f in enumerate(frames):
        d = DIRS[i]
        px = f.load()
        bb = f.getbbox()
        B = bb[3] - 1
        src = f.copy().load()
        for y in range(bb[1], bb[3]):
            for x in range(32):
                c = src[x, y]
                if not c[3]:
                    continue
                k = c[:3]
                if y >= B - 1 and (k in shoes or k in shirt or k in bib or k in pants):
                    px[x, y] = (red if k not in (hexc('451727'),) else red2) + (255,)
                elif k in shoes and y >= B - 3:
                    px[x, y] = red2 + (255,)
                elif k in pants and y >= B - 6:              # (his hair is the same browns: only below the waist)
                    px[x, y] = pants[k] + (255,)
                elif k in bib and B - 10 <= y:
                    px[x, y] = bib[k] + (255,)
        # bare arms and grey gloves: the outermost two coloured pixels of each torso row, and the hands below them
        torso = [y for y in range(B - 9, B - 3) if sum(1 for x in range(32) if src[x, y][3] and src[x, y][:3] in shirt) >= 3]
        if d in (0, 1) and torso:
            for y in torso:
                row = [x for x in range(32) if px[x, y][3] and px[x, y][:3] != (0, 0, 0)]
                if len(row) < 8:
                    continue
                for x in row[:2] + row[-2:]:
                    if px[x, y][:3] in shirt:
                        px[x, y] = (skin2 if x in (row[0], row[-1]) else skin) + (255,)
            for y in range(max(torso), B - 1):
                row = [x for x in range(32) if px[x, y][3] and px[x, y][:3] != (0, 0, 0)]
                if len(row) < 6:
                    continue
                for x in row[:2] + row[-2:]:
                    if px[x, y][:3] in SKIN:
                        px[x, y] = (glove2 if x in (row[0], row[-1]) else glove) + (255,)
            # the coat's tails: white down the outside of his legs, from the belt to the knees
            mid = (bb[0] + bb[2] - 1) / 2.0
            for y in range(max(torso) + 1, B - 2):
                for x in range(32):
                    if px[x, y][3] and px[x, y][:3] in (blk, blk2, blk3) and 3.5 <= abs(x - mid) <= 5.5:
                        px[x, y] = white + (255,)
        elif d == 2:
            for y in range(B - 10, B - 3):
                for x in range(32):
                    if px[x, y][3] and px[x, y][:3] in SKIN and any(
                            px[x + dx, y][3] and px[x + dx, y][:3] in shirt for dx in (-1, 1) if 0 <= x + dx < 32):
                        pass
            hands = [(x, y) for y in range(B - 8, B - 2) for x in range(32) if px[x, y][3] and px[x, y][:3] in SKIN]
            for x, y in hands:
                if y >= B - 7:
                    px[x, y] = glove + (255,)
            for y in range(B - 10, B - 3):
                for x in range(32):
                    if px[x, y][3] and px[x, y][:3] in shirt and x <= bb[0] + 3 and y <= B - 7:
                        px[x, y] = skin + (255,)
    return frames


DRAWN['Noland'] = chain(DRAWN['Noland'], noland_outfit)



def noland_tufts(frames):
    """...and his spiky hair flaring out under the cap at both sides, as on his Emerald sprite (from the side: at the back)"""
    beret = {hexc('#E85848'), hexc('#C83030'), hexc('#882020')}
    pal = {'o': '#000000', 'H': DKBROWN[0], 'h': DKBROWN[2]}
    LEFT = ['oo..', 'oHHo', '.oo.']
    RIGHT = ['..oo', 'oHHo', '.oo.']
    for i, f in enumerate(frames):
        d = DIRS[i]
        px = f.load()
        ys = [y for y in range(32) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in beret) >= 3]
        if not ys:
            continue
        run = [ys[0]]
        for y in ys[1:]:                              # (the cap's rows only - his shoes are red too)
            if y == run[-1] + 1:
                run.append(y)
        band = run[-1] + 1                            # the cap's outline row
        y0 = band + 1
        row = [x for x in range(32) if px[x, y0][3]]
        if not row:
            continue
        L, Rr = row[0], row[-1]
        if d != 2:
            stamp(px, L - 2, y0, LEFT, pal)
        stamp(px, Rr - 1, y0, RIGHT, pal)
    return frames


DRAWN['Noland'] = chain(DRAWN['Noland'], noland_tufts)



# --- day 29: Brennan 2026-12-08 21:10 ("overlook reviewe") --------------------------------------------------------
def woman4_side_fix(frames):
    """Woman 4 from the side: "one black spot needs fixed." (a 2x2 black block in her hair behind her face) and "clothes
    are wrong color" (the headset's cord and mic left dark grey and pink on her chest): the block is hair, the cord and
    mic her red top, as from the front"""
    red = hexc('#B83040')
    for i, f in enumerate(frames):
        if DIRS[i] != 2:
            continue
        px = f.load()
        top, split, x0, x1 = head_box(f)
        src = f.copy().load()
        hair = {hexc(h) for h in ('928A50', 'A89A58', '7B7341', '5A5430', 'CDB86A')}
        for y in range(top + 2, split + 3):
            for x in range(1, 31):
                if src[x, y][:3] != (0, 0, 0) or not src[x, y][3]:
                    continue
                nb = [src[x + dx, y + dy] for dx in (-2, -1, 1, 2) for dy in (-1, 0, 1)
                      if 0 <= x + dx < 32 and 0 <= y + dy < 32]
                inside = all(src[x + dx, y][3] for dx in (-1, 1)) and all(src[x, y + dy][3] for dy in (-1, 1))
                hn = [q for q in nb if q[3] and q[:3] in hair]
                if inside and len(hn) >= 3 and not any(q[3] and q[:3] in SKIN for q in
                                                       (src[x - 1, y], src[x, y - 1], src[x, y + 1])):
                    px[x, y] = max(set(q[:3] for q in hn), key=[q[:3] for q in hn].count) + (255,)
        for y in range(split - 1, 32):
            for x in range(32):
                if px[x, y][3] and px[x, y][:3] in (hexc('383838'), hexc('D85060')):
                    px[x, y] = red + (255,)
    return frames


DRAWN['Woman4'] = chain(DRAWN['Woman4'], woman4_side_fix)



# Noland, day 29 "research into this sprite, it still looks wrong and not good.": a new base (people_ow.py: the B2W2
# scientist's long white coat, the Pokemon Breeder's puffy red cap and brown hair). From the research: the cap plain
# crimson (the breeder's white ball badge off), a black top under the open white coat (his blue shirt and tie and the
# breeder's green collar black), red shoes, grey gloves
COLOURS['Noland'] = [
    R(lambda x, y, fi, bb: y < bb[1] + 12, ['e8e8f8', 'c0c0d0'], ['#D85850', '#B83830']),
    R('all', ['38700e', '305000', '304870', '5878a8'], ['#383840', '#202028', '#202028', '#383840']),
    R(lambda x, y, fi, bb: y >= bb[3] - 2, ['282840', '484860'], ['#C83030', '#882020'])]


def grey_gloves(frames):
    """...his hands in grey gloves (the skin at the ends of his sleeves)"""
    g1, g2 = hexc('#B0B0B8'), hexc('#787880')
    for i, f in enumerate(frames):
        px = f.load()
        bb = f.getbbox()
        B = bb[3] - 1
        for y in range(B - 9, B - 2):
            row = [x for x in range(32) if px[x, y][3] and px[x, y][:3] != (0, 0, 0)]
            if len(row) < 4:
                continue
            for x in row[:2] + row[-2:]:
                if px[x, y][:3] in SKIN:
                    px[x, y] = (g2 if px[x, y][:3] in (hexc('d89870'), hexc('d8a078')) else g1) + (255,)
    return frames


def open_coat(frames):
    """...and his coat open over the black top from the front: the middle of his chest black down to his belt"""
    coat = {hexc(h) for h in ('e8e8f8', 'b8b8d8', '9898a0', '808090', '6b6b8d')}
    blk, blk2 = hexc('#383840'), hexc('#202028')
    for i, f in enumerate(frames):
        if DIRS[i] != 0:
            continue
        px = f.load()
        bb = f.getbbox()
        B = bb[3] - 1
        mid = (bb[0] + bb[2] - 1) / 2.0
        for y in range(B - 9, B - 3):
            for x in range(int(mid - 1.5), int(mid + 2.5)):
                if px[x, y][3] and px[x, y][:3] in coat:
                    px[x, y] = (blk2 if abs(x - mid) > 1 else blk) + (255,)
    return frames


DRAWN['Noland'] = chain(open_coat, grey_gloves)


# --- day 31: Brennan 2026-12-08 21:37 ("overlook"), the day-30 boxes: new bases for Woman 4, Anabel, Tucker, Greta,
# Lucy and Brandon (people_ow.py); their old colour rules and drawn parts were for the old bases, so they start over
for _n in ('Woman4', 'Anabel', 'Tucker', 'Greta', 'Lucy', 'Brandon'):
    COLOURS.pop(_n, None)
    DRAWN.pop(_n, None)

# Woman 4 on the HGSS woman: her olive hair (today's sprite) and a pink dress with a blue neckline (today's blue)
COLOURS['Woman4'] = [R('all', ['c89030', '987028', '785830', '503818'], ['#B4A462', '#928A50', '#7B7341', '#4A4420']),
                     R('all', ['7848b8', '603870', '403050'], ['#E07888', '#B85068', '#803848']),
                     R('chest', ['d06080', 'a84868'], ['#5A8BBD', '#3A6A9C'])]
# the Frontier Brains, from Brennan's art (21:44): Anabel lilac hair, a white jacket, lilac trousers
COLOURS['Anabel'] = [R('head', ['509888', '386860'], ['#9080D0', '#6050A0']),   # lilac eyes
                     R('top', ['d0a070', 'a07850', '604840', '605030'], ['#D8C8F8', '#B0A0E0', '#7868B0', '#7868B0']),
                     R('all', ['509888', '386860'], ['#F0F0F8', '#C0C0D8']),
                     R('legs', ['383028', '605030'], ['#6858A0', '#9888C8'])]
# Tucker: purple hair, the gold circlet, a purple vest, white trousers, light skin
COLOURS['Tucker'] = [R('all', ['585080', '303050'], ['#9060C0', '#603890']),
                     R('all', ['c09888', '905848', '705040', '503030'], ['#F8D0B8', '#D89870', '#B07850', '#784040']),
                     R('all', ['e8e0a8', 'b0a868'], ['#B078D8', '#8050B0']),
                     R('all', ['e880a0', 'a05878'], ['#F0F0F8', '#C0C0D8'])]
# Greta: a blonde bob (day-31 box "Bottom of hair is not the same color": the hair's darkest rows down to its ends
# blonde too, 'hair' zone not 'top'), a black jacket, blue trousers
COLOURS['Greta'] = [R('hair', ['805848', '584040', '403030', '372424'], ['#F8E890', '#E8C850', '#B89028', '#806010']),
                    R('all', ['e0d070', 'b8a028', 'a08008'], ['#585860', '#404048', '#282830']),
                    R('chest', ['c0c0d0', '707078', '383838'], ['#E85898', '#B83070', '#802050']),   # the pink stripe
                    R('all', ['c0c0d0', '707078', '383838'], ['#58B8F0', '#3088D0', '#205890'])]
# Lucy: black hair, a purple crop top, black trousers
COLOURS['Lucy'] = [R('all', ['c0d0d0', '98a8b0', '708080', '405050'], ['#585860', '#404048', '#303038', '#18181C']),
                   R('all', ['f0c828', 'e09800', 'c08000'], ['#A880E0', '#8860C0', '#6040A0']),
                   R('legs', ['e8e8f8', 'b0b0c0', '303048'], ['#383840', '#282830', '#282830'])]   # black trousers
# Brandon: green fatigues; hair grey-green like the art (day-31 answer 2 "B" and box "Hair color needs fixed, look at
# the picture and match his hair color to it."; was dark brown, his day-22 note)
COLOURS['Brandon'] = [R(lambda x, y, fi, bb: y < bb[1] + (bb[3] - bb[1]) * 70 // 100, ['bd6b52', '844a29', '523131'], ['#A8B098', '#889078', '#586C68']),   # day 31: the art's grey-green
                      R('all', ['80c058', '388000', '305000', 'c05070', '803848'],
                        ['#88C858', '#58A030', '#387018', '#58A030', '#387018']),
                      R(lambda x, y, fi, bb: y < bb[1] + (bb[3] - bb[1]) * 76 // 100, ['844a29', 'bd6b52'],
                        ['#387018', '#58A030']),   # (his collar from behind: green, not brown)
                      R('legs', ['844a29', '523131', 'bd6b52'], ['#282830', '#284810', '#58A030'])]   # black belt
#D31END


def _rows(f):
    px = f.load()
    return px, f.getbbox()


def gold_circlet(frames):
    """Tucker's gold circlet: a gold band across his forehead, on the hair just above his face (front and side)"""
    gold, gd = hexc('#E8C030'), hexc('#A88010')
    for i, f in enumerate(frames):
        if DIRS[i] == 1:
            continue
        px = f.load()
        ft = face_top(f)
        if ft is None:
            continue
        y = ft - 1
        xs = [x for x in range(32) if px[x, ft][3] and px[x, ft][:3] in SKIN]
        if not xs:
            continue
        for x in range(xs[0] - 1, xs[-1] + 2):
            if px[x, y][3] and px[x, y][:3] != (0, 0, 0):
                px[x, y] = (gd if x in (xs[0] - 1, xs[-1] + 1) else gold) + (255,)
    return frames


def boots(colours):
    """boots: the person's bottom two coloured rows (feet) in these colours"""
    c1, c2 = hexc(colours[0]), hexc(colours[1])

    def run(frames):
        for f in frames:
            px = f.load()
            bb = f.getbbox()
            for y in (bb[3] - 2, bb[3] - 3):
                for x in range(32):
                    if px[x, y][3] and px[x, y][:3] != (0, 0, 0) and px[x, y][:3] not in SKIN:
                        px[x, y] = (c1 if y == bb[3] - 3 else c2) + (255,)
        return frames
    return run


def yellow_trim(frames):
    """Anabel's jacket: the yellow trim down its front (from the front)"""
    y1 = hexc('#E8C030')
    white = {hexc('#F0F0F8'), hexc('#C0C0D8'), hexc('e8e8f8'), hexc('b0b0c0')}
    for i, f in enumerate(frames):
        if DIRS[i] != 0:
            continue
        px = f.load()
        bb, split = person(f)
        mid = (bb[0] + bb[2] - 1) // 2
        top = next((y for y in range(split, bb[3]) if px[mid, y][3] and px[mid, y][:3] in white), None)
        if top is None:
            continue
        for y in range(top, min(top + 4, bb[3] - 4)):
            for x in (mid - 1, mid + 2):
                if px[x, y][3] and px[x, y][:3] in white:
                    px[x, y] = y1 + (255,)
    return frames


def red_streaks(frames):
    """Lucy's red streaks: the hair just outside her face, from her eyes down to her shoulders, red (front and side)"""
    r1, r2 = hexc('#C83030'), hexc('#882020')
    hair = {hexc(h) for h in ('585860', '404048', '303038', '18181C')}
    for i, f in enumerate(frames):
        if DIRS[i] == 1:
            continue
        px = f.load()
        ft = face_top(f)
        if ft is None:
            continue
        bb, split = person(f)
        for y in range(ft + 2, split + 3):
            xs = [x for x in range(32) if px[x, y][3] and px[x, y][:3] in SKIN]
            if not xs:
                continue
            sides = ((xs[0], -1), (xs[-1], 1)) if DIRS[i] == 0 else ((xs[-1], 1),)
            for x0, step in sides:          # the first hair pixel within 2 of the face's edge
                for x in (x0 + step, x0 + 2 * step):
                    if 0 <= x < 32 and px[x, y][3] and px[x, y][:3] in hair:
                        px[x, y] = (r1 if y % 2 else r2) + (255,)
                        break
    return frames


def white_sash(frames):
    """Greta's white sash: the first row of her blue trousers white"""
    blue = {hexc(h) for h in ('58B8F0', '3088D0', '205890')}
    for f in frames:
        px = f.load()
        bb = f.getbbox()
        y = next((y for y in range(bb[1], bb[3]) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in blue) >= 3), None)
        if y is None:
            continue
        for x in range(32):
            if px[x, y][3] and px[x, y][:3] in blue:
                px[x, y] = hexc('#F0F0F8') + (255,)
    return frames


DRAWN['Tucker'] = chain(gold_circlet, boots(['#9060C0', '#603890']))
DRAWN['Anabel'] = yellow_trim
def gold_belt(frames):
    """Lucy's gold belt: the row under her purple top, gold"""
    top = {hexc(h) for h in ('A880E0', '8860C0', '6040A0')}
    g = hexc('#D8B040')
    for f in frames:
        px = f.load()
        bb = f.getbbox()
        ys = [y for y in range(bb[3] - 4) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in top) >= 2]
        if not ys:
            continue
        y = ys[-1] + 1
        for x in range(32):
            if px[x, y][3] and px[x, y][:3] not in SKIN and px[x, y][:3] != (0, 0, 0):
                px[x, y] = g + (255,)
    return frames


DRAWN['Lucy'] = chain(red_streaks, gold_belt, boots(['#383840', '#282830']))
DRAWN['Greta'] = white_sash
DRAWN['Brandon'] = boots(['#7A4A2C', '#5A3420'])


# --- day 33: Brennan 2026-12-09 17:14 ("Overlook"; day-33 question 1 "C": only the ones he boxes). Cameraman boxed: "Try
# fixing this and making the camera like the original sprite." Like today's sprite: a big grey TV camera up at his face
# on the right of the picture with its lens facing you, a black rod across at the cap's brim; from behind its grey and
# white back on his neck; from the side in front of his eyes, lens forward, a white viewfinder at the back. His
# colours as today's: slate cap, dark grey hair, magenta shirt with white, slate trousers.
CAM_S = [".KKKKKKKK.",
         "KeeeeeeeeK",
         "KeeeeeeeeK",
         "KggggggggK",
         "KgKKKKKggK",
         "KKlwlgKggK",
         "KKwleeKggK",
         "KKleegKggK",
         "KgKKKKKggK",
         ".KKKKKKKK."]
CAM_N = ["KKKKKKKKKK",
         "KellwwlleK",
         "KelwwwwleK",
         ".KKKKKKKK."]
CAM_W = ["KKKKKKKKKKKK..",
         "gKeeeeeeeeeKK.",
         "eKeeeeeeeeeKwK",
         "gKggggggggggKK",
         "KKKKKKKKKKKK.."]
CAM_COL = {'K': '#000000', 'e': '#8B8B94', 'g': '#414152', 'l': '#D5D5D5', 'w': '#FFFFFF'}
CAM_CAP = {hexc('#6A8BAC'), hexc('#394A62')}


def _stamp(px, tpl, x0, y0):
    for j, row in enumerate(tpl):
        for i, ch in enumerate(row):
            if ch != '.':
                put(px, x0 + i, y0 + j, CAM_COL[ch])


# day 34 box "his arm needs to be up like hes holding it." (from the side): his hand under the camera's front, the
# arm (magenta sleeve) going back and down to his shoulder; the hand that hung at his side is gone
ARM_W = [".KOOK.....",
         ".KFOLK....",
         "..KLLMK...",
         "...KLLMMK.",
         "....KKLMMK"]
ARM_COL = {'K': '#000000', 'O': '#F8D0B8', 'F': '#D89870', 'L': '#D573A4', 'M': '#A44173'}


def raise_arm_w(px, fx, y0, split):
    skin = {hexc('#F8D0B8'), hexc('#D89870'), hexc('#784040')}
    for y in range(y0 + 4, 31):                              # the old hand at his side: shirt now
        for x in range(32):
            if px[x, y][3] and px[x, y][:3] in skin:
                put(px, x, y, '#A44173')
    for j, row in enumerate(ARM_W):
        for i, ch in enumerate(row):
            if ch != '.':
                put(px, fx + i, y0 + j, ARM_COL[ch])


# day 35 box "hand not holding camera in this frame" (from behind) and note "i like the second photo of how he holds the
# camera up" (the side view): from behind his left arm is up too, the hand under the camera, the hanging hand gone
ARM_N = ["KOOK..",
         "KFOLK.",
         ".KLLMK"]


def raise_arm_n(px, x0, ty, cx):
    skin = {hexc('#F8D0B8'), hexc('#D89870'), hexc('#784040')}
    for y in range(ty + 7, ty + 11):
        for x in range(0, cx - 3):
            if px[x, y][3] and px[x, y][:3] in skin:
                px[x, y] = (0, 0, 0, 0)
    for j, row in enumerate(ARM_N):
        for i, ch in enumerate(row):
            if ch != '.':
                put(px, x0 - 3 + i, ty + 5 + j, ARM_COL[ch])


def camera_like_original(frames):
    for i, f in enumerate(frames):
        d = DIRS[i]
        top, split, x0, x1 = head_box(f)
        px = f.load()
        cx = (x0 + x1 + 1) // 2
        caps = [y for y in range(top, split) if sum(1 for x in range(32) if px[x, y][3] and px[x, y][:3] in CAM_CAP) >= 3]
        capb = caps[-1] if caps else top + (split - top) * 60 // 100
        if d == 0:
            ty = capb                                        # its top on the cap's brim, as on today's sprite
            _stamp(px, CAM_S, cx - 1, ty)
            for y in (ty + 1, ty + 2):                       # the rod: a stub out of the left of his head, and right
                xs = [x for x in range(32) if px[x, y][3]]
                put(px, xs[0] - 1, y, '#000000')
                put(px, xs[0] - 2, y, '#000000')
                put(px, cx + 9, y, '#000000')
                put(px, cx + 10, y, '#000000')
        elif d == 1:
            ty = capb + 1
            # day 34 box "camera is too in the middle of his head": from behind it sits on his left shoulder - the left
            # of the picture, as it is on the right of the picture from the front - not in the middle of his head
            # day 35 box "this needs fixed" (the rod across the rest of his head and out past it on the right): the
            # rod is only over the camera now, sticking out 2 past it on the left
            for x in range(x0 - 4, x0 + 8):
                put(px, x, ty, '#000000')
            _stamp(px, CAM_N, x0 - 2, ty + 1)
            raise_arm_n(px, x0, ty, cx)
        else:
            y = capb + 2
            xs = [x for x in range(32) if px[x, y][3]]
            front = xs[0] if xs else x0
            _stamp(px, CAM_W, front - 3, capb - 1)        # over his eyes, his mouth and chin showing under it
            raise_arm_w(px, front - 3, capb - 1 + len(CAM_W), split)
    return frames


COLOURS['Cameraman'] = [R('top', ['5878c0', '405088'], ['#6A8BAC', '#394A62']),
                        R('all', ['503018', '885028'], ['#414152', '#A44173']),
                        R('body', ['7890a8', 'a8b8d0', '407898'], ['#D573A4', '#F8F8F8', '#A44173']),
                        R('legs', ['505050', '303030'], ['#394A62', '#202838'])]
DRAWN['Cameraman'] = camera_like_original
#D33END


def apply(name, frames):
    frames = [f.copy().convert('RGBA') for f in frames]
    if name in COLOURS:
        frames = recolour(frames, COLOURS[name])
    if name in DRAWN:
        frames = DRAWN[name](frames)
    return frames
