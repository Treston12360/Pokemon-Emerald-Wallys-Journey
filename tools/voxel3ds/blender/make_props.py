#!/usr/bin/env python3
"""The game's furniture and machines as Blender models: make_props.py [NAME ...]      (all of them without a name)

Run with Blender's Python (pip install bpy, or `blender -b -P make_props.py -- NAME`). Each function below builds one prop
out of the kit (wjkit.py), its colours and pieces of picture taken from the game's own drawings; it is written as
props/NAME.glb. PLACES (places_*.json beside this file) say where each stands; glb_to_game.py puts them there.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from wjkit import Art, Prop, Rect, PROPS  # noqa: E402

ALL = {}


def prop(f):
    ALL[f.__name__] = f
    return f


def paint(text, **pal):
    """a little picture from letters: one line a row of pixels, pal: letter = '#rrggbb'; '.' clear"""
    rows = [r.strip() for r in text.strip().split('\n')]
    w = max(len(r) for r in rows)
    im = Image.new('RGBA', (w, len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                v = pal[c]
                im.putpixel((x, y), (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), 255))
    return im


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
    for n in names:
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


if __name__ == '__main__':
    main()
