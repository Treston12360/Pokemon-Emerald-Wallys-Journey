#!/usr/bin/env python3
"""The game's furniture and machines as Blender models: make_props.py [NAME ...]      (all of them without a name)

Run with Blender's Python (pip install bpy, or `blender -b -P make_props.py -- NAME`). Each function below builds one prop
out of the kit (wjkit.py), its colours and pieces of picture taken from the game's own drawings; it is written as
props/NAME.glb. PLACES (places_*.json beside this file) say where each stands; glb_to_game.py puts them there.
"""
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wjkit import Art, Prop, Rect, PROPS, ALL, prop, paint  # noqa: E402


# --- the houses' chair -----------------------------------------------------------------------------------------------
CHAIR = dict(o='#414a6a', l='#ffcd8b', m='#f68b62', d='#cd6239', k='#ac5a31', g='#8b8b94')


def chair(name, back):
    """The orange chair of the towns' houses (General building 0x344, 0x345 and its like), `back`: which side its back is on
    (E, W, N, S). Brennan: "chairs need to be 3D" - the old one was a slab 5 px high with a 5 px lip for a back."""
    p = Prop(name, 1, 1)
    c = {k: p.color(v) for k, v in CHAIR.items()}
    seat = p.add(paint('''
        mmmmmmmmmm
        mllllllllm
        mllmllmllm
        mlllmmlllm
        mllmllmllm
        mlllmmlllm
        mllmllmllm
        mllllllllm
        mmmmmmmmmm''', **CHAIR))
    rim = p.add(paint('''
        mmmmmmmmmmmm
        dddddddddddd
        kkkkkkkkkkkk
        oooooooooooo''', **CHAIR))
    inner = p.add(paint('''
        oooooooooo
        ommmmmmmmo
        omllllllmo
        omllllllmo
        omllllllmo
        omllllllmo
        omllllllmo
        ommmmmmmmo
        ommmmmmmmo''', **CHAIR))
    outer = p.add(paint('''
        oooooooooo
        oddddddddo
        odkkkkkkdo
        odkkkkkkdo
        odkkkkkkdo
        odkkkkkkdo
        odkkkkkkdo
        oddddddddo
        okkkkkkkko''', **CHAIR))
    edge = p.add(paint('''
        oooo
        olmo
        olmo
        olmo
        olmo
        olmo
        olmo
        olmo
        odko''', **CHAIR))
    crown = p.add(paint('''
        oooooooooo
        ollllllllo
        ommmmmmmmo
        oooooooooo''', **CHAIR))
    leg = p.add(paint('''
        og
        og
        og
        oo''', **CHAIR))
    # built with its back in the east, seat to the west; then turned
    for x, z in ((2.5, 4.0), (2.5, 11.5), (11.5, 4.0), (11.5, 11.5)):
        p.box(x, 0, z, x + 2, 4, z + 2, leg, None, leg, leg, leg)
    p.box(2, 4, 3.5, 14, 7, 14, rim, None, rim, rim, rim, c['k'])
    p.quad((2, 7, 3.5), (14, 7, 3.5), (14, 7, 14), (2, 7, 14), c['d'])
    p.box(2.5, 7, 4, 10.5, 8.2, 13.5, c['m'], seat, c['d'], None, c['d'])
    p.box(10.5, 7, 3.5, 14, 16, 14, edge, crown.turn(), inner, outer, edge.flip())
    p.moved(turn={'E': 0, 'S': 1, 'W': 2, 'N': 3}[back], about=(8, 8.75))
    return p


@prop
def chair_e():
    return chair('chair_e', 'E')


@prop
def chair_w():
    return chair('chair_w', 'W')


def main():
    names = [a for a in sys.argv[1:] if not a.startswith('-')] or list(ALL)
    if '--' in sys.argv:
        names = sys.argv[sys.argv.index('--') + 1:] or list(ALL)
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if names == list(ALL) and not [a for a in sys.argv[1:] if not a.startswith('-')]:
        names = None                           # (all of them, those of the other files too)
    for f in sorted(os.listdir(HERE)):         # the rooms' props: props_houses.py, props_centers.py ...
        if f.startswith('props_') and f.endswith('.py'):
            __import__(f[:-3])
    for n in names or list(ALL):
        ALL[n]().save()


# --- Route 111: Trainer Hill -----------------------------------------------------------------------------------------
@prop
def trainer_hill():
    """Trainer Hill on its rock (Route 111, 29..33 x 106..111). Brennan, on the two back corners of its roof: "there is rock
    all the way up to where the roof is, shouldnt be like this, shouldnt be there, should be a tall building". The old model
    was a box with the drawing's own rock left in the corners of its flat roof, 36 px high. This one has the drawing's outline
    (the bay in front and behind), its glass pyramid, and four more storeys of its windows: 71 px."""
    a = Art('Route111')
    pic = a.cut(464, 1680, 544, 1792)          # the drawing, from row 105 on
    H, CORNICE, OLD = 71, 6, 39                # its height, the cornice's, and how high it is drawn
    p = Prop('trainer_hill', 5, 6, 0x071)

    def drop(x):                               # how much lower the drawing's edge hangs at column x (the bay)
        x = x if x < 40 else 79 - x
        return 0 if x < 18 else 1 + (x - 18) // 2

    def wall(x0, x1):
        """the face over columns x0..x1 as it stands, unslanted, its storeys repeated down (8 px each)"""
        im = Image.new('RGBA', (x1 - x0, H))
        for x in range(x0, x1):
            bay = 18 <= x < 62
            for t in range(H):
                y = 58 + t
                if y >= 72:
                    y = 81 if bay else 72 + (y - 72) % 8      # (81: between two of the bay's windows)
                im.putpixel((x - x0, t), pic.getpixel((x, min(y + drop(x), 111))))
        if x0 >= 18 and x1 <= 62:                             # the bay's windows, drawn aslant there: straight here
            west = x1 <= 40
            a0 = (25 if west else 46) - x0
            frame = (74, 148, 131, 255) if west else (49, 106, 90, 255)
            for t in range(17, H, 8):
                for i in range(-1, 10):
                    for j in range(-1, 4):
                        if t + j < H:
                            edge = i in (-1, 9) or j in (-1, 3)
                            dark = (i if west else 8 - i) < 4 - j
                            im.putpixel((a0 + i, t + j), frame if edge else (98, 172, 238, 255) if dark else (156, 213, 255, 255))
        return im
    left, bayl, bayr, right = wall(1, 18), wall(18, 40), wall(40, 62), wall(62, 79)
    fl, fbl, fbr, fr = p.add(left), p.add(bayl), p.add(bayr), p.add(right)

    def side(im):                              # a side wall, 34 px deep: the front's strip and its mirror image
        w = Image.new('RGBA', (34, H))
        w.paste(im, (0, 0))
        w.paste(im.transpose(Image.FLIP_LEFT_RIGHT), (17, 0))
        return p.add(w)
    west, east = side(left), side(right)
    out = [(0, 47), (18, 47), (40, 36), (62, 47), (80, 47), (80, 81), (62, 81), (40, 92), (18, 81), (0, 81)]
    q = lambda a, b, tex: p.quad((a[0], H, a[1]), (b[0], H, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1]), tex)
    q(out[9], out[8], fl), q(out[8], out[7], fbl), q(out[7], out[6], fbr), q(out[6], out[5], fr)     # the front
    q(out[5], out[4], east), q(out[0], out[9], west)
    q(out[4], out[3], fr), q(out[3], out[2], fbr), q(out[2], out[1], fbl), q(out[1], out[0], fl)     # the back
    # the roof: the drawing laid on the outline
    roof = p.add(pic.crop((0, 12, 80, 72)))
    uv = lambda x, y: (roof.x0 + x, roof.y0 + y - 12)       # a place of the drawing
    top = lambda pt: uv(pt[0], pt[1] - OLD + 16)
    for t in ((0, 1, 8), (0, 8, 9), (1, 2, 3), (1, 3, 6), (1, 6, 8), (6, 7, 8), (3, 4, 5), (3, 5, 6)):
        tri = [out[k] for k in t]
        p.tri(*[(x, H, z) for x, z in tri], uv=[top(v) for v in tri])
    # the glass pyramid on its six-sided foot, 6 px, its point 16 px up
    hexa, foot, tip = [(40, 53), (55, 60), (55, 74), (40, 81), (25, 74), (25, 60)], 6, 16
    at = lambda v, h: uv(v[0], v[1] - 23 - h)
    dark, mid = p.color((74, 148, 131)), p.color((98, 197, 180))
    for k in range(6):
        a1, b1 = hexa[k], hexa[(k + 1) % 6]
        if k in (2, 3):                        # the two front sides, as drawn
            tex = [at(b1, foot), at(a1, foot), at(a1, 0), at(b1, 0)]
        else:
            tex = dark if k in (0, 1) else mid
        p.quad((b1[0], H + foot, b1[1]), (a1[0], H + foot, a1[1]), (a1[0], H, a1[1]), (b1[0], H, b1[1]), tex)
        p.tri((40, H + tip, 67), (b1[0], H + foot, b1[1]), (a1[0], H + foot, a1[1]), [uv(40, 33), at(b1, foot), at(a1, foot)])
    return p


# --- Mt. Chimney: Team Magma's machine -------------------------------------------------------------------------------
@prop
def chimney_machine():
    """The machine on the walkway over the crater (Mt. Chimney 14,6): a case with a control panel, on it the meteorite in its glass,
    held by orange clamps. The old model was the drawing folded into a box, the rock it is drawn on still round the glass
    (Brennan, on the rock behind it: "fix coloration and weird rock")."""
    pic = Art('MtChimney').cut(224, 80, 240, 112, (1,))      # (14,5) over (14,6), without the rock behind
    p = Prop('chimney_machine', 1, 1, 0x271)
    pal = dict(o='#41496a', d='#626283', g='#83838b', y='#c5c594', w='#e6dede', a='#e69452', b='#eeb48b', k='#394162')
    front = Image.new('RGBA', (16, 8), (65, 73, 106, 255))
    front.paste(pic.crop((0, 24, 16, 32)), (0, 0), pic.crop((0, 24, 16, 32)))
    side = p.add(paint('''
        oooooooooo
        oyyyyyyyyo
        oggggggggo
        ogogogogdo
        ogogogogdo
        ogogogogdo
        oddddddddo
        oooooooooo''', **pal))
    lid = p.add(paint('''
        oooooooooooooooo
        oyddddddddddddyo
        oydkkkkkkkkkkdyo
        oydkkkkkkkkkkdyo
        oydkkkkkkkkkkdyo
        oydkkkkkkkkkkdyo
        oydkkkkkkkkkkdyo
        oywddddddddddwyo
        oywwwwwwwwwwwwyo
        oooooooooooooooo''', **pal))
    p.box(0.5, 0, 4, 15.5, 8, 14, p.add(front), lid, side, side.flip(), side)
    rail = p.add(paint('''
        ooo
        owo
        oyo''', **pal))
    c = {k: p.color(v) for k, v in pal.items()}
    for x in (0.5, 13.5):
        p.box(x, 8, 4.5, x + 2, 9.6, 13.5, rail, c['g'], c['y'], c['y'], rail)
    glass = pic.crop((4, 9, 12, 22))
    under = Image.new('RGBA', glass.size)
    for y in range(glass.height):                            # the glass the rock was seen through: its own two blues
        for x in range(glass.width):
            under.putpixel((x, y), (148, 180, 222, 255) if (x + y) % 2 else (123, 156, 205, 255))
    under.paste(glass, (0, 0), glass)
    tex = p.add(under)
    p.lathe(8, 9, [(0.0, 23, 0.0), (1.9, 22.5, 0.03), (3.3, 21, 0.1), (4.3, 18.6, 0.27), (4.6, 15.5, 0.5), (4.6, 12, 0.76),
                   (4.2, 9.6, 0.93), (4.0, 8, 1.0)], tex, 16)
    p.lathe(8, 9, [(5.2, 10, 0.0), (5.6, 8, 1.0)], c['d'], 12, cap=c['o'])
    for x, z in ((3.0, 10.6), (11.0, 10.6), (3.0, 5.4), (11.0, 5.4)):
        p.box(x, 8, z, x + 2, 12, z + 2, c['a'], c['b'], c['a'], c['a'], c['a'])
    return p


# --- The Battle Palace's grounds (Battle Frontier): the gate and the railings of the deck ------------------------------
# Brennan: "archway and surrounding walls need to be 3D"; his boxes on the gate's end, the railings lying on the deck and
# the deck's east side. The game's own drawing, stood up: a point of a front 1 px up the picture is 1 px high.

@prop
def palace_gate():
    """The gate (36..42, 36..40): two walls between posts, a beam over the way through, a roof of tiles with a ridge."""
    pic = Art('BattleFrontier_OutsideEast').cut(576, 576, 688, 656)
    p = Prop('palace_gate', 7, 5, 0x001)
    line, wood, light, white, shade = (p.color(c) for c in ('#414a6a', '#cd9c52', '#d5b46a', '#ffffff', '#bdcde6'))
    dark, tile, rib, grey, snow = (p.color(c) for c in ('#29315a', '#62627b', '#414a6a', '#83838b', '#dee6ee'))
    ZC = 71                                    # the wall's middle, north to south
    # posts, 8 px square: the drawn front, its plain length twice over up to the roof
    front = Image.new('RGBA', (8, 60))
    front.paste(pic.crop((0, 41, 8, 56)), (0, 0))
    front.paste(pic.crop((0, 30, 8, 75)), (0, 15))
    for y in range(60):                        # (the grass beside its foot)
        for x in (0, 7):
            front.putpixel((x, y), (65, 74, 106, 255))
    f = p.add(front)
    plain = Image.new('RGBA', (8, 60))
    for y in range(60):
        plain.paste(pic.crop((0, 44, 8, 45)), (0, y))
    side = p.add(plain)
    for x in (0, 24, 80, 104):
        p.box(x, 0, ZC - 4, x + 8, 60, ZC + 4, f, None, side, side, side)
    # the walls between them, plaster, down to the foot beam
    for x0, x1 in ((8, 24), (88, 104)):
        p.box(x0, 5, ZC - 2, x1, 60, ZC + 2, white, None, None, None, white)
    # over the way through: plaster above the beam
    p.box(32, 37, ZC - 2, 80, 60, ZC + 2, white, None, None, None, white, white)
    # the shade the roof drops on the plaster, as drawn
    for x0, x1 in ((8, 24), (32, 80), (88, 104)):
        for z, a, b in ((ZC + 2.05, x0, x1), (ZC - 2.05, x1, x0)):
            p.quad((a, 60, z), (b, 60, z), (b, 43, z), (a, 43, z), shade)
    beam = Image.new('RGBA', (116, 5), (205, 156, 82, 255))
    for x in range(116):
        for y in (0, 4):
            beam.putpixel((x, y), (65, 74, 106, 255))
    for x in (0, 115):
        for y in range(5):
            beam.putpixel((x, y), (65, 74, 106, 255))
    long_ = p.add(beam)
    short = Image.new('RGBA', (36, 5), (205, 156, 82, 255))
    short.paste(beam.crop((0, 0, 18, 5)), (0, 0))
    short.paste(beam.crop((98, 0, 116, 5)), (18, 0))
    short = p.add(short)
    end = p.add(beam.crop((0, 0, 5, 5)))
    top = wood
    p.box(-2, 33, ZC - 3, 114, 38, ZC + 3, long_, top, end, end, long_, line)
    for x in (-2, 78):
        p.box(x, 1, ZC - 3, x + 36, 6, ZC + 3, short, top, end, end, short)
    # the square pegs where beams and posts cross, a little proud of both
    peg = p.add(pic.crop((1, 35, 7, 40)))
    for x in (0, 24, 80, 104):
        for y in (1, 33):
            p.box(x + 1, y, ZC - 4.3, x + 7, y + 5, ZC + 4.3, peg, None, None, None, peg)
    # the roof: from the ridge down to eaves 7 px past the posts, both ways
    X0, X1 = -3, 115
    ridge, eave = (62.0, 3.0), (55.0, 11.0)    # (height, distance from the middle)
    valley, tiles = p.add(pic.crop((6, 12, 10, 27))), p.add(pic.crop((2, 12, 6, 27)))
    cap = p.add(pic.crop((2, 25, 6, 28)))
    for s in (1, -1):
        def at(x, t, up=0.0):
            h = ridge[0] + (eave[0] - ridge[0]) * t + up
            return (x, h, ZC + s * (ridge[1] + (eave[1] - ridge[1]) * t))
        def face(xa, xb, tex, up=0.0):
            if s > 0:
                p.quad(at(xa, 0, up), at(xb, 0, up), at(xb, 1, up), at(xa, 1, up), tex)
            else:
                p.quad(at(xb, 0, up), at(xa, 0, up), at(xa, 1, up), at(xb, 1, up), tex)
        x = X0
        while x < X1:                          # (the drawing's ribs stand at 2..6 of every 8 px)
            k = (x - 2) % 8
            n = min(X1, x + (4 - k if k < 4 else 8 - k))
            if k < 4:
                a = k / 4.0
                face(x, n, tiles.part(a, 0, min(1.0, a + (n - x) / 4.0), 1), 1.2)
                for xx, turn in ((x, 0), (n, 1)):
                    q = [at(xx, 0, 1.2), at(xx, 1, 1.2), at(xx, 1), at(xx, 0)]
                    p.quad(*(q if (turn == 0) == (s > 0) else [q[1], q[0], q[3], q[2]]), tex=dark)
                z = ZC + s * eave[1]
                q = [(x, eave[0] + 1.2, z), (n, eave[0] + 1.2, z), (n, eave[0] - 2, z), (x, eave[0] - 2, z)]
                p.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), tex=cap.part(a, 0, min(1.0, a + (n - x) / 4.0), 1))
            else:
                face(x, n, valley.part((k - 4) / 4.0, 0, min(1.0, (k - 4) / 4.0 + (n - x) / 4.0), 1))
                z = ZC + s * eave[1]
                q = [(x, eave[0], z), (n, eave[0], z), (n, eave[0] - 2, z), (x, eave[0] - 2, z)]
                p.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), tex=dark)
            x = n
        # under the eaves
        q = [(X0, eave[0] - 2, ZC + s * eave[1]), (X1, eave[0] - 2, ZC + s * eave[1]), (X1, ridge[0] - 2, ZC), (X0, ridge[0] - 2, ZC)]
        p.quad(*(q if s > 0 else [q[1], q[0], q[3], q[2]]), tex=line)
    # its gable ends: the pale board along the slope, the plaster under it
    for x, east in ((X0, False), (X1, True)):
        o = [(x, eave[0], ZC + eave[1]), (x, ridge[0], ZC + ridge[1]), (x, ridge[0], ZC - ridge[1]), (x, eave[0], ZC - eave[1])]
        lo = [(x, v[1] - 2.2, v[2]) for v in o]
        for i in range(3):
            q = [o[i + 1], o[i], lo[i], lo[i + 1]] if not east else [o[i], o[i + 1], lo[i + 1], lo[i]]
            p.quad(*q, tex=snow)
    # the ridge: a low band of tiles between two capped rows
    band = Image.new('RGBA', (int(X1 - X0), 8))
    for x in range(band.width):
        for y in range(8):
            band.putpixel((x, y), pic.getpixel(((x + X0) % 8 + 8, 4 + y)))
    band = p.add(band)
    lid = Image.new('RGBA', (8, 6))
    for y, c in enumerate(((41, 49, 90), (131, 131, 139), (222, 230, 238), (222, 230, 238), (131, 131, 139), (41, 49, 90))):
        for x in range(8):
            lid.putpixel((x, y), c + (255,))
    lid = p.add(lid)
    p.box(X0 - 1, ridge[0] - 2, ZC - 3, X1 + 1, 70, ZC + 3, None, lid, dark, dark, None)
    for z, a, b in ((ZC + 3, X0, X1), (ZC - 3, X1, X0)):
        p.quad((a, 70, z), (b, 70, z), (b, 62, z), (a, 62, z), band)
    return p


def palace_rail(p, posts, runs, foot=0.0):
    """The deck's railing in the prop p: posts [(x, z), ...] and runs [(x0, z0, x1, z1), ...] between them, 19 px high."""
    a = Art('BattleFrontier_OutsideEast')
    post = Image.new('RGBA', (8, 16))
    src = a.cut(37 * 16 + 8, 30 * 16 + 8, 38 * 16, 31 * 16 + 8)
    post.paste(src, (0, 0))
    knob = p.add(paint('''
        dgggggdd
        dgwwwwgd
        dggggggd
        dddddddd''', d='#414a6a', g='#62627b', w='#83838b'))
    lid = p.add(paint('''
        dddddddd
        dggggggd
        dggwwggd
        dgwwwwgd
        dgwwwwgd
        dggwwggd
        dggggggd
        dddddddd''', d='#414a6a', g='#62627b', w='#83838b'))
    body = p.add(post)
    for x, z in posts:
        p.lathe(x, z, [(3.6, 18.5, 0.0), (3.6, 1.2, 0.93), (4.1, 0.8, 0.95), (4.1, 0.0, 1.0)], body, 12)
        p.lathe(x, z, [(2.6, 23.0, 0.0), (4.2, 21.6, 0.3), (4.2, 18.8, 0.9), (3.4, 18.0, 1.0)], knob, 12, cap=lid)
    c = {k: p.color(v) for k, v in dict(line='#62627b', dark='#414a6a', pale='#eee6a4', mid='#decd83', wood='#cd9c52', foot='#d5b46a').items()}
    bar = p.add(paint('''
        pppppppp
        pppppppp
        mmmmmmmm
        dddddddd''', p='#eee6a4', m='#decd83', d='#414a6a'))
    # the key pattern, clear between its lines: a piece of the drawing, 8 px long
    fret = paint('''
        .d....d.
        .d....d.
        .d....d.
        .dddddd.''', d='#62627b')
    for x0, z0, x1, z1 in runs:
        along = x1 - x0 if z0 == z1 else z1 - z0
        n = int(round(along))
        im = Image.new('RGBA', (min(n, 128), 4), (0, 0, 0, 0))
        for x in range(im.width):
            for y in range(4):
                im.putpixel((x, y), fret.getpixel((x % 8, y)))
        fr = p.add(im)

        def rail(y0, y1, half, front, top, end):
            if z0 == z1:
                p.box(x0, y0, z0 - half, x1, y1, z0 + half, front, top, end, end, front, c['dark'])
            else:
                p.box(x0 - half, y0, z0, x0 + half, y1, z1, end, top, front, front, end, c['dark'])
        rail(16.4, 19, 1.5, bar, c['pale'], c['mid'])
        rail(8.8, 11, 1.2, bar, c['pale'], c['mid'])
        rail(foot, 4, 1.2, c['foot'], c['wood'], c['foot'])
        if z0 == z1:                             # (the pattern's two sides on one thin sheet)
            p.quad((x0, 8.8, z0), (x1, 8.8, z0), (x1, 4, z0), (x0, 4, z0), fr)
            p.quad((x1, 8.8, z0), (x0, 8.8, z0), (x0, 4, z0), (x1, 4, z0), fr)
        else:
            p.quad((x0, 8.8, z1), (x0, 8.8, z0), (x0, 4, z0), (x0, 4, z1), fr)
            p.quad((x0, 8.8, z0), (x0, 8.8, z1), (x0, 4, z1), (x0, 4, z0), fr)
    return p


@prop
def palace_rail_front():
    """One front railing (33..37, 30..31): two posts, the rail between them, and the side rail's last piece."""
    return palace_rail(Prop('palace_rail_front', 5, 2, 0x286), [(4, 27), (68, 27)], [(7, 27, 65, 27), (4, 0, 4, 24)])


@prop
def palace_rail_front_east():
    """The other one (41..45, 30..31)."""
    return palace_rail(Prop('palace_rail_front_east', 5, 2, 0x286), [(12, 27), (76, 27)], [(15, 27, 73, 27), (76, 0, 76, 24)])


@prop
def palace_rail_side():
    """The west side (33..34, 24..29): the corner post, the back rail as far as the Palace's middle, the side rail."""
    return palace_rail(Prop('palace_rail_side', 2, 6, 0x286), [(4, 16)], [(7, 16, 104, 16), (4, 19, 4, 96)])


@prop
def palace_rail_side_east():
    """The east side (44..45, 24..29)."""
    return palace_rail(Prop('palace_rail_side_east', 2, 6, 0x286), [(28, 16)], [(-72, 16, 25, 16), (28, 19, 28, 96)])



# --- Route 119: the Weather Institute's roof --------------------------------------------------------------------------
@prop
def weather_roof():
    """What stands on the Weather Institute's roof (Brennan: "top of the weather institute needs to be 3D"): over each round end
    a drum with the glass dome and two small round caps, and between them the roof plate with its rows of sunk vents. The old
    model keeps its walls; this is set `onto` it (its roof lies 56 px up; a place y of the drawing is z = y + 58 there)."""
    pic = Art('Route119').cut(16, 416, 192, 480)
    p = Prop('weather_roof', 11, 8, 0x001)
    C = dict(tan='#e6d5ac', brown='#bda483', pale='#f6eebd', grey='#7b7b7b', line='#414a6a')
    c = {k: p.color(v) for k, v in C.items()}
    rgb = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for k, v in C.items()}

    def side(names):
        im = Image.new('RGBA', (4, len(names)))
        for y, n in enumerate(names):
            for x in range(4):
                im.putpixel((x, y), rgb[n])
        return p.add(im)
    # the plate: 2 px over the old roof, x 48..128, z 62..114, the vents sunk in it to the old one
    TOP, LOW, F = 58.0, 56.05, 114.5                           # (its front edge a little past the wall)
    rows = [(10, range(49, 129, 8)), (18, range(57, 121, 8)), (26, range(57, 121, 8)), (34, range(57, 121, 8)),
            (42, range(57, 121, 8)), (50, range(49, 129, 8))]
    lay = lambda x0, z0, x1, z1: x1 > x0 and p.quad((x0, TOP, z0), (x1, TOP, z0), (x1, TOP, z1), (x0, TOP, z1), c['tan'])
    z = 62.0
    wall_, floor_ = side(['grey', 'brown']), side(['tan', 'pale', 'pale', 'pale'])
    for y, xs in rows:
        z0, z1 = y + 60.0, y + 63.5
        lay(48, z, 128, z0)
        x = 48
        for a in xs:
            lay(x, z0, a, z1)
            b = a + 7
            p.quad((a, TOP, z0), (b, TOP, z0), (b, LOW, z0), (a, LOW, z0), wall_)                     # north wall, seen
            p.quad((a, LOW, z0), (b, LOW, z0), (b, LOW, z1), (a, LOW, z1), floor_)
            p.quad((a, TOP, z1), (a, TOP, z0), (a, LOW, z0), (a, LOW, z1), c['grey'])
            p.quad((b, TOP, z0), (b, TOP, z1), (b, LOW, z1), (b, LOW, z0), c['grey'])
            x = b
        lay(x, z0, 128, z1)
        z = z1
    lay(48, z, 128, F)
    for sx in (0, 1):                                          # its slanted ends to the towers, and its front edge
        X = (lambda x: x) if not sx else (lambda x: 176 - x)
        q = [(X(33), TOP, 66.0), (X(48), TOP, 62.0), (X(48), TOP, F), (X(33), TOP, 104.5)]
        p.quad(*(q if not sx else [q[1], q[0], q[3], q[2]]), tex=c['tan'])
        e = [(X(33), TOP, 104.5), (X(48), TOP, F), (X(48), 55.5, F), (X(33), 55.5, 104.5)]
        p.quad(*(e if not sx else [e[1], e[0], e[3], e[2]]), tex=c['brown'])
    p.quad((48, TOP, F), (128, TOP, F), (128, 55.5, F), (48, 55.5, F), c['brown'])
    p.quad((128, TOP, 62), (48, TOP, 62), (48, 56, 62), (128, 56, 62), c['brown'])

    def ring(cx, cz, rx, rz, y, n):
        return [(cx + rx * math.sin(2 * math.pi * k / n), y, cz + rz * math.cos(2 * math.pi * k / n)) for k in range(n + 1)]

    def drum(cx, cz, rx, rz, y0, y1, wall, lid, uv, n=24):
        a, b = ring(cx, cz, rx, rz, y1, n), ring(cx, cz, rx, rz, y0, n)
        for k in range(n):
            p.quad(a[k], a[k + 1], b[k + 1], b[k], wall)
            p.tri((cx, y1, cz), a[k + 1], a[k], [uv(cx, cz), uv(a[k + 1][0], a[k + 1][2]), uv(a[k][0], a[k][2])])
        return lid
    for east in (0, 1):
        X = (lambda x: x) if not east else (lambda x: 176 - x)
        # the tower's top: lit from the middle of the house, in the drawing's three colours and its dither
        lid = Image.new('RGBA', (50, 40), rgb['brown'])
        for y in range(40):
            for x in range(50):
                dx, dz = (x - 24.5) / 24.0, (y - 19.5) / 18.5
                s = (dx if not east else -dx) * 0.95 - dz * 0.12
                d = 0.07 if (x + y) % 2 else -0.07
                lid.putpixel((x, y), rgb['pale' if s + d > 0.58 else 'tan' if s + d > 0.2 else 'brown'])
                if dx * dx + dz * dz > 0.93:
                    lid.putpixel((x, y), rgb['line'])
        t = p.add(lid)
        CX, CZ = X(32), 85.5
        drum(CX, CZ, 24, 18.7, 56, 60, side(['line', 'brown', 'brown', 'brown']), t,
             lambda x, z: (t.x0 + 25 + (x - CX), t.y0 + 20 + (z - CZ)), 32)
        # the two small round caps
        for mx, my, r, cz, h in ((18.6, 37.5, 6.6, 94.3, 63.5), (32.6, 40.6, 5.0, 98.2, 63.0)):
            cx = X(mx)
            im = pic.crop((int(round(cx)) - 8, int(my) - 8, int(round(cx)) + 8, int(my) + 8))
            q = p.add(im)
            k = 0.80
            drum(cx, cz, r, r, 60, h, side(['line', 'tan', 'brown']), q,
                 lambda x, z, q=q, cx=cx, cz=cz, my=my: (q.x0 + 8 + (cx - round(cx)) + (x - cx) * k, q.y0 + 8 + (my - int(my)) + (z - cz) * k), 16)
        # the glass dome: the drawing laid on it as it is seen from the front, half the way up the picture
        cx, cz, rx, rz, hh, y0 = X(32.0), 80.3, 13.4, 11.2, 10.5, 60.0
        im = pic.crop((int(cx) - 15, 7, int(cx) + 15, 35))
        g = p.add(im)
        MY, RY = 21.0, 12.2                                    # the drawn circle's middle and half height

        def gu(x, y, z):
            u, v = (x - cx) / rx, ((z - cz) - (y - y0) * 1.0) / math.hypot(rz, hh)
            v = v + 0.10                                       # (the drawn circle hangs a little lower than its foot's middle)
            n = math.hypot(u, v)
            if n > 0.90:
                u, v = u * 0.90 / n, v * 0.90 / n
            return (g.x0 + 15 + u * 12.6, g.y0 + (MY - 7) + v * RY)
        up, n = [0.0, 0.28, 0.55, 0.78, 0.94], 24
        rs = [ring(cx, cz, rx * math.sqrt(1 - t * t), rz * math.sqrt(1 - t * t), y0 + hh * t, n) for t in up]
        for a, b in zip(rs[1:], rs):
            for k in range(n):
                q = [a[k], a[k + 1], b[k + 1], b[k]]
                p.quad(*q, tex=[gu(*v) for v in q])
        for k in range(n):
            tr = [(cx, y0 + hh, cz), rs[-1][k + 1], rs[-1][k]]
            p.tri(*tr, uv=[gu(*v) for v in tr])
        drum(cx, cz, rx + 0.9, rz + 0.9, 59.8, 60.8, c['line'], c['line'], lambda x, z: (c['line'].uv[0]), 24)
    return p



# --- The Battle Tower's front (Battle Frontier) -----------------------------------------------------------------------
def tower(name, folded):
    """The Battle Tower's front between its two red pillars (map pixels 174..354), set `onto` the old tower (8,0), whose own is taken
    out: Brennan, on the lobby: "Front wall is caving in here". The drawing folds it - the glass runs back to a pale pillar on
    either side and comes forward again to the doors - and the old model had that drawing painted on a flat wall. Here every
    column of the drawing is let down by as much as the fold sets it back, so its frames run level, and put on walls that do
    fold (folded=True), or on a straight front (False), with a flat canopy over the lobby."""
    a = Art('BattleFrontier_OutsideEast')
    X0, X1 = 174, 354
    pic = a.cut(X0, 0, X1, 256)
    p = Prop(name, 17, 16, 0x001)
    BACK, FRONT, UNDER, OVER, TOP = 232.0, 248.0, 32, 37, 320          # z, z, heights
    # the plan: (from, to, set forward at either end)
    plan = [(174, 176, 16, 16), (176, 208, 16, 0), (208, 224, 0, 0), (224, 240, 0, 8), (240, 288, 8, 8), (288, 304, 8, 0),
            (304, 320, 0, 0), (320, 352, 0, 16), (352, 354, 16, 16)]

    def foot(x, late=0):                       # the first row of the drawing under the wall at column x (late: the storeys'
        x = x if x < 264 else 527 - x          # frames take their steps a column later than the lobby's foot)
        if x < 176:
            return 248
        if x < 208:
            return 248 - (x - 176 + late) // 2
        if x < 224:
            return 232
        return min(240, 233 + (x - 224 - late) // 2)
    line, dusk, blue, grey, tan, pale = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,) for c in
                                         ('#414a6a', '#62627b', '#4a73ac', '#8b8b94', '#b4b4a4', '#cdcdc5'))

    def lobby(x0, x1):                         # 32 px high; the top row is under the canopy
        im = Image.new('RGBA', (x1 - x0, UNDER))
        for x in range(x0, x1):
            f = foot(x)
            for t in range(UNDER):             # t px over the ground
                y = f - 1 - t
                if 208 <= x < 224 or 304 <= x < 320:         # the pale pillars: their pattern goes on, 8 px long
                    c = pic.getpixel((x - X0, 223 + (8 - t % 8))) if t < 27 else grey
                elif 240 <= x < 288:                         # the doors and the fluted walls beside them
                    c = pic.getpixel((x - X0, max(y, 216)))
                elif y >= 226:
                    c = pic.getpixel((x - X0, min(y, 247)))
                else:                                        # the windows: as high as the outermost one, level
                    top = 216 + (31 - t)
                    c = pic.getpixel((x - X0, top)) if top < 226 else pic.getpixel((x - X0, 226))
                im.putpixel((x - x0, UNDER - 1 - t), c)
        return p.add(im)

    def glass(x0, x1):                         # one storey, 16 px, that goes on up: its frames level
        im = Image.new('RGBA', (x1 - x0, 16))
        for x in range(x0, x1):
            for t in range(16):
                y = foot(x, 1) - 1 - t
                c = pic.getpixel((x - X0, 160 + (y - 160) % 16))
                im.putpixel((x - x0, 15 - t), blue if t == 9 and c == dusk else c)     # (a dither along the slope: one line)
        return p.add(im)
    c = {k: p.color(v[:3]) for k, v in dict(line=line, dusk=dusk, grey=grey).items()}
    brim = Image.new('RGBA', (8, 5), line)
    for x in range(8):
        brim.putpixel((x, 0), (131, 131, 139, 255))
    brim = p.add(brim)
    for x0, x1, s0, s1 in plan:
        l0, l1 = x0 - 128, x1 - 128
        z0, z1 = (BACK + s0, BACK + s1) if folded else (FRONT, FRONT)
        tex = lobby(x0, x1)
        lift = 0.0 if folded else -0.25        # (a straight one a little behind the canopy's edge)
        p.quad((l0, UNDER, z0 + lift), (l1, UNDER, z1 + lift), (l1, 0, z1 + lift), (l0, 0, z0 + lift), tex)
        g0, g1 = (BACK + s0, BACK + s1) if folded else (BACK, BACK)
        tex = glass(x0, x1)
        h = OVER - OVER % 16
        while h < TOP:
            p.quad((l0, h + 16, g0), (l1, h + 16, g1), (l1, max(h, OVER), g1), (l0, max(h, OVER), g0),
                   tex if h >= OVER else tex.part(0, 0, 1, (h + 16 - OVER) / 16.0))
            h += 16
        if g0 < FRONT or g1 < FRONT:           # the canopy's top, its underside, and the roof over the fold
            p.quad((l0, OVER, g0), (l1, OVER, g1), (l1, OVER, FRONT), (l0, OVER, FRONT), c['dusk'])
        if folded and (z0 < FRONT or z1 < FRONT):
            p.quad((l0, UNDER, FRONT), (l1, UNDER, FRONT), (l1, UNDER, z1), (l0, UNDER, z0), c['line'])
        if folded and (s0 or s1):
            p.quad((l0, TOP, BACK), (l1, TOP, BACK), (l1, TOP, g1), (l0, TOP, g0), c['dusk'])
    x = X0
    while x < X1:                              # the canopy's edge
        n = min(X1, x + 8)
        p.quad((x - 128, OVER, FRONT), (n - 128, OVER, FRONT), (n - 128, UNDER, FRONT), (x - 128, UNDER, FRONT), brim)
        x = n
    return p


@prop
def tower_front():
    """folded, as drawn"""
    return tower('tower_front', True)


@prop
def tower_front_straight():
    """a straight front, the drawing's frames set level (to be looked at beside the other: docs/qa)"""
    return tower('tower_front_straight', False)


# --- The Pokemon Centers' upper floor: its counters --------------------------------------------------------------------
@prop
def pc2f_counter():
    """The three counters (rows 2 and 3 of the room, set `onto` the old ones, whose own faces are taken out). Brennan, on the strip
    behind their tops: "weird line", "weird line on flooring": the old tops went 5 px too far back and had the floor's drawing on
    that piece, with a line at its end; and a fourth counter stood in the passage at the right where only floor is drawn."""
    a = Art('PokemonCenter_2F')
    p = Prop('pc2f_counter', 14, 2, 0x202)
    pic = a.cut(0, 32, 224, 80)
    for x in range(48, 64):                    # (the PC stands before the first one: its plain part goes on behind it)
        for y in range(12, 32):
            pic.putpixel((x, y), pic.getpixel((66 + (x - 48) % 12, y)))
    dark = p.color((82, 82, 106))
    for x0, x1 in ((0, 80), (96, 128), (160, 192)):
        front, top = p.add(pic.crop((x0, 21, x1, 31))), p.add(pic.crop((x0, 12, x1, 21)))
        end = Image.new('RGBA', (9, 10))
        for x in range(9):
            end.paste(pic.crop((66 if x0 == 0 else x0 + 24, 21, 67 if x0 == 0 else x0 + 25, 31)), (x, 0))
        for y in range(10):
            for x in (0, 8):
                end.putpixel((x, y), (82, 82, 106, 255))
        end = p.add(end)
        p.box(x0, 0, 22, x1, 10, 31, front, top, end if x0 else None, end, dark)
    # the floor of the passage (the old model had the room's first column on it), and the foot of the slanted wall behind the
    # first counter's end, which was black where the old top had covered it
    p.quad((208, 0.6, 0), (224, 0.6, 0), (224, 0.6, 32), (208, 0.6, 32), p.add(a.cut(208, 32, 224, 64)))
    p.quad((0.4, 9, 16.4), (3.6, 7, 13.2), (3.6, 1, 13.2), (0.4, 1, 16.4), p.color((203, 88, 34)))
    p.quad((0.4, 1, 16.4), (3.6, 1, 13.2), (3.6, 0, 13.2), (0.4, 0, 16.4), dark)
    return p


def pc2f_partition(name, foot, cells):
    """A partition between the booths there: from the back wall (z 32) to `foot`, 14 px wide and 22 high, white with its orange trim."""
    a = Art('PokemonCenter_2F')
    p = Prop(name, 1, cells, 0x202)
    pic = a.cut(128, 0, 144, 64)
    H, D = 22, foot - 32
    front = Image.new('RGBA', (14, H))
    for y in range(H):                         # (its last four rows are the trim, y 52..55 of the drawing)
        front.paste(pic.crop((1, 52 + y - (H - 4), 15, 53 + y - (H - 4))) if y >= H - 4 else pic.crop((1, 20, 15, 21)), (0, y))
    top = Image.new('RGBA', (14, D))
    for y in range(D):
        top.paste(pic.crop((1, min(10 + y, 20), 15, min(10 + y, 20) + 1)), (0, y))
    if D < 12:
        top = top.crop((0, 0, 14, D))
    side = Image.new('RGBA', (D, H), (205, 205, 197, 255))
    for x in range(D):
        for y in (0, H - 1):
            side.putpixel((x, y), (82, 82, 106, 255))
        side.putpixel((x, H - 2), (222, 123, 49, 255))
    for y in range(H):
        side.putpixel((0, y), (82, 82, 106, 255))
        side.putpixel((D - 1, y), (82, 82, 106, 255))
    s = p.add(side)
    p.box(1, 0, 32, 15, H, foot, p.add(front), p.add(top), s, s.flip())
    return p


@prop
def pc2f_partition_short():
    """the first one, behind the PC"""
    return pc2f_partition('pc2f_partition_short', 39, 3)


@prop
def pc2f_partition_long():
    """the two beside the terminals"""
    return pc2f_partition('pc2f_partition_long', 56, 4)

if __name__ == '__main__':
    main()
