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


# ---------------------------------------------------------------------------------------------------------------------
# Brennan 2026-12-04 15:42 / 15:43: Glacia, Drake and the Battle Frontier Brains, each "spliced" onto a Black/White base
# and recoloured with his colours. Parts are picked by the base's own colours, and where a colour is used both on the
# head and the body, by where it is: the head is the top 62% of the person, the body the rest, the trousers the two rows
# above the feet. On the head, pixels between the face's first and last skin pixel on each row are never touched (eyes).
# His colours are the main shade of each part; the base's lighter/darker shades of that part get the same colour made
# lighter/darker by the same amount.

def shade(hexs, k):
    c = hexc(hexs)
    return tuple(max(0, min(255, round(v * k))) for v in c[:3]) + (255,)


def lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def part(cols, target):
    """cols: the base's colours of one part, the first being its main shade -> {colour: target made lighter/darker}"""
    ref = lum(cols[0])
    return {c: shade(target, lum(c) / ref) for c in cols}


def regions(f, skin):
    px = f.load()
    bb = f.getbbox()
    split = bb[1] + (bb[3] - bb[1]) * 62 // 100
    face = {}
    for y in range(bb[1], split):
        xs = [x for x in range(32) if rgb(px[x, y]) in skin]
        if xs:
            face[y] = (xs[0], xs[-1])
    return bb, split, face


def apply(fr, rules, skin):
    """rules: [(region, {colour: new})] - region 'all', 'head', 'body' or 'pants'"""
    for f in fr:
        bb, split, face = regions(f, skin)
        px = f.load()
        src = f.copy().load()
        for y in range(32):
            for x in range(32):
                c = rgb(src[x, y])
                if c is None:
                    continue
                where = 'head' if y < split else ('pants' if bb[3] - 3 <= y < bb[3] - 1 else 'body')
                for region, table in rules:
                    if c in table and (region == 'all' or region == where or (region == 'body' and where == 'pants')):
                        if region == 'head' and y in face and face[y][0] <= x <= face[y][1]:
                            continue
                        px[x, y] = table[c]
                        break
    return fr


HEX = lambda *hs: [hexc(h)[:3] for h in hs]


def drake():
    """"Best Official BW/B2W2 Splice Base: Crop Clay or Veteran (Male) (or Harbor Captain / Sailor)" - DiegoWT NPC38, the
    sea captain (his white captain's cap and gold trim stay). "Recolor his coat to Drake's crisp white captain's jacket
    (#F0F0F8 with #B8C0D0 shading), dark navy pants (#243050), and white hair/mustache" """
    fr = base('NPC38')
    coat = {(72, 72, 88): hexc('#F0F0F8'), (40, 40, 48): hexc('#B8C0D0'), (104, 104, 112): hexc('#B8C0D0'),
            (50, 50, 65): hexc('#B8C0D0'), (24, 24, 40): shade('#B8C0D0', 0.75)}
    pants = {(72, 72, 88): hexc('#243050'), (40, 40, 48): shade('#243050', 0.7)}
    hair = {(50, 50, 65): hexc('#E8E8F0'), (24, 24, 40): hexc('#B8C0D0')}
    save('Drake', apply(fr, [('pants', pants), ('body', coat), ('head', hair)], {(248, 208, 184), (216, 152, 112)}))


def glacia():
    """"Crop the Socialite or Veteran (Female)" - DiegoWT trSocialite (the flower on her head stays). "Recolor her long
    gown to Glacia's royal blue (#3058B8 midtone, #1E3880 shadow) with white/pale-blue trim (#E8F0F8) and blonde hair
    (#E8C858)" """
    fr = base('trSocialite')
    gown = {(192, 112, 128): hexc('#3058B8'), (136, 80, 92): hexc('#1E3880'), (120, 72, 80): hexc('#1E3880'),
            (86, 55, 64): shade('#1E3880', 0.7)}
    trim = {(103, 80, 136): hexc('#E8F0F8'), (123, 96, 176): hexc('#E8F0F8')}
    hair = part(HEX('#c0c0c8', '#888890', '#e8e8f8'), '#E8C858')
    save('Glacia', apply(fr, [('body', gown), ('body', trim), ('head', hair)], {(248, 208, 184), (216, 152, 112)}))


def noland():
    """"Splice onto a BW Worker / Depot Agent or Mechanic overworld sheet ... recoloring his headband/vest blue (#3060B8)
    and shirt orange (#E87828)" - DiegoWT trWorker (his hard hat is the "headband"; his own orange trousers stay)"""
    fr = base('trWorker')
    hat = part(HEX('#805848', '#584040', '#403030'), '#3060B8')
    vest = part(HEX('#405858', '#304040', '#283030'), '#3060B8')
    shirt = {(232, 232, 248): hexc('#E87828')}
    save('Noland', apply(fr, [('head', hat), ('body', vest), ('body', shirt)], {(248, 208, 184), (216, 160, 120)}))


def greta():
    """"Splice onto a BW Battle Girl or Ace Trainer (Female) overworld body, recoloring her martial arts top/shorts to
    crimson (#D83838) and white (#F8F8F8) with dark hair" - DiegoWT trBattleGirl"""
    fr = base('trBattleGirl')
    red = part(HEX('#d85060', '#b83040', '#882840'), '#D83838')
    white = {(232, 232, 248): hexc('#F8F8F8'), (168, 160, 200): shade('#F8F8F8', 0.8)}
    hair = part(HEX('#505060', '#383840', '#707888'), '#303038')
    save('Greta', apply(fr, [('body', red), ('body', white), ('head', hair)], {(248, 208, 184), (216, 152, 112)}))


def bun(f, cx, top, colour):
    """a 4x4 round bun of hair, outlined, its top at `top`, its left at cx"""
    px = f.load()
    for dy in range(4):
        for dx in range(4):
            corner = dy in (0, 3) and dx in (0, 3)
            if corner:
                continue
            edge = dy in (0, 3) or dx in (0, 3)
            if edge and px[cx + dx, top + dy][3] and rgb(px[cx + dx, top + dy]) != (0, 0, 0):
                continue                           # keep the hair already there
            px[cx + dx, top + dy] = (0, 0, 0, 255) if edge else colour


def tucker():
    """"Splice onto a BW Harlequin or Socialite / Dancer base, recoloring his outfit to bright magenta/pink (#E85898)
    and purple (#7838A8) with twin-bun hair" - DiegoWT trDancer (the harlequin wears a cone hat): top -> magenta,
    trousers -> purple; a bun on each side of the top of his head (front and back views; one at the back of his head
    from the side), in his hair's own colour"""
    fr = base('trDancer')
    pink = part(HEX('#48a838', '#388000', '#385830'), '#E85898')
    purple = part(HEX('#a8a0c8', '#707080'), '#7838A8')
    apply(fr, [('body', pink), ('body', purple)], {(224, 176, 128), (192, 128, 104)})
    hair = hexc('#605030')
    for i, f in enumerate(fr):
        bb = f.getbbox()
        if i in (2, 7, 8):                         # facing west: the back of the head is on the right
            bun(f, bb[2] - 4, bb[1] - 1, hair)
        else:
            bun(f, bb[0] + 1, bb[1] - 1, hair)
            bun(f, bb[2] - 5, bb[1] - 1, hair)
    save('Tucker', fr)


def lucy():
    """"Splice onto a BW Veteran (Female) or Ace Trainer (Female) body with long black hair, recoloring her outfit to
    black (#282830) with a red/yellow mid-riff/sash (#D83030)" - DiegoWT trAceTrainer_F (her long blue hair -> black)"""
    fr = base('trAceTrainer_F')
    hair = part(HEX('#58b0d0', '#4088a0', '#70c0e0'), '#383840')
    black = part(HEX('#384058', '#586078'), '#282830')
    sash = part(HEX('#e09028', '#c86000', '#904000'), '#D83030')
    save('Lucy', apply(fr, [('all', hair), ('body', black), ('body', sash)], {(248, 208, 184), (216, 152, 112)}))


def spenser():
    """"Splice onto a BW Veteran (Male) or Old Man walking sheet, adding a wooden staff and recoloring his robe/shorts
    to brown (#785030) and teal (#308878)" - the bald old man from the Black/White sheet (as Mauville's old men): jacket
    -> brown, vest and trousers -> teal; a wooden staff (wood, with a dark edge on its outer side) from under his hand
    to the ground"""
    fr = [f.copy() for f in people_ow.bwf2_frames(*people_ow.BW_OLD_MAN)]
    j, d, v, vl, t = people_ow.OM_JACKET, people_ow.OM_DARK, people_ow.OM_VEST, people_ow.OM_VEST_LIGHT, people_ow.OM_TROUSERS
    out = []
    for i, f in enumerate(fr):
        head = people_ow.old_man_head(f)
        px = f.load()
        to = {j: hexc('#785030'), d: shade('#785030', 0.65), v: hexc('#308878'), vl: shade('#308878', 1.3),
              t: shade('#308878', 0.7)}
        for y in range(32):
            for x in range(32):
                c = rgb(px[x, y])
                if c in to and (x, y) not in head:
                    px[x, y] = to[c]
        # Brennan, day-19 mark on Spenser: "try shortening his cane and putting his hand on top of it on each way he
        # looks." His front and side frames show no hands (his sleeves hang over them), so each direction gets a hand
        # (2x2 skin, outlined) at the edge of his body at hip height (front: right of the picture; back: left; side:
        # in front), and the cane goes from under it to the ground.
        bb = f.getbbox()
        hy = bb[1] + (bb[3] - bb[1]) * 68 // 100
        row = [x for x in range(32) if px[x, hy][3]]       # his body's edge at hip height (not his widest point)
        cx, outer = (row[-1] + 1, 1) if i in (0, 3, 4) else (row[0] - 1, -1)
        for y in range(hy + 1, bb[3]):
            px[cx, y] = hexc('#A07040')
            px[cx + outer, y] = hexc('#503010')
        for dy in (-1, 0):
            for dx in (0, -outer):
                px[cx + dx, hy + dy] = (247, 207, 182, 255)
        for x, y in ((cx + outer, hy - 1), (cx + outer, hy), (cx, hy - 2), (cx - outer, hy - 2), (cx, hy + 1)):
            if not px[x, y][3] or rgb(px[x, y]) in ((160, 112, 64),):
                px[x, y] = (0, 0, 0, 255) if (x, y) != (cx, hy + 1) else px[x, y]
        out.append(f)
    save('Spenser', out)


def brandon():
    """"Splice onto a BW Hiker or Veteran (Male) body, recoloring his jacket/pants to dark brown (#584030) and khaki
    (#B89868) with spiky brown hair" - DiegoWT trHiker: jacket -> khaki, trousers -> dark brown (his hat stays and
    covers his hair)"""
    fr = base('trHiker')
    jacket = part(HEX('#907028', '#504810'), '#B89868')
    pants = part(HEX('#403028',), '#584030')
    save('Brandon', apply(fr, [('body', jacket), ('all', pants)], {(248, 208, 184), (216, 152, 112)}))


def anabel():
    """"Splice onto a BW Lass or Ace Trainer (Female) body with short purple hair (#8868B8), recoloring her coat/shirt to
    lavender (#A888D8) and white (#F8F8F8)" - DiegoWT trLass: hair -> purple, top -> lavender, skirt -> white"""
    fr = base('trLass')
    hair = part(HEX('#584040', '#805848', '#403030', '#372424'), '#8868B8')
    top = part(HEX('#b8a028', '#e0d070', '#a08008'), '#A888D8')
    skirt = part(HEX('#c0c0d0', '#707078'), '#F8F8F8')
    save('Anabel', apply(fr, [('all', hair), ('body', top), ('body', skirt)], {(248, 208, 184), (216, 152, 112)}))


def bug_catcher():
    """Brennan 2026-12-04 18:54: "Bug Catchers - Crop the Youngster 4x4 walking sheet from The Spriters Resource -
    Pokemon Black / White Overworld Entities" - DiegoWT trYoungster (the Black/White youngster, 4x4 RPG Maker set).
    "Straw Hat: Recolor his cap to warm straw yellow (#E8C858 highlight, #B89030 shadow) and widen the brim by 1 pixel on
    each side." - the cap's light orange -> #E8C858, its mid orange -> #B89030, its dark edge a darker straw; the brim
    (the cap's widest row in its lower half) gets one more straw pixel and its outline on each side.
    "Outfit: Recolor his shirt to forest/olive green (#488840) and shorts to khaki (#C8A870)."
    "Bug Net: Draw a 1px wooden handle (#885830) and a 3x3 white/light-cyan mesh net (#E8F4F8) held at his side." - the
    handle goes up 4 pixels from his hand at the edge of his body (front: right of the picture; back: left; side: at his
    back, so it doesn't cover his face), the net on top of it beside his chest, with a dark outline so it shows on
    light ground."""
    fr = base('trYoungster')
    cap = {(248, 152, 40): hexc('#E8C858'), (200, 96, 0): hexc('#B89030'), (144, 64, 0): shade('#B89030', 0.7)}
    shirt = part(HEX('#f89828', '#c86000', '#904000'), '#488840')
    shorts = part(HEX('#d8d0e8', '#a8a0c8', '#9898b8', '#605850'), '#C8A870')
    skin = {(248, 208, 184), (216, 160, 120)}
    out = []
    for i, f in enumerate(fr):
        bb0 = f.getbbox()
        apply([f], [('body', shirt), ('body', shorts)], skin)
        px = f.load()
        # the cap: its rows only (the top 11 rows of him - his hair and eyebrows below share its oranges)
        for y in range(bb0[1], bb0[1] + 11):
            for x in range(32):
                if rgb(px[x, y]) in cap:
                    px[x, y] = cap[rgb(px[x, y])]
        # widen the brim
        split = bb0[1] + (bb0[3] - bb0[1]) * 62 // 100
        straw = {hexc('#E8C858')[:3], hexc('#B89030')[:3], shade('#B89030', 0.7)[:3]}
        rows = {y: [x for x in range(32) if rgb(px[x, y]) in straw] for y in range(bb0[1], split)}
        rows = {y: xs for y, xs in rows.items() if xs}
        top, bot = min(rows), max(rows)
        brim = max((y for y in rows if y >= (top + bot) // 2), key=lambda y: (rows[y][-1] - rows[y][0], y))
        for x0, step in ((rows[brim][0], -1), (rows[brim][-1], 1)):
            xa = x0 + step
            while px[xa, brim][3] and rgb(px[xa, brim]) not in straw and rgb(px[xa, brim]) == (0, 0, 0):
                break
            px[x0 + 2 * step, brim] = hexc('#B89030') if not (0 <= x0 + 2 * step < 32) else px[x0 + 2 * step, brim]
            px[x0 + step, brim] = hexc('#B89030')
            px[x0 + 2 * step, brim] = (0, 0, 0, 255)
        # the net
        bb = f.getbbox()
        hand = bb[1] + (bb[3] - bb[1]) * 75 // 100
        row = [x for x in range(32) if px[x, hand][3]]
        right = i not in (1, 5, 6)                         # front and side: right of the picture (from the side
        hx = row[-1] + 1 if right else row[0] - 1          # that is behind him, so the net doesn't cover his face);
        outer = 1 if right else -1                         # back: left of the picture
        for y in range(hand - 3, hand + 1):
            px[hx, y] = hexc('#885830')
        ny, nx = hand - 6, hx + outer                      # the net beside his chest, just outside his body
        for dy in range(-1, 4):
            for dx in range(-2, 3):
                x, y = nx + dx, ny + dy
                inner = 0 <= dy <= 2 and -1 <= dx <= 1
                if inner:
                    px[x, y] = hexc('#E8F4F8')
                elif not px[x, y][3]:
                    px[x, y] = hexc('#303038')
        out.append(f)
    save('BugCatcher', out)


if __name__ == '__main__':
    bug_catcher()
    drake()
    glacia()
    noland()
    greta()
    tucker()
    lucy()
    spenser()
    brandon()
    anabel()
