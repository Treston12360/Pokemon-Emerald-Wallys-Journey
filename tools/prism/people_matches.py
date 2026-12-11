#!/usr/bin/env python3
"""Project Prism: the game's overworld people matched to Black 2/White 2 overworld characters (Brennan 2026-11-29
16:5x: "Yes, list matches first").

usage: people_matches.py REPO ENTITIES.png PEOPLE_JSON OUTDIR
  ENTITIES.png  The Spriters Resource "Pokemon Black 2 / White 2 - Overworld - Overworld Entities" (Brennan's)
  PEOPLE_JSON   from people_catalog.py (each game person's picture and real palette)
The sheet has no names: every match below was made BY EYE (B2W2's World Tournament leaders by look and by their
order on the sheet; trainer classes and townsfolk by look). KIND says how sure: "match" = the same named character;
"probably" = the same character, less certain; "look-alike" = the same job/age/look, not the same person.
Outputs: matches.png (game front frame beside the B2W2 front frame, 4x) and matches.md (the list, plus every game
person with no match).
"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont

REPO, ENT, PJ, OUT = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
# game names -> (B2W2 front frame x, y in ENTITIES.png, kind, note)
M = {
    'Roxanne': (320, 3680, 'match', ''), 'Brawly': (448, 3680, 'match', ''), 'Wattson': (576, 3680, 'match', ''),
    'Flannery': (640, 3712, 'match', ''), 'Norman': (800, 3680, 'match', ''), 'Winona': (928, 3680, 'match', ''),
    'Tate': (0, 3840, 'match', 'twins: which is Tate and which Liza to check'), 'Liza': (96, 3840, 'match', 'see Tate'),
    'Juan': (192, 3840, 'match', ''), 'Steven': (576, 3936, 'match', ''), 'Wallace': (640, 3968, 'match', ''),
    'Red': (192, 5856, 'match', ''), 'Misty': (512, 3328, 'match', ''), 'LtSurge': (640, 3328, 'match', ''),
    'Sabrina': (896, 3328, 'match', ''), 'Lance': (448, 3936, 'match', ''),
    'Brock': (384, 3328, 'probably', ''), 'Erika': (768, 3328, 'probably', ''), 'Blaine': (0, 3584, 'probably', ''),
    'Giovanni': (96, 3584, 'probably', ''), 'Janine': (192, 3680, 'probably', ''), 'Blue': (320, 3936, 'probably', ''),
    'Hiker': (736, 736, 'look-alike', 'B2W2 hiker'), 'HikerFrlg': (736, 736, 'look-alike', 'B2W2 hiker'),
    'Sailor': (544, 5152, 'look-alike', 'B2W2 sailor'), 'SailorFrlg': (544, 5152, 'look-alike', 'B2W2 sailor'),
    'Scientist1': (928, 864, 'look-alike', 'B2W2 scientist'), 'Scientist2': (928, 864, 'look-alike', 'B2W2 scientist'),
    'Scientist': (928, 864, 'look-alike', 'B2W2 scientist'),
    'Nurse': (544, 992, 'look-alike', 'B2W2 Pokemon Center nurse'), 'NurseFrlg': (544, 992, 'look-alike', 'B2W2 nurse'),
    'Gentleman': (512, 480, 'look-alike', 'B2W2 gentleman'), 'GentlemanFrlg': (512, 480, 'look-alike', 'B2W2 gentleman'),
    'Policeman': (672, 864, 'look-alike', 'B2W2 policeman'),
    'BlackBelt': (672, 512, 'look-alike', 'B2W2 black belt'), 'BlackBeltFrlg': (672, 512, 'look-alike', 'B2W2 black belt'),
    'SwimmerMWater': (0, 512, 'look-alike', 'B2W2 swimmer'), 'SwimmerFWater': (96, 512, 'look-alike', 'B2W2 swimmer'),
    'CyclingTriathleteM': (800, 352, 'look-alike', 'B2W2 cyclist'), 'CyclingTriathleteF': (928, 352, 'look-alike', 'B2W2 cyclist'),
    'Twin': (832, 288, 'look-alike', 'B2W2 twins'), 'Cook': (64, 864, 'look-alike', 'B2W2 chef'),
    'Chef': (64, 864, 'look-alike', 'B2W2 chef'), 'WorkerM': (192, 864, 'look-alike', 'B2W2 worker'),
    'Clerk': (256, 480, 'look-alike', 'B2W2 clerk'), 'MartEmployee': (256, 480, 'look-alike', 'B2W2 clerk'),
    'Biker': (480, 736, 'look-alike', 'B2W2 biker (on a motorbike)'),
    'OldMan': (576, 288, 'look-alike', 'B2W2 old man'), 'OldMan1': (576, 288, 'look-alike', 'B2W2 old man'),
    'OldMan2': (576, 288, 'look-alike', 'B2W2 old man'), 'OldWoman': (704, 288, 'look-alike', 'B2W2 old woman'),
    'OldWomanFrlg': (704, 288, 'look-alike', 'B2W2 old woman'),
    'Youngster': (256, 384, 'look-alike', 'B2W2 boy in a cap'), 'YoungsterFrlg': (256, 384, 'look-alike', 'B2W2 boy in a cap'),
    'Lass': (256, 192, 'look-alike', 'B2W2 girl'), 'LassFrlg': (256, 192, 'look-alike', 'B2W2 girl'),
    'Beauty': (832, 480, 'look-alike', 'B2W2 lady'), 'BeautyFrlg': (832, 480, 'look-alike', 'B2W2 lady'),
    'LittleBoy': (160, 0, 'look-alike', 'B2W2 little boy'), 'LittleBoyFrlg': (160, 0, 'look-alike', 'B2W2 little boy'),
    'LittleGirl': (288, 0, 'look-alike', 'B2W2 little girl'), 'LittleGirlFrlg': (288, 0, 'look-alike', 'B2W2 little girl'),
}
# not Prism's to change: Project ARIA's own characters (Treston's project)
ARIA = {'Varnell'}
POSES = ('MachBike', 'AcroBike', 'Surfing', 'FieldMove', 'Underwater', 'Fishing', 'Watering', 'Decorating', 'VSSeeker',
         'Bike', 'Surf', 'Fish')

people = {p['name']: p for p in json.load(open(PJ))}
ent = Image.open(ENT).convert('RGBA')

def game_front(p):
    im = Image.open(os.path.join(REPO, p['pic']))
    if im.mode == 'P':
        f = os.path.join(REPO, p['pal'])
        if f.endswith('.pal') and os.path.exists(f):
            v = open(f).read().split(); im.putpalette([int(t) for t in v[3:3 + 3 * int(v[2])]])
        elif f.endswith('.png') and os.path.exists(f):
            im.putpalette(Image.open(f).getpalette())
        im.info['transparency'] = 0
    return im.convert('RGBA').crop((0, 0, p['w'], p['h']))

def b2w2(x, y):
    c = ent.crop((x, y, x + 32, y + 32)); key = ent.getpixel((x, y))[:3]; px = c.load()
    for j in range(32):
        for i in range(32):
            if px[i, j][:3] == key:
                px[i, j] = (0, 0, 0, 0)
    return c

F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
K, TW, TH, COLS = 4, 300, 32 * 4 + 44, 6
names = [n for n in M if n in people]
img = Image.new('RGB', (COLS * (TW + 8), ((len(names) + COLS - 1) // COLS) * (TH + 8)), (255, 255, 255))
for i, n in enumerate(names):
    x0, y0 = (i % COLS) * (TW + 8), (i // COLS) * (TH + 8)
    c = Image.new('RGB', (TW, TH), (236, 240, 232)); d = ImageDraw.Draw(c)
    g = game_front(people[n]); g = g.resize((g.width * K, g.height * K), Image.NEAREST)
    b = b2w2(*M[n][:2]); b = b.resize((b.width * K, b.height * K), Image.NEAREST)
    c.paste(g, (20 + (64 - g.width) // 2, 40), g); c.paste(b, (150, 40), b)
    d.text((6, 4), n, fill=(20, 20, 20), font=F)
    d.text((6, 22), 'now  ->  B2W2  (%s)' % M[n][2], fill=(90, 90, 90), font=S)
    img.paste(c, (x0, y0))
img.save(os.path.join(OUT, 'matches.png'))

lines = ['# Project Prism - overworld people: the game vs Black 2/White 2 (2026-11-29)', '',
         'Matched BY EYE (the sheet has no names). "match" = same named character; "probably" = same character, less sure;',
         '"look-alike" = same job/look, not the same person. Coordinates: front frame in the Overworld Entities sheet.', '']
for kind in ('match', 'probably', 'look-alike'):
    rows = [n for n in names if M[n][2] == kind]
    lines.append('## %s (%d)' % (kind, len(rows)))
    lines += ['- %s -> (%d, %d)%s' % (n, M[n][0], M[n][1], ' - ' + M[n][3] if M[n][3] else '') for n in rows]
    lines.append('')
rest = [n for n in people if n not in M and n not in ARIA]
PLAYERS = ('Brendan', 'May', 'RivalBrendan', 'RivalMay', 'LinkBrendan', 'LinkMay', 'RubySapphireBrendan',
           'RubySapphireMay', 'RedNormal', 'RedBike', 'RedSurf', 'RedFieldMove', 'RedFish', 'RedVSSeeker', 'Green', 'Leaf')
HOENN = ['ProfBirch', 'Mom', 'Wally', 'AquaMemberM', 'AquaMemberF', 'MagmaMemberM', 'MagmaMemberF', 'Archie', 'Maxie',
         'Sidney', 'Phoebe', 'Glacia', 'Drake', 'Scott', 'Anabel', 'Tucker', 'Greta', 'Spenser', 'Noland', 'Lucy', 'Brandon',
         'QuintyPlump', 'DevonEmployee', 'ContestJudge', 'Bard', 'Hipster', 'Trader', 'Storyteller', 'Giddy',
         'UnusedMauvilleOldMan1', 'UnusedMauvilleOldMan2', 'Teala', 'RooftopSaleWoman', 'HotSpringsOldWoman', 'GameboyKid',
         'MysteryEventDeliveryman', 'UnionRoomAttendant', 'LinkReceptionist', 'Cameraman', 'ReporterM', 'ReporterF',
         'RubySapphireLittleBoy']
KANTO = ['ProfOak', 'MomFrlg', 'Bill', 'Daisy', 'MrFuji', 'Celio', 'Agatha', 'Bruno', 'Lorelei', 'Koga', 'RocketM', 'RocketF',
         'Channeler', 'Captain', 'TeachyTVHost', 'GymGuy', 'TrainerTowerDude', 'CableClubReceptionist',
         'UnionRoomReceptionist', 'MGDeliveryman', 'GBAKid', 'OldManLyingDown', 'SittingBoy', 'CrushGirl']
TOWN = ['Boy1', 'Girl1', 'Boy2', 'Girl2', 'Boy3', 'Girl3', 'Man1', 'Man2', 'Man3', 'Man4', 'Man5', 'Woman1', 'Woman2',
        'Woman3', 'Woman4', 'Woman5', 'FatMan', 'FatManFrlg', 'Woman1Frlg', 'Woman2Frlg', 'Woman3Frlg', 'Boy', 'Man',
        'BaldingMan']
groups = [('Player and rival characters and their poses (bike, surf, fishing, ...)',
           [n for n in rest if n.startswith(PLAYERS)]),
          ('Hoenn story and special characters', [n for n in HOENN if n in rest]),
          ('Kanto story and special characters', [n for n in KANTO if n in rest]),
          ('Townsfolk (B2W2 has many townsfolk: look-alikes could be picked)', [n for n in TOWN if n in rest])]
used = set(sum((g[1] for g in groups), []))
groups.insert(3, ('Trainer classes with no clear B2W2 version found (some may exist on the sheet - not identified)',
                  [n for n in rest if n not in used]))
for title, ns in groups:
    lines.append('## No match - %s (%d)' % (title, len(ns)))
    lines.append(', '.join(ns))
    lines.append('')
json.dump(groups, open(os.path.join(OUT, 'nomatch.json'), 'w'))
# picture of the ones with no match, by group (players: the standing sprite only)
rows = [(t, [n for n in ns if not (t.startswith('Player') and not n.endswith('Normal'))]) for t, ns in groups]
K2, TW2 = 3, 120
H2 = sum(40 + ((len(ns) + 13) // 14) * (32 * K2 + 24) for _, ns in rows)
pic = Image.new('RGB', (14 * TW2, H2), (255, 255, 255)); dd = ImageDraw.Draw(pic); y = 0
for t, ns in rows:
    dd.text((6, y + 10), t, fill=(20, 20, 20), font=F); y += 40
    for i, n in enumerate(ns):
        x, yy = (i % 14) * TW2, y + (i // 14) * (32 * K2 + 24)
        g = game_front(people[n]); g = g.resize((g.width * K2, g.height * K2), Image.NEAREST)
        pic.paste(g, (x + (TW2 - g.width) // 2, yy + 18), g)
        dd.text((x + 2, yy + 2), n[:15], fill=(60, 60, 60), font=S)
    y += ((len(ns) + 13) // 14) * (32 * K2 + 24)
pic.save(os.path.join(OUT, 'nomatch.png'))
lines.append('## Left out: Project ARIA characters (Treston\'s project) - ' + ', '.join(sorted(ARIA)))
open(os.path.join(OUT, 'matches.md'), 'w').write('\n'.join(lines) + '\n')
print(len(names), 'matched;', ', '.join('%s: %d' % (t[:20], len(ns)) for t, ns in groups))
