#!/usr/bin/env python3
"""Project Prism: people built from Brennan's recipes (2026-12-04 15:04 message, and day-17 answer 1 "A").

usage: python3 tools/prism/recipes.py REPO
Writes graphics/prism/sources/sheets/13_From_Brennan_day17/clean/<Name>.png - 9 frames of 32x32 in the game's order
(S, N, W, S step 1, S step 2, N step 1, N step 2, W step 1, W step 2). people_ow.py reads them as finished strips.
Bases are DiegoWT's OW PACK v2 (complete Black/White RPG Maker sets, read by people_ow.rmxp_frames).

- Game Boy kid ("use a School Kid or Youngster base sprite and edit a small handheld console onto the frame"):
  DiegoWT trSchoolKid_M. On the facing-down idle frame the eyes move 1 pixel down ("so the character looks at their
  hands"). The console is a 4x3 rectangle - charcoal #303038 border, indigo #7858C8 shell, 2 light green #98E078
  screen pixels - with a #F0B888 skin pixel on its left and right edges (the hands). The recipe says y = 18..22; on
  this base those rows are his face, so it sits at his chest instead ("at chest or lap height"). Front and side
  frames; the back hides it. He stands still in the game (3 frames), so the step frames repeat the standing ones.
- Tubers ("Preschooler (Male) and Preschooler (Female) then recolor their outfits to swimwear and wrap a
  3-pixel-tall rounded inner tube (#F8D030 yellow or #F878A8 pink) around their waist"): DiegoWT trPreschooler_M / _F.
  The boy's shirt becomes bare skin (his shorts are the trunks); the girl's top and bottom already read as a
  swimsuit and stay. The tube: 3 rows at the waist, 2 pixels wider than the body on each side, its top and bottom
  rows 1 pixel shorter at each end (rounded), the bottom row a shade darker, the end pixels charcoal like the outline.
  Boy: yellow; girl: pink. Their yellow hats stay (the recipe doesn't say to take them off).
- Contest judge ("Gentleman / Businessman sprite (recolor the suit to deep navy #283868 with a crimson bow tie #D83030
  to match his Hoenn look"): DiegoWT trGentleman. Below the head (the lower 38% of the person), the suit's three
  browns become #283868 and two darker navies; his long tie becomes a bow tie: its top row crimson (darker centre),
  the rest of the tie his white shirt. The hat above stays.
- Scott (day-17 answer 1 "A": the Link receptionist recipe - "Take the heavy-set Hiker, Collector, or Fisherman
  Recolor the hair to short curly black (#282830), add dark sunglasses across the eyes, tint the loose button-up
  shirt light blue/teal with floral accents (#58A8D8 / #F8E878), and recolor the shorts khaki/brown (#B89868)"):
  DiegoWT NPC10 (the heavy-set man; the pack's hiker and fisherman wear hats, so their hair can't be recoloured).
  Hair: #282830 with a darker and a lighter shade; shirt: #58A8D8 with a darker shade and #F8E878 flowers (one every
  4 shirt pixels in a diagonal pattern); trousers: #B89868 and a darker shade; sunglasses: charcoal #303038 across
  the eye row (with a bridge) and a second row under each eye.
"""
import os
import sys
from PIL import Image

sys.argv = sys.argv[:2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import people_ow  # noqa: E402  (reads REPO from sys.argv[1])

REPO = sys.argv[1]
P = lambda *a: os.path.join(REPO, *a)
DW = 'graphics/prism/sources/sheets/1_DiegoWT_OW_PACK_v2/OW PACK/'
OUT = P('graphics/prism/sources/sheets/13_From_Brennan_day17/clean')
hexc = lambda h: (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
CHARCOAL, INDIGO, SCREEN, HAND = hexc('#303038'), hexc('#7858C8'), hexc('#98E078'), hexc('#F0B888')


def base(name):
    return [f.copy() for f in people_ow.rmxp_frames(DW + name + '.png')]


def save(name, fr):
    os.makedirs(OUT, exist_ok=True)
    s = Image.new('RGBA', (32 * len(fr), 32), (0, 0, 0, 0))
    for i, f in enumerate(fr):
        s.paste(f, (32 * i, 0))
    s.save(os.path.join(OUT, name + '.png'))
    print(name, len(fr), 'frames')


def rgb(p):
    return p[:3] if p[3] else None


def recolour(f, table, y_from=0):
    px = f.load()
    for y in range(y_from, 32):
        for x in range(32):
            c = rgb(px[x, y])
            if c in table:
                px[x, y] = table[c]


def eyes(f, skin):
    """the eye pixels of a face: black pixels inside the head (not on its outline) that touch skin on the left or
    right, in the top 60% of the person"""
    px = f.load()
    bb = f.getbbox()
    out = []
    for y in range(bb[1], bb[1] + (bb[3] - bb[1]) * 6 // 10):
        xs = [x for x in range(32) if px[x, y][3]]
        if not xs:
            continue
        for x in range(xs[0] + 2, xs[-1] - 1):
            if rgb(px[x, y]) == (0, 0, 0) and (rgb(px[x - 1, y]) in skin or rgb(px[x + 1, y]) in skin):
                out.append((x, y))
    return out


def console(f, cx, y0):
    """the 4x3 handheld, its left edge at cx, top at y0, with the hands"""
    px = f.load()
    for dy in range(3):
        for dx in range(4):
            edge = dy == 0 or dx in (0, 3)
            c = CHARCOAL if edge else (SCREEN if dy == 1 else INDIGO)
            px[cx + dx, y0 + dy] = c
    px[cx - 1, y0 + 1] = HAND
    px[cx + 4, y0 + 1] = HAND


def gameboy_kid():
    fr = base('trSchoolKid_M')
    s, n, w = fr[0], fr[1], fr[2]
    skin = {(248, 208, 184), (216, 160, 120)}
    # eyes 1 pixel down (facing-down idle frame). Each eye on this base is a 2x2 block: a grey/teal top row and a
    # white shine + black pupil below it - found by the white shine inside the face (top 60% of him)
    px = s.load()
    bb = s.getbbox()
    blocks = []
    for y in range(bb[1], bb[1] + (bb[3] - bb[1]) * 6 // 10):
        for x in range(bb[0] + 2, bb[2] - 2):
            if rgb(px[x, y]) == (232, 232, 248):
                xp = x + 1 if rgb(px[x + 1, y]) == (0, 0, 0) else x - 1
                blocks.append([(min(x, xp) + i, y - 1 + j) for j in (0, 1) for i in (0, 1)])
    assert len(blocks) == 2, blocks
    for blk in blocks:
        keep = {q: px[q] for q in blk}
        for q in blk:
            px[q] = (248, 208, 184, 255)
        for (x, y), c in keep.items():
            px[x, y + 1] = c
    # console at chest height: the two rows above his hands
    def chest(f):
        bb = f.getbbox()
        return bb[3] - 7
    bb = s.getbbox()
    console(s, (bb[0] + bb[2]) // 2 - 2, chest(s))
    bb = w.getbbox()
    console(w, bb[0] + 1, chest(w))
    save('GameboyKid', [s, n, w, s, s, n, n, w, w])


def tube(f, colour, shade):
    px = f.load()
    bb = f.getbbox()
    r0 = bb[3] - 4                       # three rows ending one row above the feet
    xs = [x for x in range(32) if px[x, r0 + 1][3]]
    x0, x1 = xs[0] - 2, xs[-1] + 2
    for dy, (a, b) in enumerate(((x0 + 1, x1 - 1), (x0, x1), (x0 + 1, x1 - 1))):
        for x in range(a, b + 1):
            px[x, r0 + dy] = CHARCOAL if x in (a, b) else (shade if dy == 2 else colour)


def tubers():
    skin, skin_dark = (248, 208, 184, 255), (216, 152, 112, 255)
    m = base('trPreschooler_M')
    for f in m:
        recolour(f, {(88, 176, 208): skin, (64, 120, 160): skin_dark, (232, 232, 248): skin}, 22)
        tube(f, hexc('#F8D030'), hexc('#C8A020'))
    save('TuberM', m)
    fe = base('trPreschooler_F')
    for f in fe:
        tube(f, hexc('#F878A8'), hexc('#C85880'))
    save('TuberF', fe)


def contest_judge():
    fr = base('trGentleman')
    navy = {(164, 145, 103): hexc('#283868'), (117, 103, 80): hexc('#1C2850'), (63, 48, 41): hexc('#141C38')}
    shirt = (192, 192, 200, 255)
    for f in fr:
        bb = f.getbbox()
        y_from = bb[1] + (bb[3] - bb[1]) * 62 // 100
        px = f.load()
        tie = [(x, y) for y in range(y_from, 32) for x in range(32) if rgb(px[x, y]) in ((132, 80, 168), (70, 66, 102))]
        recolour(f, navy, y_from)
        if tie:
            top = min(y for _, y in tie)
            xs = sorted(x for x, y in tie if y == top)
            for x, y in tie:
                px[x, y] = shirt
            cx = (xs[0] + xs[-1]) // 2
            for x in (cx - 1, cx, cx + 1):          # the bow: 3 wide, darker knot in the middle
                px[x, top] = hexc('#982020') if x == cx else hexc('#D83030')
    save('ContestJudge', fr)


def scott():
    fr = base('NPC10')
    hair = {(80, 64, 48): hexc('#181820'), (112, 96, 64): hexc('#282830'), (148, 128, 72): hexc('#404048')}
    shirt = {(248, 152, 40): hexc('#58A8D8'), (200, 104, 8): hexc('#3878A8')}
    pants = {(96, 80, 112): hexc('#B89868'), (64, 56, 64): hexc('#887048')}
    skin = {(248, 208, 184), (216, 152, 112)}
    for f in fr:
        ey = eyes(f, skin)
        recolour(f, hair)
        recolour(f, pants)
        px = f.load()
        for y in range(32):
            for x in range(32):
                c = rgb(px[x, y])
                if c in shirt:
                    px[x, y] = hexc('#F8E878') if (x + 2 * y) % 4 == 0 and c == (248, 152, 40) else shirt[c]
        if ey:
            row = min(y for _, y in ey)
            xs = [x for x, y in ey if y == row]
            for x in range(min(xs) - 1, max(xs) + 2):     # lenses and bridge across the eye row
                if rgb(px[x, row]) is not None:
                    px[x, row] = CHARCOAL
            for x in xs:                                   # lower half of each lens
                if rgb(px[x, row + 1]) in skin:
                    px[x, row + 1] = CHARCOAL
    save('Scott', fr)


if __name__ == '__main__':
    gameboy_kid()
    tubers()
    contest_judge()
    scott()
