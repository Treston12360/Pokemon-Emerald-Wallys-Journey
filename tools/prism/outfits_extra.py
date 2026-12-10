#!/usr/bin/env python3
"""Project Prism P6b: the motions the other player outfits had no Black-White picture for.

Brennan 2026-12-09 19:57 (day-37 review, question 1 "A"): "Build all of them from each outfit's Black-White frames".
Before, with Black-White on, these showed today's outfit sprite (Prism_OwGfxInfo returned NULL for them):
  Ethan, Lyra, Lucas, Dawn, Hilbert, Hilda, Nate, Rosa, Elio, Selene: acro bike, watering, decorating;
  Calem: those three and surfing, field move; Serena: those three and mach bike, surfing, field move.

Made the way tools/prism/players_bw.py makes Brendan's, May's, Red's and Leaf's:
  acro bike  - the outfit's own Black-White bike frames, lifted, crouched or tilted like the game's acro frames (ACRO)
  watering   - its standing frames with the Wailmer Pail (players_bw.watering)
  decorating - its standing side frame holding the box (players_bw.decorating)
  Calem's surfing and field move, Serena's bike, surfing and field move - no sheet has them: each one's own
  Black-White head on Ethan's (Calem) or Lyra's (Serena) Black-White body for that motion, the body recoloured in
  their clothes (players_bw.swap / recolour); the field move's first three frames are the standing frame with the
  Poke Ball (players_bw.ball_frame), as for the players.

usage: python3 -I tools/prism/outfits_extra.py REPO [SHEET.png]
Writes graphics/prism/ow/<outfit>/<strip>.png + .pal and the stand-in graphics/prism/ow/game/<outfit>/<strip>.png
(players_bw.write_strip). Then: hicolor.py (graphics/prism/ow/hicolor_list.txt has them) and ow_layers.py.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import players_bw as PB  # noqa: E402

TEN = ['ethan', 'lyra', 'lucas', 'dawn', 'hilbert', 'hilda', 'nate', 'rosa', 'elio', 'selene']
OUTFITS = TEN + ['calem', 'serena']
NEW = {w: ['acro_bike', 'watering', 'decorating'] for w in TEN}
NEW['calem'] = ['surfing', 'field_move', 'acro_bike', 'watering', 'decorating']
NEW['serena'] = ['mach_bike', 'surfing', 'field_move', 'acro_bike', 'watering', 'decorating']

T = PB.T
# Calem (XY): blue jacket 4f69ae/354775/1f2945, dark shirt 424149/28272c, jeans 406888 - on Ethan's body (dark jacket
# 486060/384040/282838, red inside c03838/f06848, shoes b8b0d0/e8e8f8, grey 9890b0/9088a8)
# Serena (XY): black top 3c3c3c/402838, red skirt de383d/9d1a1d, pink e87578, dark stockings - on Lyra's body (red top
# c83838/f86860, blue overalls 386088/384050, yellow bag c89838/f8d858, brown 582020)
CLOTHES = {
    'calem': (T({'486060': '4f69ae', '384040': '354775', '282838': '1f2945', 'c03838': '424149', 'f06848': '66847b',
                 'b8b0d0': '424149', 'e8e8f8': '66847b', '9890b0': '406888', '9088a8': '406888'}),
              T({'486060': '406888', '384040': '354775', '282838': '1f2945', 'b8b0d0': '28272c', 'e8e8f8': '424149'})),
    # (day 38: Serena's top is black - Lyra's red top and overalls black above, the red skirt only in the bottom rows)
    'serena': (T({'c83838': '3c3c3c', 'f86860': '5a5a5e', '386088': '3c3c3c', '384050': '28272c', 'c89838': 'b92e2e',
                  'f8d858': 'e87578', '582020': '402838'}),
               T({'e8e8f8': '3c3c3c', 'c8c8d8': '402838', 'a8a0c8': '28272c', '386088': 'de383d', '384050': '9d1a1d',
                  'c83838': '28272c', 'f86860': '3c3c3c'})),          # (her shoes dark, as in her walking frames)
}
BODY = {'calem': 'ethan', 'serena': 'lyra'}


def decorating(stand_w, stand_s):
    """the box held against him (players_bw.decorating puts it 17 rows below Brendan's head top - on these outfits'
    sprites that is at the feet, away from the body): its top just under the chin (the head's height from the facing-
    you frame), its back edge 3 into his front there (day 37, Brennan on the watering pail: "to far from sprite")"""
    f = stand_w.copy()
    bb = f.getbbox()
    px = f.load()
    y = bb[1] + PB.head_height(stand_s)
    fronts = [min(x for x in range(32) if px[x, yy][3]) for yy in range(y, y + 6) if any(px[x, yy][3] for x in range(32))]
    x = (max(fronts) if fronts else bb[0]) - 3
    return PB.stamp(f, x, y, ['oooooo', 'ollllo', 'orryro', 'orryro', 'oddddo', 'oooooo'], PB.BOX)


# the raised hand with the Poke Ball in Ethan's and Lyra's field-move frames 3 and 4 (x0, y0, x1, y1), and colours
# that are not the hand or ball there (Lyra's pigtails)
BALL = {'ethan': {3: (22, 13, 28, 18), 4: (19, 8, 25, 13)}, 'lyra': {3: (2, 13, 9, 17), 4: (4, 13, 9, 17)}}
NOT_BALL = {'ethan': set(), 'lyra': {PB.hexc('582020')}}


def throw(f, i, b, put_head):
    g = put_head(f)
    x0, y0, x1, y1 = BALL[b][i]
    op, gp = f.load(), g.load()
    back = set()
    for y in range(y0, y1):
        for x in range(x0, x1):
            if op[x, y][3] and op[x, y][:3] not in NOT_BALL[b] and op[x, y][:3] != (0, 0, 0):
                gp[x, y] = op[x, y]
                back.add((x, y))
    for (x, y) in list(back):                         # their outline: black pixels touching them
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < 32 and 0 <= q[1] < 32 and q not in back and op[q][3] and op[q][:3] == (0, 0, 0) \
                    and not gp[q][3]:
                gp[q] = op[q]
    return PB.drop_floating(g, keep=6)


# day 40: the field-move throw frames on the outfit that looks most like them (see build)
REF = {'calem': 'hilbert', 'serena': 'hilda'}
PB.HEADCOL.setdefault('hilbert', {PB.hexc(h) for h in ('d85840', 'c03820', 'a8a0c8', 'e8e8f8')})
PB.HEADCOL.setdefault('hilda', {PB.hexc(h) for h in ('e8e8f8', 'a8a0c8', '685040', '403028')})
# the body's colours from the neck down, by rows below the neck: (first row, table) - the last matching row wins
REF_CLOTHES = {
    'calem': [(0, T({'5880e0': '4f69ae', '386088': '354775', '70b8c8': '66847b', 'e8e8f8': 'b8b0d0', '484850': '424149',
                     '303038': '28272c', 'a8a0c8': 'b8b0d0', '606068': '424149', 'c03820': '384040', 'd85840': '384040'})),
              (4, T({'484850': '406888', '303038': '384040', 'a8a0c8': '406888', 'c03820': '384040', 'd85840': '384040',
                     '606068': '406888'}))],
    'serena': [(0, T({'e8e8f8': '3c3c3c', 'a8a0c8': '402838', '484850': '28272c', '303038': '28272c', '606068': '3c3c3c',
                      '784040': '28272c', 'c84870': 'b92e2e', 'f08098': 'e87578', '485088': '3c3c3c'})),
               (3, T({'485088': 'b92e2e', '407898': 'de383d', 'a8a0c8': '9d1a1d', '606068': '9d1a1d', 'e8e8f8': 'ee5d3d',
                      '784040': '9d1a1d', 'c84870': 'b92e2e', 'f08098': 'e87578', '484850': '9d1a1d'})),
               (5, T({'d8a078': '3c3c3c', 'f8d0b8': '3c3c3c', 'a8a0c8': '3c3c3c', '484850': '3c3c3c', '303038': '28272c'}))],
}
# what comes back in front of the new head: (x0, y0, x1, y1, only these colours or None); never their hair
REF_KEEP = {
    'hilbert': {3: [(22, 14, 27, 21, None), (19, 20, 24, 22, ('5880e0', '386088', '70b8c8'))],
                4: [(20, 9, 26, 15, None), (18, 15, 23, 22, ('5880e0', '386088', '70b8c8')),
                    (4, 19, 11, 22, ('784040', 'f8d0b8', 'd8a078', '484850', '5880e0', '386088'))]},   # (his left fist)
    'hilda': {3: [(5, 14, 11, 22, None), (11, 19, 12, 22, None)],
              4: [(2, 15, 9, 20, None), (2, 14, 7, 15, None), (2, 20, 11, 22, None)]},
}
REF_HAIR = {'hilbert': ('685040',), 'hilda': ('685040', '403028')}
# the raised arm's sleeve in their colours (the ball keeps its own)
REF_SLEEVE = {'calem': T({'5880e0': '4f69ae', '386088': '354775', '70b8c8': '66847b'}), 'serena': {}}


def throw_ref(repo, who, i, head):
    b = REF[who]
    f = strip(repo, b, 'field_move')[i]
    neck = f.getbbox()[1] + PB.head_height(f)
    body = f.copy()
    px = body.load()
    for y in range(neck, 32):
        t = {}
        for y0, tab in REF_CLOTHES[who]:
            if y - neck >= y0:
                t = tab
        for x in range(32):
            if px[x, y][3] and px[x, y][:3] in t:
                px[x, y] = t[px[x, y][:3]] + (255,)
    # day 40 ("Head is still off of body", frame 4 of both): the ball beside the cap has the cap's colours, so the old
    # head's clearing took it in and the new head was centred on head and ball together - too far over. The pieces that
    # come back (ball, hand, fist) are left out of the clearing now, so the new head sits over the old head alone.
    bp = body.load()
    for x0, y0, x1, y1, only in REF_KEEP[b][i]:
        for y in range(y0, y1):
            for x in range(x0, x1):
                bp[x, y] = (0, 0, 0, 0)
    g = PB.swap(body, b, PB.head_height(f), head, 'S', margin=3)
    op, gp = f.load(), g.load()
    hair = {PB.hexc(h) for h in REF_HAIR[b]}
    back = set()
    for x0, y0, x1, y1, only in REF_KEEP[b][i]:
        only = {PB.hexc(h) for h in only} if only else None
        for y in range(y0, y1):
            for x in range(x0, x1):
                c = op[x, y]
                if not c[3] or c[:3] == (0, 0, 0) or c[:3] in hair or (only and c[:3] not in only):
                    continue
                gp[x, y] = REF_SLEEVE[who].get(c[:3], c[:3]) + (255,)
                back.add((x, y))
    for (x, y) in list(back):                         # their outline: black pixels touching them
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= q[0] < 32 and 0 <= q[1] < 32 and q not in back and op[q][3] and op[q][:3] == (0, 0, 0):
                gp[q] = op[q]
    return PB.drop_floating(g, keep=6)


def strip(repo, who, k):
    p = os.path.join(repo, 'graphics/prism/ow', who, k + '.png')
    return PB.strip_frames(p, 64 if k == 'fishing' else 32)


def build(repo):
    bodies = {b: {k: strip(repo, b, k) for k in ('normal', 'mach_bike', 'surfing', 'field_move')} for b in ('ethan', 'lyra')}
    out = {}
    for who in OUTFITS:
        walk = strip(repo, who, 'normal')
        st = {'S': walk[0], 'N': walk[1], 'W': walk[2]}
        m = {}
        if who in BODY:
            b = BODY[who]
            B = bodies[b]
            hb = PB.head_height(B['normal'][0])
            H = PB.heads(walk)
            table, low = CLOTHES[who]

            def S(f, d, hd=None):
                # day 38 ("this needs fixed" on Calem's and Serena's side field-move frames): the body is recoloured
                # first, all of it - recolouring after the swap from the old chin down left the chest in Ethan's and
                # Lyra's colours (the shoulders sit above the old chin) - then the head goes on (its own colours stay)
                bb = f.getbbox()
                lo = bb[1] + (bb[3] - bb[1]) * 72 // 100
                body = PB.recolour(f.copy(), table, below=0, low_table=low, low_from=lo)
                # (day 38: Ethan's cap brim reached past the 3-pixel margin in the side throw frames - a black line
                # was left in front of Calem's cap; 5 takes it, his hand stays)
                return PB.swap(body, b, hb, H[hd or d], d, margin=5 if b == 'ethan' else None)
            if 'mach_bike' in NEW[who]:
                m['mach_bike'] = [S(f, PB.DIRS9[i]) for i, f in enumerate(B['mach_bike'])]
            m['surfing'] = [S(f, d) for f, d in zip(B['surfing'], 'SSNNWW')]
            # day 39 (both side frames boxed again: "reference other sprites with this motion these are still wrong or
            # cut off."): every other outfit's field-move frames 3-4 face you, the Poke Ball raised beside the head.
            # Day 40: on Ethan's and Lyra's bodies the arm was still lost under Calem's and Serena's wider heads (Calem's
            # other arm, Serena's raised arm under her hair) - so these two now use the outfits that look most like
            # them doing this motion: Calem on Hilbert's (jacket, trousers, the ball by the right of his cap), Serena on
            # Hilda's (long hair, the ball by the left of her face). Their facing-you head goes on, the body takes
            # their clothes' colours, and the raised hand with the ball comes back in front of the hair.
            fm = [throw_ref(repo, who, i, H['S']) for i in (3, 4)]
            m['field_move'] = [PB.ball_frame(st['S'], k) for k in range(3)] + fm
        bike = m.get('mach_bike') or strip(repo, who, 'mach_bike')
        base = {'S': bike[0], 'N': bike[1], 'W': bike[2]}
        acro = list(bike[:9])
        for d, dy, ang in PB.ACRO:
            f = base[d]
            if ang:
                f = PB.tilt(f, ang)
            acro.append(PB.shift(f, dy))
        m['acro_bike'] = acro
        m['watering'] = [PB.watering(st[d], d, k) for d in 'SNW' for k in (0, 1)]
        m['decorating'] = [decorating(st['W'], st['S'])]
        out[who] = {k: m[k] for k in NEW[who]}
    return out


if __name__ == '__main__':
    repo = sys.argv[1]
    sets = build(repo)
    for who, m in sets.items():
        for k, fr in m.items():
            PB.write_strip(repo, who, k, fr)
    if len(sys.argv) > 2:
        rows = []
        for who, m in sets.items():
            for k, fr in m.items():
                K = 3
                im = Image.new('RGBA', (len(fr) * (32 * K + 4) + 4, 32 * K + 4), (200, 225, 205, 255))
                for i, f in enumerate(fr):
                    im.alpha_composite(f.resize((32 * K, 32 * K), Image.NEAREST), (4 + i * (32 * K + 4), 2))
                rows.append((who + ' ' + k, im))
        W = max(r.width for _, r in rows) + 150
        S = Image.new('RGBA', (W, sum(r.height + 4 for _, r in rows)), (255, 255, 255, 255))
        from PIL import ImageDraw
        d = ImageDraw.Draw(S)
        y = 0
        for t, r in rows:
            d.text((4, y + 4), t, fill=(0, 0, 0))
            S.alpha_composite(r, (150, y))
            y += r.height + 4
        S.save(sys.argv[2])
        print(sys.argv[2], S.size)
