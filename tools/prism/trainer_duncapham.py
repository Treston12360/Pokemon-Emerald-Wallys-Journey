#!/usr/bin/env python3
"""Project Prism: trainer pictures that had no DS-style match, against duncapham's DS-size versions (picture 57).

duncapham (DeviantArt) drew Black/White-size (80x80) versions of many Ruby/Sapphire/Emerald and FireRed/LeafGreen
trainer pictures, 2017-2020. These fill the gaps the earlier searches left (Drake, the female triathletes, the old
couple and the Kanto-only jobs). Files kept on the work machine in /home/claude/prism_src/duncapham/ (fetched from
each deviation page; not in git - credits and terms in docs/prism_reports/2026-11-29_trainer_matches.md).

usage: trainer_duncapham.py REPO DUNCAPHAM_DIR OUT.png
A solid background (top-left pixel not transparent) is keyed out for the picture only.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

ROWS = [
    ('Drake (Elite Four)', ['elite_four_drake'], ['drake'], 'duncapham "RSE - Drake" (he credits IceJkai)'),
    ('Triathletes (female)', ['cycling_triathlete_f', 'running_triathlete_f', 'swimming_triathlete_f'],
     ['tri2', 'tri1'], 'duncapham "RSE - Female Triathletes 2" (bike), "RSE - Female Triathlete" (running)'),
    ('Old couple', ['old_couple'], ['oldcouple'], 'duncapham "RSE - Old Couple"'),
    ('Crush girl (Kanto)', ['crush_girl_frlg'], ['crushgirl'], 'duncapham "FRLG - Crush Girl"'),
    ('Crush kin (Kanto)', ['crush_kin_frlg'], ['crushkin'], 'duncapham "FRLG - Crush Kin"'),
    ('Cue ball (Kanto)', ['cue_ball_frlg'], ['cueball'], 'duncapham "FRLG - Cue Ball/Roughneck"'),
    ('Engineer (Kanto)', ['engineer_frlg'], ['engineer'], 'duncapham "FRLG - Engineer"'),
    ('Gamer (Kanto)', ['gamer_frlg'], ['gamer'], 'duncapham "FRLG - Gambler/Gamer (PL)"'),
    ('Painter (Kanto)', ['painter_frlg'], ['painter'], 'duncapham "FRLG - Painter"'),
    ('Rocker (Kanto)', ['rocker_frlg'], ['rocker'], 'duncapham "FRLG - Rocker"'),
    ('Tamer (Kanto)', ['tamer_frlg'], ['tamer'], 'duncapham "FRLG - Tamer"'),
    ('Young couple (Kanto)', ['young_couple_frlg'], ['youngcouple'],
     'duncapham "FRLG - Young Couple" (an extra: young couple had a match)'),
]


def keyed(path):
    im = Image.open(path).convert('RGBA')
    bg = im.getpixel((0, 0))
    if bg[3] == 255:
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y] == bg:
                    px[x, y] = (0, 0, 0, 0)
    return im


def main(repo, ddir, out):
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
    S = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
    K = 3
    CW, RH = 80 * K + 12, 80 * K + 50
    X0, XN = 300, 300 + 3 * CW + 40
    img = Image.new('RGB', (XN + 2 * CW + 40, 70 + len(ROWS) * RH), (240, 242, 236))
    d = ImageDraw.Draw(img)
    d.text((10, 10), 'Trainer pictures that had nothing: today (left, red names) vs the DS-size versions found '
           '(right, green), 3x', font=F, fill=(20, 20, 20))
    d.text((10, 34), 'All by duncapham on DeviantArt, 2017-2020, 80x80 like the Black/White pictures. '
           'Today\'s are the 64x64 GBA pictures.', font=S, fill=(60, 60, 60))
    for r, (lab, today, new, src) in enumerate(ROWS):
        y = 70 + r * RH
        d.text((10, y + 8), lab, font=F, fill=(20, 20, 20))
        x = X0
        for t in today:
            im = keyed('%s/graphics/trainers/front_pics/%s.png' % (repo, t))
            g = im.resize((im.width * K, im.height * K), Image.NEAREST)
            img.paste(g, (x, y + 30 + (80 * K - g.height)), g)
            d.text((x, y + 8), t, font=S, fill=(150, 30, 30))
            x += CW
        x = XN
        for n in new:
            im = keyed('%s/%s.png' % (ddir, n))
            g = im.resize((im.width * K, im.height * K), Image.NEAREST)
            img.paste(g, (x, y + 30), g)
            x += CW
        d.text((XN, y + 8), src, font=S, fill=(20, 110, 40))
    img.save(out)
    print(out, img.size)


if __name__ == '__main__':
    main(*sys.argv[1:4])
