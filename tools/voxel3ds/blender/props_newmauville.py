"""New Mauville's crates, tables, consoles, generators, its reactor, barriers and two missing pieces of wall. Made by make_props.py (see
there); newmauville_places.py works out where each stands.

Brennan, on box after box there: "needs fixed", "boxes not correct", "should be 3D", "wall is laying down here", "they are morphed into
the wall, needs to be 3D against the wall", "still cut off". The colours and pieces are the game's own (General / BikeShop)."""
import math

from PIL import Image

from wjkit import Prop, paint, prop, tiles

SETS = ('general', 'bike_shop')
LINE = '#414a6a'


def hexa(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def framed(w, h, fill, line=LINE):
    im = Image.new('RGBA', (w, h), hexa(line))
    im.paste(hexa(fill), (1, 1, w - 1, h - 1))
    return im


# --- crates ----------------------------------------------------------------------------------------------------------
FLAP, LIGHT, SHADE, CARD, CARDSIDE = '#f6c55a', '#f6e67b', '#d5a44a', '#9c735a', '#83604a'


def box_of_card(p, x, y, z, shut=True, w=13, d=10, h=8):
    """a cardboard box, its north-west foot at x, y, z: shut, its two flaps meeting; or with its west flap up"""
    c = {k: p.color(v) for k, v in dict(line=LINE, card=CARD, side=CARDSIDE, dark='#523c39', flap=FLAP, shade=SHADE, light=LIGHT).items()}
    front, side = p.add(framed(w, h, CARD)), p.add(framed(d, h, CARDSIDE))
    top = Image.new('RGBA', (w, d), hexa(FLAP))
    seam = w // 2
    for i in range(w):
        for j in range(d):
            if i == seam:
                top.putpixel((i, j), hexa(CARD))
            elif i in (0, w - 1) or j in (0, d - 1):
                top.putpixel((i, j), hexa(LINE))
            elif i == w - 2 or j == d - 2:
                top.putpixel((i, j), hexa(SHADE))
            elif i < seam and i + j < seam + 1:
                top.putpixel((i, j), hexa(LIGHT if (i + j) % 2 or i + j < 4 else FLAP))
    if shut:
        p.box(x, y, z, x + w, y + h, z + d, front, p.add(top), side, side.flip(), front)
        return
    p.box(x, y, z, x + w, y + h, z + d, front, None, side, side.flip(), front)
    t = p.add(top)
    Y = y + h
    # the east flap, shut
    p.quad((x + seam, Y, z), (x + w, Y, z), (x + w, Y, z + d), (x + seam, Y, z + d), t.part(seam / w, 0, 1, 1))
    # inside: its walls, and the dark at the bottom
    a, b, i0, i1, low = x + 1, x + seam, z + 1, z + d - 1, y + 2
    rim = p.color(SHADE)
    for q in (((x, z), (x + seam, z), (x + seam, z + 1), (x, z + 1)), ((x, z + d - 1), (x + seam, z + d - 1), (x + seam, z + d), (x, z + d)),
              ((x, z), (x + 1, z), (x + 1, z + d), (x, z + d))):
        p.quad(*[(u, Y, v) for u, v in q], tex=rim)
    p.quad((a, Y, i0), (b, Y, i0), (b, low, i0), (a, low, i0), c['card'])
    p.quad((b, Y, i1), (a, Y, i1), (a, low, i1), (b, low, i1), c['side'])
    p.quad((a, Y, i1), (a, Y, i0), (a, low, i0), (a, low, i1), c['card'])
    p.quad((b, Y, i0), (b, Y, i1), (b, low, i1), (b, low, i0), c['side'])
    p.quad((a, low, i0), (b, low, i0), (b, low, i1), (a, low, i1), c['dark'])
    # the west flap, up and a little out
    q = [(x - 2.6, Y + 5.2, z + d), (x - 2.6, Y + 5.2, z), (x + .3, Y, z), (x + .3, Y, z + d)]
    f = p.add(framed(d, 6, FLAP))
    p.quad(q[0], q[1], q[2], q[3], f)
    p.quad(q[1], q[0], q[3], q[2], p.add(framed(d, 6, SHADE)))


@prop
def nm_crate():
    p = Prop('nm_crate', 1, 1, 0x210)
    box_of_card(p, 0.5, 0, 5)
    return p


@prop
def nm_crate_open():
    p = Prop('nm_crate_open', 1, 1, 0x210)
    box_of_card(p, 1.5, 0, 5, shut=False)
    return p


@prop
def nm_crate_wall():
    """against a wall (its foot 16 px down the two squares)"""
    p = Prop('nm_crate_wall', 1, 2, 0x210)
    box_of_card(p, 0.5, 0, 16.5)
    return p


@prop
def nm_crate_wall_open():
    p = Prop('nm_crate_wall_open', 1, 2, 0x210)
    box_of_card(p, 1.5, 0, 16.5, shut=False)
    return p


@prop
def nm_case():
    """An open red tool case lying askew (258): its tray dark inside, its lid up behind it."""
    p = Prop('nm_case', 1, 1, 0x210)
    red, lite, deep, dark, line = (p.color(v) for v in ('#c5414a', '#f67b7b', '#943139', '#414a6a', LINE))
    a = math.radians(38)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, y, v):                           # u along its long side (north-east to south-west), v across it
        return 7.6 + u * ca - v * sa, y, 9.0 - u * sa * .95 - v * ca * .95

    def block(u0, y0, v0, u1, y1, v1, side, top, ends=None):
        q = lambda *k: [at(*c) for c in k]
        p.quad(*q((u0, y1, v0), (u1, y1, v0), (u1, y0, v0), (u0, y0, v0)), tex=side)
        p.quad(*q((u1, y1, v1), (u0, y1, v1), (u0, y0, v1), (u1, y0, v1)), tex=side)
        p.quad(*q((u0, y1, v1), (u0, y1, v0), (u0, y0, v0), (u0, y0, v1)), tex=ends or side)
        p.quad(*q((u1, y1, v0), (u1, y1, v1), (u1, y0, v1), (u1, y0, v0)), tex=ends or side)
        p.quad(*q((u0, y1, v1), (u1, y1, v1), (u1, y1, v0), (u0, y1, v0)), tex=top)

    U, V, T = 5.2, 3.6, 0.9                    # half its length and width, how thick its sides are
    block(-U, 0, -V, U, .7, V, red, dark)
    block(-U, 0, -V, U, 3.2, -V + T, red, lite)
    block(-U, 0, V - T, U, 3.2, V, red, lite)
    block(-U, 0, -V + T, -U + T, 3.2, V - T, red, lite)
    block(U - T, 0, -V + T, U, 3.2, V - T, red, lite)
    # the lid: from the hinge up and back, thick as the sides, dark inside
    y0, y1, v0, v1 = 3.2, 9.4, V - .2, V + 2.0
    q = lambda *k: [at(*c) for c in k]
    n = T
    p.quad(*q((-U, y1, v1), (U, y1, v1), (U, y0, v0), (-U, y0, v0)), tex=lite)
    p.quad(*q((-U + n, y1 - n, v1 - .42), (U - n, y1 - n, v1 - .42), (U - n, y0 + n, v0 + .22), (-U + n, y0 + n, v0 + .22)), tex=dark)
    p.quad(*q((U, y1, v1 + n), (-U, y1, v1 + n), (-U, y0, v0 + n), (U, y0, v0 + n)), tex=deep)
    p.quad(*q((-U, y1, v1 + n), (U, y1, v1 + n), (U, y1, v1), (-U, y1, v1)), tex=red)
    p.quad(*q((-U, y1, v1 + n), (-U, y1, v1), (-U, y0, v0), (-U, y0, v0 + n)), tex=red)
    p.quad(*q((U, y1, v1), (U, y1, v1 + n), (U, y0, v0 + n), (U, y0, v0)), tex=red)
    return p


# --- tables ----------------------------------------------------------------------------------------------------------
def table(p, x0, x1, H=13, z0=16.5, z1=26.5):
    """a work table with two shelves under its top"""
    c = {k: p.color(v) for k, v in dict(line=LINE, leg='#bdbdac', dark='#7b8383', under='#62627b').items()}
    w, d = int(round(x1 - x0)), int(round(z1 - z0))
    leg = p.add(framed(3, 13, '#bdbdac'))
    for x in (x0 + .3, x1 - 2.3):
        for z in (z0 + .3, z1 - 2.3):
            p.box(x, 0, z, x + 2, H - 1.5, z + 2, leg, None, c['dark'], c['dark'], c['dark'])
    top = Image.new('RGBA', (w, d), hexa('#dedebd'))
    for i in range(w):
        for j in range(d):
            if i in (0, w - 1) or j in (0, d - 1):
                top.putpixel((i, j), hexa(LINE))
            elif i in (1, w - 2) or j == 1:
                top.putpixel((i, j), hexa('#cdcdb4'))
    shelf = Image.new('RGBA', (w - 2, d), hexa('#cdcdb4'))
    for i in range(w - 2):
        shelf.putpixel((i, 0), hexa('#7b8383'))
    edge, sidee = p.add(framed(w, 3, '#bdbdac')), p.add(framed(d, 3, '#bdbdac'))
    p.box(x0, H - 1.6, z0, x1, H, z1, edge, p.add(top), sidee, sidee, edge, c['under'])
    s = p.add(shelf)
    for y in (6.4, 1.6):
        p.box(x0 + 1, y, z0 + .5, x1 - 1, y + 1, z1 - .5, c['line'], s, c['line'], c['line'], c['line'], c['under'])


@prop
def nm_table():
    p = Prop('nm_table', 1, 2, 0x210)
    table(p, 0.4, 15.6)
    return p


@prop
def nm_table_long():
    """the long one with a box on it"""
    p = Prop('nm_table_long', 2, 2, 0x210)
    table(p, 0.4, 31.6)
    box_of_card(p, 2, 13, 16.8, w=13, d=8, h=7)
    return p


# --- consoles --------------------------------------------------------------------------------------------------------
@prop
def nm_console_grey():
    """The grey one: a screen set back, its keys standing out (2D6 / 2DE)."""
    p = Prop('nm_console_grey', 1, 2, 0x210)
    pic = tiles(SETS, '2D6;2DE')
    front = pic.crop((0, 7, 16, 24))
    keys = [(3, y, 9) for y in (14, 16, 18)]
    for x in range(2, 14):                     # (the keys and the plate under them are pieces of their own)
        for y in range(14, 20):
            front.putpixel((x, y - 7), hexa('#b4b4a4'))
    side = Image.new('RGBA', (10, 17), hexa(LINE))
    side.paste(hexa('#b4b4a4'), (1, 1, 9, 14))
    side.paste(hexa('#83a47b'), (1, 14, 9, 16))
    s = p.add(side)
    p.box(0.3, 0, 16.5, 15.7, 17, 26.5, None, None, s, s.flip(), None)
    fr = front.resize((16, 17), 0)
    p.face(fr.crop((0, 0, 16, 17)), 0, 0, 26.5, [(3, 2, 13, 5, 1.2, pic.crop((3, 9, 13, 12)))], p.color('#62626a'))
    dark, lit = p.color('#7b7b6a'), p.color('#dedec5')
    for x0, y, x1 in keys:
        for x in range(x0, x1 + 1, 2):
            p.box(x, 23 - y, 26.5, x + 1.2, 24.2 - y, 27.3, dark, lit, dark, dark)
    p.box(11, 24 - 20, 26.5, 13, 24 - 14, 27.2, p.color('#acff39'), p.color('#d5ff94'), p.color('#83a47b'), p.color('#83a47b'))
    lid = Image.new('RGBA', (16, 11), hexa(LINE))
    lid.paste(hexa('#ffffe6'), (1, 1, 15, 8))
    lid.paste(hexa('#dedec5'), (1, 8, 15, 10))
    p.quad((0, 17, 16.5), (16, 17, 16.5), (16, 17, 26.6), (0, 17, 26.6), p.add(lid))
    return p


@prop
def nm_console_orange():
    """The orange one with its dark door (2D7 / 2DF)."""
    p = Prop('nm_console_orange', 1, 2, 0x210)
    pic = tiles(SETS, '2D7;2DF')
    front = pic.crop((0, 6, 16, 23))
    side = p.add(framed(10, 17, '#b47341'))
    p.box(0.3, 0, 16.5, 15.7, 17, 26.5, None, None, side, side.flip(), None)
    for y in (13, 15):
        for x in (8, 10, 12):
            front.putpixel((x, y - 6), hexa('#b47341'))
    p.face(front, 0, 0, 26.5, [(3, 3, 13, 6, 1.2, pic.crop((3, 9, 13, 12)))], p.color('#523c39'))
    dark, lit = p.color('#acff39'), p.color('#d5ff94')
    for y in (13, 15):
        for x in (8, 10, 12):
            p.box(x, 22 - y, 26.5, x + 1.2, 23.2 - y, 27.3, dark, lit, p.color('#83a47b'), p.color('#83a47b'))
    p.box(6.2, 5, 26.5, 7, 9, 27.3, p.color('#7b7b6a'), p.color('#b4b4a4'), p.color('#62626a'), p.color('#62626a'))
    lid = Image.new('RGBA', (16, 11), hexa(LINE))
    lid.paste(hexa('#eebd8b'), (1, 1, 15, 8))
    lid.paste(hexa('#7b7b6a'), (2, 1, 7, 10))
    lid.paste(hexa('#e69c41'), (7, 8, 15, 10))
    p.quad((0, 17, 16.5), (16, 17, 16.5), (16, 17, 26.6), (0, 17, 26.6), p.add(lid))
    return p


# --- the generator ---------------------------------------------------------------------------------------------------
@prop
def nm_generator():
    """A green tank with a cross on its lid, before it a white case with a vent, on it a bent pipe into the tank, a green control box, and
    two small drums at the tank's other side (2D4,2D5 / 2DC,2DD / 2E4,2E5)."""
    p = Prop('nm_generator', 2, 3, 0x210)
    pic = tiles(SETS, '2D4,2D5;2DC,2DD;2E4,2E5')
    c = {k: p.color(v) for k, v in dict(line=LINE, white='#ffffe6', pale='#dedec5', grey='#b4b4a4', dark='#7b7b6a', green='#94d57b',
                                        lite='#d5eea4', deep='#5a9c52', moss='#83a47b').items()}
    # the case with the vent
    front = pic.crop((0, 35, 16, 48))
    s = Image.new('RGBA', (22, 13), hexa(LINE))
    s.paste(hexa('#dedec5'), (1, 1, 21, 12))
    for x in range(3, 19, 2):                  # slats on its sides too
        for y in range(3, 11):
            s.putpixel((x, y), hexa('#b4b4a4'))
    s = p.add(s)
    lid = framed(16, 22, '#ffffe6')
    p.box(0, 0, 26, 15.5, 13, 48, None, p.add(lid), s, s.flip(), s)
    p.face(front, -.25, 0, 48.05, [(3, 3, 13, 10, 1.0)], c['dark'])
    # the control box
    f = pic.crop((15, 31, 32, 48))
    side = Image.new('RGBA', (9, 17), hexa(LINE))
    side.paste(hexa('#94d57b'), (1, 1, 8, 13))
    side.paste(hexa('#83a47b'), (1, 13, 8, 16))
    side = p.add(side)
    p.box(15.2, 0, 39, 31.8, 17, 48, None, None, side, side.flip(), side)
    p.face(f, 15, 0, 48.1, [(3, 2, 14, 4, 1.0), (3, 11, 14, 14, 0.8)], c['deep'])
    lid = Image.new('RGBA', (17, 9), hexa(LINE))
    lid.paste(hexa('#ffffe6'), (1, 1, 16, 7))
    lid.paste(hexa('#d5eea4'), (1, 7, 16, 8))
    p.quad((15, 17, 39), (32, 17, 39), (32, 17, 48.2), (15, 17, 48.2), p.add(lid))
    # the tank
    X, Z, R, H = 15.5, 26.0, 7.8, 21
    wall = Image.new('RGBA', (48, 21), hexa('#94d57b'))
    for x in range(48):
        for y in range(21):
            k = x % 12
            col = '#94d57b' if y in (0, 7, 8, 14, 15) else '#83a47b' if k in (0, 11) else '#94d57b' if k < 7 else '#83cd73'
            wall.putpixel((x, y), hexa(LINE if y in (0, 20) else col))
    p.lathe(X, Z, [(R, H, 0.0), (R, 0, 1.0)], p.add(wall), 24, project=False)
    for y in (6.5, 13.5):                      # its hoops
        p.lathe(X, Z, [(R, y + 1.4, 0), (R + .7, y + 1.2, .2), (R + .7, y + .2, .8), (R, y, 1)], c['deep'], 24)
    lid = Image.new('RGBA', (18, 18), hexa('#d5eea4'))
    for x in range(18):
        for y in range(18):
            r = math.hypot(x - 8.5, y - 8.5)
            if r > 7.6:
                lid.putpixel((x, y), hexa('#94d57b'))
            elif (abs(x - 8.5) < 1.2 and abs(y - 8.5) < 4.2) or (abs(y - 8.5) < 1.2 and abs(x - 8.5) < 4.2):
                lid.putpixel((x, y), hexa('#83a47b'))
    lid = p.add(lid)
    p.lathe(X, Z, [(R - .5, H + 1.6, 0.0), (R + .5, H + 1.2, .5), (R + .5, H, 1.0)], c['green'], 24, cap=lid)
    # the pipe: up out of the case, over, into the tank
    skin = Image.new('RGBA', (8, 4), hexa('#ffffe6'))
    for i, v in enumerate(('#b4b4a4', '#b4b4a4', '#dedec5', '#ffffe6', '#ffffe6', '#ffffe6', '#dedec5', '#b4b4a4')):
        skin.paste(hexa(v), (i, 0, i + 1, 4))
    skin = p.add(skin)
    path = [(5.5, 12, 40), (5.5, 17, 40), (5.7, 20.5, 38.3), (6.4, 21.6, 35), (7.6, 21, 31.6), (9.6, 19, 29.4), (12, 17, 28)]
    p.tube(path, 3.0, skin, 10)
    for (x, y, z), r in (((5.5, 13, 40), 3.8), ((5.5, 16.4, 40), 3.6)):
        p.lathe(x, z, [(r, y + 1.1, 0), (r, y, 1)], c['grey'], 12, cap=c['pale'])
    # the two drums
    drum = Image.new('RGBA', (8, 6), hexa('#dedec5'))
    for i, v in enumerate(('#b4b4a4', '#7b7b6a', '#b4b4a4', '#dedec5', '#ffffe6', '#ffffe6', '#dedec5', '#b4b4a4')):
        drum.paste(hexa(v), (i, 0, i + 1, 6))
    drum = p.add(drum)
    for y in (3.3, 9.7):
        p.tube([(22, y, 24), (30.5, y, 24)], 3.1, drum, 10, ends=c['grey'])
        for x in (24.2, 28.4):
            p.tube([(x, y, 24), (x + .9, y, 24)], 3.4, c['line'], 10, ends=c['line'])
    return p


# --- the reactor -----------------------------------------------------------------------------------------------------
@prop
def nm_reactor():
    """The orange reactor on its plate (2D0..2D3 / 2D8.. / 2E0.. / 2E8..): a wide drum with lamps and dark slots, a pale cone on it, a ring on
    top. Brennan: "still cut off" - the old one's west side ended in a ragged edge."""
    p = Prop('nm_reactor', 4, 4, 0x210)
    c = {k: p.color(v) for k, v in dict(line=LINE, or_='#e69c41', deep='#b47341', brown='#8b6a41', pale='#eebd8b', lamp='#acff39').items()}
    plate = Image.new('RGBA', (64, 52), hexa('#dedec5'))
    for x in range(64):
        for y in range(52):
            if x in (0, 63) or y in (0, 51):
                plate.putpixel((x, y), hexa(LINE))
            elif x == 1 or y == 1 or x == 62:
                plate.putpixel((x, y), hexa('#ffffe6'))
            elif (y, x) in ((24, 0),) or (y == 25 and (x < 9 or x > 54)):
                plate.putpixel((x, y), hexa('#b4b4a4'))
    for sx in (5, 56):                         # the bolts in its corners
        for sy in (4, 45):
            for i, j, v in ((0, 0, '#7b7b6a'), (1, 0, '#7b7b6a'), (0, 1, '#7b7b6a'), (1, 1, '#b4b4a4'), (2, 1, '#b4b4a4'), (1, 2, '#b4b4a4')):
                plate.putpixel((sx + i, sy + j), hexa(v))
    edge = Image.new('RGBA', (64, 4), hexa('#ffffe6'))
    edge.paste(hexa('#b4b4a4'), (0, 2, 64, 3))
    edge.paste(hexa(LINE), (0, 3, 64, 4))
    e = p.add(edge)
    es = p.add(edge.crop((0, 0, 52, 4)))
    p.box(0, 0, 12, 64, 4, 64, e, p.add(plate), es, es, e)
    X, Z, B = 32.0, 38.0, 4.0
    # the drum: sixteen panels, a dark slot between them, a lamp in every other
    wall = Image.new('RGBA', (96, 9), hexa('#b47341'))
    for x in range(96):
        k, n = x % 6, x // 6
        for y in range(9):
            v = '#b47341' if y < 5 else '#8b6a41'
            if y == 0:
                v = '#e69c41'
            if k == 0:
                v = LINE
            elif n % 2 == 0 and 1 < k < 5 and 2 <= y <= 4:
                v = '#acff39' if y < 4 else '#7b9c39'
            wall.putpixel((x, y), hexa(v if y < 8 else LINE))
    wall = p.add(wall)
    N = 48
    p.lathe(X, Z, [(23, B + 9, 0), (23, B, 1)], wall, N, project=False)
    p.lathe(X, Z, [(16.6, B + 11, 0), (20.5, B + 10.6, .5), (23, B + 9, 1)], c['or_'], N)
    p.lathe(X, Z, [(16.6, B + 11.1, 0), (17.3, B + 11, 1)], c['line'], N)
    # the pale cone: ribs from top to foot
    cone = Image.new('RGBA', (96, 10), hexa('#eebd8b'))
    for x in range(96):
        for y in range(10):
            k = x % 12
            v = '#eebd8b' if k < 7 else '#e6ac73' if k < 11 else '#ffd5a4'
            if y in (8, 9):
                v = '#b47341'
            if k == 0 and y > 1:
                v = '#b47341'
            cone.putpixel((x, y), hexa(v))
    cone = p.add(cone)
    p.lathe(X, Z, [(10, B + 20, 0), (15.6, B + 14.5, .75), (16.6, B + 11, 1)], cone, N, project=False)
    for k in range(8):                         # its lamps
        a = 2 * math.pi * (k + .5) / 8
        x, z = X + 15.9 * math.sin(a), Z + 15.9 * math.cos(a)
        p.box(x - 1.3, B + 11.4, z - 1.3, x + 1.3, B + 13.6, z + 1.3, c['lamp'], c['lamp'], c['lamp'], c['lamp'], c['lamp'])
    # the ring on top and the hole in it
    ring = Image.new('RGBA', (24, 6), hexa('#eebd8b'))
    for x in range(24):
        ring.putpixel((x, 5), hexa(LINE))
        ring.putpixel((x, 4), hexa('#b47341'))
        ring.putpixel((x, 0), hexa('#ffd5a4'))
    ring = p.add(ring)
    p.lathe(X, Z, [(9.6, B + 23.5, 0), (10.4, B + 22.4, .3), (10.4, B + 20, 1)], ring, N, project=False)
    p.lathe(X, Z, [(5.2, B + 24.4, 0), (7.4, B + 24.6, .4), (9.6, B + 23.5, 1)], c['pale'], N)
    p.lathe(X, Z, [(5.2, B + 24.4, 0), (4.2, B + 21, 1)], c['brown'], N, floor=c['line'])
    return p


# --- barriers and walls ----------------------------------------------------------------------------------------------
def barrier(name, fill, lite, deep):
    """A barrier across a corridor, from the wall behind to the wall before (it starts two squares over the corridor's own)."""
    p = Prop(name, 1, 4, 0x210)
    Z0, Z1, H = 32, 76, 23.6
    side = Image.new('RGBA', (44, 24), hexa(fill))
    for x in range(44):
        for y in range(24):
            v = LINE if x in (0, 43) or y in (0, 23) else lite if y in (1, 2) or x % 11 == 1 else deep if x % 11 == 0 or y in (21, 22) else fill
            side.putpixel((x, y), hexa(v))
    s = p.add(side)
    top = Image.new('RGBA', (8, 44), hexa(fill))
    for y in range(44):
        for x in range(8):
            top.putpixel((x, y), hexa(LINE if x in (0, 7) else lite if x == 6 else fill))
    f = p.add(framed(8, 24, fill))
    p.box(0, 0, Z0 + .1, 7.6, H, Z1, f, p.add(top), s, s.flip(), None)
    pic = tiles(SETS, '237;227')               # the wall it comes out of, which the old one stood in place of
    p.box(0, 0, 28, 8, 24, 32, p.add(pic.crop((0, 8, 8, 32))), p.add(pic.crop((0, 4, 8, 8))), None, None, p.add(pic.crop((8, 8, 16, 32))))
    return p


@prop
def nm_barrier_green():
    return barrier('nm_barrier_green', '#94c531', '#acd54a', '#73a429')


@prop
def nm_barrier_blue():
    return barrier('nm_barrier_blue', '#739cb4', '#a4bdbd', '#5a839c')


def wall(name, tops='237;227', x0=0, x1=16):
    p = Prop(name, 1, 2, 0x210)
    pic = tiles(SETS, tops)
    back = tiles(SETS, '237;227')
    p.box(x0, 0, 28, x1, 24, 32, p.add(pic.crop((x0, 8, x1, 32))), p.add(pic.crop((x0, 4, x1, 8))), None, None, p.add(back.crop((x0, 8, x1, 32))))
    return p


@prop
def nm_wall():
    """One square of the inner walls (the row over it and its own): where a box stands before the wall the old ones had left it out."""
    return wall('nm_wall')


@prop
def nm_wall_window():
    return wall('nm_wall_window', '26F;277')


@prop
def nm_wall_west():
    """half a square, over an open barrier"""
    return wall('nm_wall_west', x1=8)


@prop
def nm_wall_east():
    """... and the half beside it. The old ones were twice as deep as the wall: a tip of them looked out behind it"""
    return wall('nm_wall_east', x0=8)
