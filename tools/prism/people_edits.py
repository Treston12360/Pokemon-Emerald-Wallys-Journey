"""Project Prism: Brennan's marks on the people, as colour changes and small drawn changes (tools/prism/people_ow.py
calls apply() on every person's 9 frames: S, N, W, S step 1, S step 2, N step 1, N step 2, W step 1, W step 2).

Brennan 2026-12-06 19:28 (day-21 review, the gallery of every Hoenn and Kanto person, red boxes with notes). Each
entry below quotes his note. Colour changes keep each part's light and shade: the part's colours (its main colour
first) become the target colour made lighter or darker by the same amount (or, where a list of targets is given,
colour by colour). Regions: 'head' (the top 62% of the person, but not the face: the skin columns of each row are
left alone), 'hair' (the same down to 75%, for hair that hangs lower at the back), 'body' (below 62%), 'all'.
"""
import os
import sys

from PIL import Image

hexc = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
SKIN = {hexc(h) for h in ('f8d0b8', 'd89870', 'd8a078', 'd09870', 'f0c0b0', 'd09078', 'e0a890', 'f7cfb6', 'f8d0c8',
                          'e8b898', 'e0b080', 'c08068', 'e8b080', 'f8b0b8')}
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
    for f in frames:
        pb = person(f)
        if pb is None:
            continue
        bb, split = pb
        px = f.load()
        src = f.copy().load()
        face = {}
        for y in range(bb[1], split):
            xs = [x for x in range(32) if src[x, y][3] and src[x, y][:3] in SKIN]
            if xs:
                face[y] = (xs[0], xs[-1])
        for y in range(32):
            for x in range(32):
                p = src[x, y]
                if not p[3]:
                    continue
                where = 'head' if y < split else 'body'
                hairzone = y < bb[1] + (bb[3] - bb[1]) * 75 // 100
                for region, tab in rules:
                    if p[:3] in tab and (region in ('all', where) or (region == 'hair' and hairzone)):
                        if region in ('head', 'hair') and y in face and face[y][0] <= x <= face[y][1]:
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
             R('head', ['f88898', 'c06070'], ['#E84848', '#B02828'])],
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
    'Youngster': [R('head', ['b83048', 'e05048', '602838'], BLUE),                         # "blue hair, white clothing"
                  R('all', ['308018', '40a020', '205810'], WHITE3)],
    'Hiker': [R('head', ['a08030', 'c0a048', '686030', '504028'], PINK),                   # "pink hat, blue shirt"
              R('body', ['a08030', 'c0a048', '686030'], BLUE)],
    'RunningTriathleteM': [R('all', ['807840', 'b09848', '585040'], BLACKH)],             # "black hair"
    'Fisherman': [R('head', ['d6bd8c', '9c8c5a', '6b6331'], RED),                          # "red hat, red clothing"
                  R('all', ['387058', '50a078', '284030'], RED)],
    'SchoolKidM': [R('all', ['a07850', 'd0a070', '604840', '605030', '383028'], BLACKH)],  # "black hair"
    'RubySapphireLittleBoy': [R('hair', ['886040', 'c08850', '584038'], BLUE)],            # "needs blue hair"
    'Glacia': [R('all', ['3058b8', '1e3880'], ['#C83838', '#902020'])],                    # "red dress"
    'Scott': [R('hair', ['282830', '181820', '404048'], TAN)],      # "change his hair color to tan instead of black."
    # "it looks to much like ash, try changing hair color to light brown and black sleeves on his arms"
    'Red': [R('hair', ['292929', '201f20', '353535', '37373b'], LBROWN),
            R('body', ['f8d0b8', 'd09870', 'c3865e'], ['#484850', '#303038', '#282830'])],
    'YoungsterFrlg': [R('head', ['b83048', 'e05048', '602838'], YELLOW),                   # "make hat yellow, purple shirt"
                      R('all', ['308018', '40a020', '205810'], PURPLE)],
    'LassFrlg': [R('body', ['d0c8d8', 'f8f8f8', '685868', 'a890b8'], PURPLE)],             # "purple dress instead of white"
    'LittleGirlFrlg': [R('body', ['709850', 'c0d858', '485838'], BLUE),                    # "make shirt blue, hair pink"
                       R('head', ['705030', 'c88848', 'a06838', '886040', '403028'], PINK)],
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
    'BeautyFrlg': [R('head', ['5878c0', '405088'], ['#F0D878', '#C8A848']),   # "take the band off her head, pink/blue
                   R('body', ['303038', '181828', '383858'], ['#E080A8', '#A04870', '#C06890'])],  # dress"
    'GymGuy': [R('body', ['b8b8d8', 'e8e8f8', '9898a0', '808090'], BLUE),                 # "blue clothes with red tie in
               R('body', ['5878a8', '304870'], ['#D83838', '#A02020'])],                   # middle"
    'BugCatcher': [R('body', ['488840', '325e2c', '23411f'], BLUE)],                       # "blue shirt"
    'BugCatcherFrlg': [R('body', ['488840', '325e2c', '23411f'], PURPLE)],                 # "purple shirt"
    # new bases for the "wrong sprite" marks, coloured like today's sprites
    'Man5': [R('all', ['a8d46d', '80a34d'], ['#DCD276', '#A5915C']),                       # "this should be a man"
             R('body', ['484850', '303038', '5078c8', '505888'], ['#C83838', '#902828', '#E85050', '#B03030'])],
    'Teala': [R('all', ['f08088', 'f8b0b8', 'c84858', 'f8d0c8'], ['#5878D0', '#88A8E8', '#3850A0', '#A8C0F0']),
              R('body', ['b8b8d8', 'e8e8f8', '808090'], ['#E888B0', '#F8C8D8', '#B05878'])],
    'MartEmployee': [R('body', ['609858', '406048', '204840'], BLUE)],
    'RooftopSaleWoman': [R('all', ['f89828', 'c86808', '985008'], ['#78A0E0', '#4870C0', '#304890'])],
    'ReporterF': [R('hair', ['685040', '403030'], ['#404048', '#282830']),
                  R('body', ['a8c8d8', '7098b0', '385870'], ['#F0A8C8', '#D07098', '#904868'])],
    'Maniac': [R('hair', ['404868', '607088', '485878'], ['#303038', '#505060', '#404048'])],
    'PokeManiacFrlg': [R('hair', ['404868', '607088', '485878'], ['#303038', '#505060', '#404048'])],
    'TrainerTowerDude': [R('body', ['73a58c', 'bddebd', '217363', '3a5a6b'], TAN)],
    'WorkerM': [R('body', ['42608e', '5878a8', '304870', 'a8a8d8'], '#8A6038')],           # "brown hair no hat, brown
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


def chef_hat(frames):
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
        f.alpha_composite(hat, (hx, top + shift + 3 - hat.height))
    return frames


DRAWN = {'Man1': bald_stripe, 'OldMan2': white_ring, 'Cameraman': camera, 'Chef': chef_hat}


def apply(name, frames):
    frames = [f.copy().convert('RGBA') for f in frames]
    if name in COLOURS:
        frames = recolour(frames, COLOURS[name])
    if name in DRAWN:
        frames = DRAWN[name](frames)
    return frames
