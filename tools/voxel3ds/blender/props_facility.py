"""The furniture of the Facility tile set (Aqua Hideout, Stern's Shipyard, the Abandoned Ship): consoles, copiers, drawers, the machine
with the tank, the big boiler, glass cases, glass domes, the gold table, the armchair, the model ship on its cabinet, crates; low walls
in place of the railings that run north-south; pieces of wall. Made by make_props.py (see there); facility_places.py finds where each
is drawn.

Brennan, on box after box of the Aqua Hideout: "needs to be attached to the bottom 3D off of the wall", "needs realigned", "tops are
left on floor add to top of machine", "tops need to not lay down they need to be upright and 3D", "top portion looks ike its attached
to the wall needs to be with the base and 3D", "railing north to south should be a solid wall", "wall filled in here"."""
import math

from PIL import Image

from wjkit import Prop, prop, tiles

SETS = ('general', 'facility')
LINE, DARK, WHITE, PALE, LILAC, GREY = '#414a6a', '#62627b', '#ffffff', '#d5def6', '#a4acde', '#8b94a4'


def hexa(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def flat(w, h, fill, line=None):
    im = Image.new('RGBA', (w, h), hexa(line or fill))
    if line:
        im.paste(hexa(fill), (1, 1, w - 1, h - 1))
    return im


def rows(w, *bands):
    """a picture of bands one under another: (height, colour)"""
    im = Image.new('RGBA', (w, sum(h for h, _ in bands)))
    y = 0
    for h, c in bands:
        im.paste(hexa(c), (0, y, w, y + h))
        y += h
    return im


def rim(im, line=LINE):
    w, h = im.size
    for x in range(w):
        im.putpixel((x, 0), hexa(line))
        im.putpixel((x, h - 1), hexa(line))
    for y in range(h):
        im.putpixel((0, y), hexa(line))
        im.putpixel((w - 1, y), hexa(line))
    return im


def knob(p, pic, x, y, z, out=1.0):
    """a round dial: the piece `pic` of the drawing standing out of a front, its corners off; x, y its lower west corner"""
    w, h = pic.size
    ring, t = p.color(DARK), p.add(pic)
    pts = [(1, h), (w - 1, h), (w, h - 1), (w, 1), (w - 1, 0), (1, 0), (0, 1), (0, h - 1)]       # clockwise, seen from the front
    uv = lambda q: t.at(q[0] / w, 1 - q[1] / h)
    c = (w / 2, h / 2)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        p.tri((x + c[0], y + c[1], z + out), (x + a[0], y + a[1], z + out), (x + b[0], y + b[1], z + out), [uv(c), uv(a), uv(b)])
        p.quad((x + a[0], y + a[1], z), (x + b[0], y + b[1], z), (x + b[0], y + b[1], z + out), (x + a[0], y + a[1], z + out), ring)


def key(p, x, y, z, w, h, c, out=.7):
    c = p.color(c)
    p.box(x, y, z, x + w, y + h, z + out, c, c, c, c, None, c)


# --- cabinets on a wall ------------------------------------------------------------------------------------------------
def cabinet(p, pic, top, foot, side, H, z0=16.2):
    """a box before the wall: its front `pic` is put on by the caller"""
    s = rim(side)
    s = p.add(s)
    p.box(.25, 0, z0, 15.75, H, foot - .05, None, None, s, s.flip(), s)
    lid = p.add(top)
    p.quad((0, H, z0), (16, H, z0), (16, H, foot + .05), (0, H, foot + .05), lid)


@prop
def fac_console():
    """230 / 238: two dials, rows of keys, a yellow one"""
    p = Prop('fac_console', 1, 2, 0x228)
    pic = tiles(SETS, '230;238')
    f = pic.crop((0, 7, 16, 24))
    dials = [f.crop((x, 1, x + 5, 6)) for x in (2, 9)]
    f.paste(hexa(LILAC), (1, 1, 15, 13))
    cabinet(p, f, pic.crop((0, 0, 16, 8)), 24, rows(8, (14, LILAC), (3, GREY)), 17)
    p.face(f, 0, 0, 24)
    for x, d in zip((2, 9), dials):
        knob(p, d, x, 11, 24)
    for y, c in ((9, '#bd6252'), (7, '#bd6252'), (4.6, PALE)):
        for x in (4, 6, 8, 10):
            key(p, x - .1, y, 24, 1.2, 1.2, c)
    key(p, 11, 4, 24, 2, 5, '#d5d539', 1.0)
    return p


@prop
def fac_copier():
    """231 / 239: paper in its slot, a door"""
    p = Prop('fac_copier', 1, 2, 0x228)
    pic = tiles(SETS, '231;239')
    f = pic.crop((0, 7, 16, 23))
    cabinet(p, f, pic.crop((0, 1, 16, 8)), 23, rows(8, (13, LILAC), (3, GREY)), 16)
    p.face(f, 0, 0, 23, [(3, 1, 13, 3, 2.5, flat(10, 2, '#acb4bd')), (2, 6, 7, 8, .8), (2, 9, 7, 10, .8)], p.color(DARK))
    lip = p.color(PALE)
    p.box(3, 11.6, 23, 13, 12.4, 25, lip, p.color(WHITE), lip, lip, None, p.color(GREY))       # the paper's tray
    for y in (9, 7):
        for x in (8, 10, 12):
            key(p, x, y - .1, 23, 1.2, 1.2, '#bd6252')
    d = p.add(f.crop((8, 10, 16, 16)))
    s = p.color(DARK)
    p.box(8, 1, 23, 15.7, 6, 23.8, d.part(0, 0, 1, 5 / 6), p.color(LILAC), s, s)
    return p


@prop
def fac_drawers():
    """232 / 23A: a grey cabinet, two red drawers, a little open"""
    p = Prop('fac_drawers', 1, 2, 0x228)
    pic = tiles(SETS, '232;23A')
    f = pic.crop((0, 7, 16, 24))
    cabinet(p, f, pic.crop((0, 0, 16, 8)), 24, rows(8, (17, '#acb4bd')), 17)
    p.face(f, 0, 0, 24, [(2, 1, 14, 7, 3.5, flat(12, 6, DARK)), (2, 8, 14, 15, 3.5, flat(12, 7, DARK))], p.color(DARK))
    red, lite, line = p.color('#cd837b'), p.color('#eed5cd'), p.color(LINE)
    for y, h in ((10.3, 3.4), (2.3, 4.4)):
        p.box(2.6, y, 20.6, 13.4, y + h, 24.9, red, lite, red, red, None, red)
        p.box(2.4, y - .1, 24.9, 13.6, y + 1.1, 25.2, lite, lite, lite, lite, None, lite)
        p.box(7, y + h - 1.1, 24.9, 9, y + h - .1, 25.3, line, line, line, line)
    return p


# --- the machine with the tank -----------------------------------------------------------------------------------------
def machine(name, F, B, case, tank, w=2, h=3):
    """25B.. (before a wall) and 282.. (on the floor): a white case with slats, a red control box, behind them a tank with a round top, a
    bent pipe from the case into it, a second one standing, two small drums. F: the front's foot, B: how far back it may go"""
    p = Prop(name, w, h, 0x228)
    c = {k: p.color(v) for k, v in dict(line=LINE, dark=DARK, white=WHITE, pale=PALE, lilac=LILAC, grey=GREY, red='#bd6252').items()}
    pic = tiles(SETS, '282,283;288,289;290,291')
    # the case
    front = pic.crop((0, 35, 16, 48))
    s = Image.new('RGBA', (22, 13), hexa(LINE))
    s.paste(hexa(PALE), (1, 1, 21, 12))
    for x in range(3, 19, 2):
        for y in range(3, 11):
            s.putpixel((x, y), hexa(LILAC))
    s = p.add(s)
    p.box(.1, 0, case, 15.5, 13, F, None, p.add(flat(16, 22, WHITE, LINE)), s, s.flip(), s)
    p.face(front, -.2, 0, F + .05, [(3, 2, 13, 10, 1.0)], c['dark'])
    # the control box
    f = pic.crop((15, 31, 32, 48))
    dials = [f.crop((x, 1, x + 5, 5)) for x in (2, 8)]
    for x in (2, 8):
        f.paste(hexa('#eed5cd'), (x, 1, x + 5, 5))
    side = p.add(rim(rows(9, (6, '#eed5cd'), (9, '#deaca4'), (2, '#cd837b'))))
    p.box(15.2, 0, F - 9, 31.8, 17, F, None, None, side, side.flip(), side)
    p.face(f, 15, 0, F + .1, [(3, 11, 15, 14, .8)], c['dark'])
    for x, d in zip((2, 8), dials):
        knob(p, d, 15 + x, 12, F + .1)
    for x in (4.2, 6.2, 8.2, 10.2, 12.2, 14.2):
        p.box(14.6 + x, 3.1, F - .6, 15.7 + x, 5.4, F + .7, c['pale'], c['white'], c['lilac'], c['lilac'], None, c['lilac'])
    lid = pic.crop((15, 26, 32, 31)).resize((17, 9), 0)
    p.quad((15, 17, F - 9), (32, 17, F - 9), (32, 17, F + .2), (15, 17, F + .2), p.add(rim(lid)))
    # the tank
    X, Z, R = 15.5, tank, 7.4
    wall = Image.new('RGBA', (48, 20), hexa(LILAC))
    for x in range(48):
        k = x % 24                                 # (its ribs)
        for y in range(20):
            v = GREY if k in (0, 1, 2, 21, 22, 23) else '#b4bce6' if 8 < k < 14 else LILAC
            wall.putpixel((x, y), hexa(LINE if y == 19 else DARK if k in (3, 20) else v))
    p.lathe(X, Z, [(R - .5, 15.5, 0), (R - .5, 0, 1)], p.add(wall), 24, project=False)
    cap = rows(8, (4, PALE), (4, LILAC), (1, DARK))
    p.lathe(X, Z, [(R + .5, 20.5, 0), (R + .5, 16, .87), (R - .5, 15.4, 1)], p.add(cap), 24, project=False)
    top = Image.new('RGBA', (18, 18), hexa(WHITE))
    for x in range(18):
        for y in range(18):
            r = math.hypot(x - 8.5, y - 8.5)
            top.putpixel((x, y), hexa(DARK if r > 9 else PALE if r > 7.2 else WHITE))
    dome = p.add(rows(4, (6, WHITE), (3, PALE)))
    p.lathe(X, Z, [(0, 22.6, 0), (3, 22.4, .2), (5.4, 21.8, .5), (R - .2, 20.9, .9), (R + .5, 20.5, 1)], dome, 24)
    # the pipes
    skin = Image.new('RGBA', (8, 4))
    for i, v in enumerate((LILAC, LILAC, PALE, WHITE, WHITE, WHITE, PALE, LILAC)):
        skin.paste(hexa(v), (i, 0, i + 1, 4))
    skin = p.add(skin)
    d = F - 48
    z0, z1 = 40.5 + d, max(Z + 2, B + 4)
    m = lambda t: z0 + (z1 - z0) * t
    p.tube([(5.6, 12, z0), (5.6, 16.5, z0), (5.8, 19.6, m(.15)), (6.5, 20.4, m(.42)), (7.8, 19.6, m(.68)), (10, 17.6, m(.9)), (12.5, 15.8, z1)], 3.0, skin, 10)
    for y, r in ((13, 3.8), (16, 3.5)):
        p.lathe(5.6, z0, [(r, y + 1.1, 0), (r, y, 1)], c['grey'], 12, cap=c['pale'])
    zb = max(case + 4, Z - 1)
    st = p.add(rows(8, (1, WHITE), (3, PALE), (3, LILAC), (1, DARK)))
    p.lathe(4.2, zb, [(0, 20.6, 0), (1.6, 20.3, .06), (2.6, 19.4, .15), (2.6, 13, 1)], st, 12)
    # the drums
    drum = Image.new('RGBA', (8, 6))
    for i, v in enumerate((LILAC, DARK, GREY, PALE, WHITE, WHITE, PALE, LILAC)):
        drum.paste(hexa(v), (i, 0, i + 1, 6))
    drum = p.add(drum)
    zd = max(Z, B + 3.6)
    for y in (3.3, 9.7):
        p.tube([(22, y, zd), (30.6, y, zd)], 3.1, drum, 10, ends=c['grey'])
        for x in (24.2, 28.4):
            p.tube([(x, y, zd), (x + .9, y, zd)], 3.4, c['line'], 10, ends=c['line'])
    return p


@prop
def fac_machine():
    return machine('fac_machine', 48, 16, 26, 26)


@prop
def fac_machine_wall():
    """the same before a wall (its cells start with the wall's lower row): shorter"""
    return machine('fac_machine_wall', 40, 16.3, 18, 24.2)


# --- the boiler --------------------------------------------------------------------------------------------------------
def barrel(p, x0, x1, y0, H, z0, z1, skin, end, full=False, n=20):
    """a round body lying north-south: from x0 to x1, its foot at y0, H high; skin: its drawing seen from above (one row), end: its front.
    full: an ellipse, else the upper half of one"""
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
    ry, cy = (H / 2, y0 + H / 2) if full else (H, y0)
    lo, hi = (-math.pi / 2, 3 * math.pi / 2) if full else (0, math.pi)
    pts = [(cx - rx * math.cos(lo + (hi - lo) * i / n), cy + ry * math.sin(lo + (hi - lo) * i / n)) for i in range(n + 1)]
    s, e = p.add(skin), p.add(end)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        if ax <= bx + 1e-6 or not full:
            u0, u1 = (ax - x0) / (x1 - x0), (bx - x0) / (x1 - x0)
            p.quad((ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1), [s.at(u0, 0), s.at(u1, 0), s.at(u1, 1), s.at(u0, 1)])
        else:                                      # (its underside)
            u0, u1 = (ax - x0) / (x1 - x0), (bx - x0) / (x1 - x0)
            p.quad((ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1), [s.at(u0, 0), s.at(u1, 0), s.at(u1, 1), s.at(u0, 1)])
    uv = lambda x, y: e.at((x - x0) / (x1 - x0), 1 - (y - y0) / H)
    c = (cx, cy if full else y0)
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        p.tri((c[0], c[1], z1), (ax, ay, z1), (bx, by, z1), [uv(*c), uv(ax, ay), uv(bx, by)])
        p.tri((c[0], c[1], z0), (bx, by, z0), (ax, ay, z0), [s.at(.02, .5)] * 3)


@prop
def fac_boiler():
    """22B..24E, 255, 256: the big round body on its white base, a hatch on top; before it a panel with two lamps, then a smaller round body
    with a wheel on its lid, on a white tray"""
    p = Prop('fac_boiler', 4, 6, 0x228)
    pic = tiles(SETS, '22B,22C,22D,22E;233,234,235,236;23B,23C,23D,23E;243,244,245,246;24B,24C,24D,24E;228,255,256,2A1')
    c = {k: p.color(v) for k, v in dict(line=LINE, dark=DARK, white=WHITE, pale=PALE, lilac=LILAC, grey=GREY, light='#dedede', mid='#acb4bd',
                                        yellow='#d5d539', red='#bd6252').items()}
    # the base
    base = flat(64, 40, '#dedede', LINE)
    for x in range(1, 63):
        for y in range(1, 39):
            if x in (1, 62) or y == 38:
                base.putpixel((x, y), hexa(WHITE))
            elif x in (6, 7, 56, 57) or (y > 34 and 7 < x < 57):
                base.putpixel((x, y), hexa('#acb4bd'))
    edge = lambda w: p.add(rows(w, (2, WHITE), (2, '#acb4bd'), (1, LINE)))
    e, es = edge(64), edge(40)
    p.box(0, 0, 32.2, 64, 5, 72, e, p.add(base), es, es, e)
    # the big body
    skin = pic.crop((9, 40, 55, 41))
    skin.putpixel((0, 0), hexa(LINE))
    skin.putpixel((45, 0), hexa(LINE))
    end = Image.new('RGBA', (46, 18), hexa(GREY))
    for x in range(46):
        for y in range(18):
            r = math.hypot((x - 22.5) / 23, (17.5 - y) / 18)
            v = LINE if r > .965 else GREY if r > .9 else '#acb4bd' if r > .85 else GREY if r > .3 else '#7b84a4'
            if y > 13 and (4 < x < 7 or 38 < x < 41):
                v = '#6a7b7b'
            end.putpixel((x, y), hexa(LINE if y == 17 else v))
    barrel(p, 9, 55, 5, 18, 32.4, 67.5, skin, end)
    for z in (33.2, 66.2):                         # its rims
        r0 = [(32 - 23.5 * math.cos(math.pi * i / 20), 5 + 18.5 * math.sin(math.pi * i / 20)) for i in range(21)]
        for (ax, ay), (bx, by) in zip(r0, r0[1:]):
            p.quad((ax, ay, z), (bx, by, z), (bx, by, z + 1.6), (ax, ay, z + 1.6), c['grey'])
            p.quad((ax, ay, z + 1.6), (bx, by, z + 1.6), (32 + (bx - 32) * .97, 5 + (by - 5) * .97, z + 1.6), (32 + (ax - 32) * .97, 5 + (ay - 5) * .97, z + 1.6), c['line'])
    # the hatch
    lid = pic.crop((27, 22, 37, 36))
    for q in ((0, 0), (1, 0), (8, 0), (9, 0), (0, 1), (9, 1), (0, 13), (9, 13)):
        lid.putpixel(q, hexa(DARK))
    p.box(27, 20, 44, 37, 24.6, 58, c['lilac'], p.add(lid), c['dark'], c['dark'], c['dark'])
    p.box(29.2, 24.6, 46.2, 34.8, 25.8, 53, c['mid'], p.add(pic.crop((29, 24, 35, 31))), c['grey'], c['grey'], c['grey'])
    # the panel
    f = pic.crop((16, 54, 48, 66)).copy()
    for x in range(32):                            # (what the lamps and the round body hide)
        for y in range(12):
            if 4 <= x <= 8 or 23 <= x <= 27 or y > 6:
                f.putpixel((x, y), hexa(LILAC if y < 9 else GREY))
    side = p.add(rim(flat(5, 12, LILAC)))
    p.box(16, 5, 67.4, 48, 17, 72, p.add(f), p.add(rim(flat(32, 5, PALE))), side, side, None)
    lamp = p.add(rows(6, (1, DARK), (2, WHITE), (1, PALE), (4, LILAC), (3, '#bd6252'), (1, LILAC), (2, DARK)))
    for x in (22, 42):
        p.lathe(x, 73, [(0, 23.4, 0), (1.7, 23, .07), (2.5, 22, .14), (2.5, 9, 1)], lamp, 12)
        p.lathe(x, 73, [(3.0, 11.2, 0), (3.0, 8.4, 1)], c['dark'], 12, cap=c['grey'])
    # the tray
    tray = flat(32, 28, GREY, LINE)
    for x in range(1, 31):
        for y in range(1, 27):
            if x in (1, 2, 29, 30) or y > 23:
                tray.putpixel((x, y), hexa('#dedede' if y < 26 else WHITE))
    te, ts = edge(32), edge(28)
    p.box(16, 0, 71, 48, 5, 96, te, p.add(tray), ts, ts, None)
    for s in (0, 1):                               # the braces at its corners
        x0, x1 = (18.4, 23) if s == 0 else (41, 45.6)
        p.prism([(x0, 86), (x1, 92.4), (x0, 92.4)] if s == 0 else [(x1, 86), (x1, 92.4), (x0, 92.4)], 5, 9, c['lilac'], c['pale'])
    # the smaller body and the wheel on its lid
    skin = pic.crop((20, 66, 44, 67))
    end = Image.new('RGBA', (24, 17), hexa(GREY))
    for x in range(24):
        for y in range(17):
            r = math.hypot((x - 11.5) / 12, (y - 8) / 8.6)
            end.putpixel((x, y), hexa(LINE if r > .93 else '#acb4bd' if .8 < r < .87 else GREY))
    barrel(p, 20, 44, 5, 15.5, 78.5, 92, skin, end, full=True)
    wheel = pic.crop((27, 76, 37, 86))
    ring = p.color(DARK)
    pts = [(32 + 4.6 * math.cos(2 * math.pi * i / 14), 12.7 + 4.6 * math.sin(2 * math.pi * i / 14)) for i in range(14)]
    t = p.add(wheel)
    uv = lambda x, y: t.at(.5 + (x - 32) / 10, .5 - (y - 12.7) / 10)
    for i in range(14):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 14]
        p.tri((32, 12.7, 93.6), (bx, by, 93.6), (ax, ay, 93.6), [uv(32, 12.7), uv(bx, by), uv(ax, ay)])
        p.quad((bx, by, 91.9), (ax, ay, 91.9), (ax, ay, 93.6), (bx, by, 93.6), ring)
    return p


# --- the rooms' things -------------------------------------------------------------------------------------------------
@prop
def fac_dome():
    """3E9 / 3E8: a glass egg, blue with gold in it, standing in a gold-edged machine"""
    p = Prop('fac_dome', 1, 2, 0x202)
    pic = tiles(SETS, '3E9;3E8')
    f = rim(pic.crop((0, 23, 16, 32)))
    side = Image.new('RGBA', (9, 9), hexa('#83838b'))
    side.paste(hexa('#decd83'), (0, 0, 9, 2))
    s = p.add(rim(side))
    top = flat(16, 9, '#dee6ee', LINE)
    for x in range(16):
        for y in range(9):
            if x in (1, 2, 13, 14) and 0 < y < 8:
                top.putpixel((x, y), hexa('#decd83'))
            elif 3 <= x <= 12 and math.hypot(x - 7.5, (y - 4) * 1.2) < 4.9:
                top.putpixel((x, y), hexa(DARK))
    p.box(.2, 0, 22.8, 15.8, 9, 31.8, p.add(f), p.add(top), s, s.flip(), s)
    glass = Image.new('RGBA', (32, 18), hexa('#62acee'))
    for x in range(32):
        for y in range(18):
            v = '#73bdf6' if (x + y) % 2 else '#62acee'
            if y > 4 and (x + y) % 2 == 0:
                v = '#cd9c52' if y > 10 or x % 4 else '#decd83'
            if (x - 27) ** 2 / 6 + (y - 6) ** 2 / 9 < 1:              # (light on its south-west shoulder)
                v = '#ffffff'
            glass.putpixel((x, y), hexa(DARK if y > 16 else v))
    R, y0, H = 4.7, 7.5, 15.5
    ring = []
    for i in range(13):                            # an egg: widest a little under its middle, cut off where it stands in the machine
        t = i / 12
        y = y0 + H * (1 - t)
        m = y0 + H * .42
        q = (y - m) / (y0 + H - m) if y > m else (m - y) / (H * .62)
        ring.append((R * math.sqrt(max(0, 1 - q * q)), y, t))
    p.lathe(8, 27.3, ring, p.add(glass), 16, project=False)
    return p


@prop
def fac_case():
    """3E3 / 3EA: a glass case with water and a stone ball in it, on a gold stand"""
    p = Prop('fac_case', 1, 2, 0x3E5)
    pic = tiles(SETS, '3E3;3EA')
    z0, z1 = 18.6, 31.6
    glass = pic.crop((0, 3, 16, 22))
    for y in range(19):                            # (the frame's posts all the way)
        for x in (0, 15):
            glass.putpixel((x, y), hexa(LINE))
    side = Image.new('RGBA', (13, 19), hexa('#bdcde6'))
    for x in range(13):
        for y in range(19):
            if y > 9:
                side.putpixel((x, y), hexa('#62acee' if (x + 2 * y) % 7 else '#dee6ee'))
            elif (x + y) % 9 in (3, 4):
                side.putpixel((x, y), hexa('#dee6ee'))
    top = flat(16, 13, '#9cb4de', DARK)
    for x in range(1, 15):                         # (a lid: its frame, a knob)
        for y in range(1, 12):
            if x in (1, 14) or y in (1, 11):
                top.putpixel((x, y), hexa(GREY))
    s = p.add(rim(side))
    p.box(.3, 8.6, z0, 15.7, 22.5, z1, p.add(rim(glass)), p.add(top), s, s, s)
    k = p.color(DARK)
    p.box(6.6, 22.5, 24.2, 9.4, 23.6, 26.2, k, p.color(PALE), k, k, k)
    band = pic.crop((0, 21, 16, 27))
    b = p.add(band)
    p.box(0, 3.6, z0 - .3, 16, 8.7, z1 + .3, b, p.color(DARK), b.part(0, 0, .8, 1), b.part(0, 0, .8, 1), b)
    leg, gold = p.color(LINE), p.color('#cd9c52')
    for x in (.8, 11.8):
        for z in (z0, z1 - 3):
            p.box(x, 0, z, x + 3.4, 3.7, z + 3, leg, None, leg, leg, leg)
            p.box(x + 1.1, .5, z + 3, x + 2.3, 3.2, z + 3.2, gold)
    back = p.color('#833931')
    p.box(3.5, 0, z0 + 2, 12.5, 3.7, z0 + 4, back, None, None, None, None)
    return p


@prop
def fac_goldtable():
    """3F3.. / 3C3.. / 3FB..: the white table with a dark top set in gold, on four white feet"""
    p = Prop('fac_goldtable', 2, 3, 0x3E5)
    pic = tiles(SETS, '3F3,3F4;3C3,3C5;3FB,3FC')
    H, z0, z1 = 9, 15.4, 39.4
    top = rim(pic.crop((0, 6, 32, 30)), '#52526a')
    apron = pic.crop((0, 30, 32, 34))
    a = p.add(apron)
    p.box(0, H - 4, z0, 32, H, z1, a, p.add(top), a.part(0, 0, .75, 1), a.part(0, 0, .75, 1), a, p.color('#6a6a7b'))
    w, sh, ln = p.color(WHITE), p.color('#cdbdc5'), p.color('#52526a')
    for x in (1, 27.6):
        for z in (z0 + .6, z1 - 4):
            p.box(x, 1.4, z, x + 3.4, 5, z + 3.4, w, None, sh, sh, sh)
            p.box(x - .5, 0, z, x + 3.9, 1.5, z + 4.2, w, sh, sh, sh, ln)
    trim = pic.crop((4, 34, 28, 35))
    t = p.add(trim)
    p.box(4.4, 4, z1 - 1, 27.6, 5, z1 - .4, t, None, None, None, None, ln)
    return p


@prop
def fac_armchair():
    """3F5 / 3FD / 3FA: the dark armchair that looks west"""
    p = Prop('fac_armchair', 1, 3, 0x3E5)
    c = {k: p.color(v) for k, v in dict(line='#31314a', blue='#414a6a', seat='#62627b', lite='#737ba4').items()}

    def block(x0, y0, z0, x1, y1, z1, top, front=None, west=None):
        w, h, d = (max(int(round(v)), 2) for v in (x1 - x0, y1 - y0, z1 - z0))
        f = p.add(flat(w, h, front or '#414a6a', '#31314a')) if h > 2 and w > 2 else c['blue']
        s = p.add(flat(d, h, west or '#414a6a', '#31314a')) if h > 2 and d > 2 else c['blue']
        t = p.add(flat(w, d, top, '#31314a')) if d > 2 and w > 2 else p.color(top)
        p.box(x0, y0, z0, x1, y1, z1, f, t, s, s, f)
    block(.4, 1.5, 22.2, 11.6, 6, 36.6, '#62627b', west='#52526a')          # the seat
    block(0, 1.5, 18.6, 12, 9.6, 22.4, '#737ba4')                           # its arms
    block(0, 1.5, 36.2, 12, 9.6, 40, '#737ba4')
    block(11.2, 1.5, 18.2, 15.8, 16, 40.4, '#737ba4')                       # the back
    block(10, 6, 22.6, 11.6, 14, 36, '#62627b', west='#62627b')             # its cushion
    for x in (.8, 13):
        for z in (19, 37.4):
            p.box(x, 0, z, x + 2, 1.6, z + 2, c['line'], None, c['line'], c['line'], c['line'])
    return p


@prop
def fac_ship():
    """20E,20F / 216,217: a model ship on a cabinet with four yellow lights"""
    p = Prop('fac_ship', 2, 2, 0x3E5)
    pic = tiles(SETS, '20E,20F;216,217')
    z0, z1, H = 17.5, 32, 9
    f = pic.crop((0, 23, 32, 32))
    side = p.add(rim(flat(14, 9, LILAC)))
    top = flat(32, 15, '#dedede', LINE)
    p.box(.1, 0, z0, 31.9, H, z1 - .1, None, p.add(top), side, side, side)
    p.face(f, 0, 0, z1 - .05, [(3, 3, 14, 6, .7, pic.crop((3, 26, 14, 29))), (18, 3, 29, 6, .7, pic.crop((18, 26, 29, 29)))], p.color(DARK))
    # the ship: its hull (bow to the east), decks, funnel
    red, grey, white, line, pink = (p.color(v) for v in ('#cd837b', '#acb4bd', WHITE, LINE, '#cd837b'))
    Z = 25.2
    hull = lambda b, x0, x1, bow: [(x0, Z - b), (x1, Z - b), (bow, Z), (x1, Z + b), (x0, Z + b)]
    ports = Image.new('RGBA', (24, 3), hexa('#acb4bd'))
    for x in range(2, 22, 2):
        ports.putpixel((x, 1), hexa(DARK))
    ports = p.add(ports)
    p.prism(hull(4.4, 3, 22, 28), H, H + .6, line, line)
    p.prism(hull(3.4, 4, 21, 26), H + .6, H + 2.6, red, red)
    p.prism(hull(3.8, 3.4, 21.5, 27.4), H + 2.6, H + 5.4, [ports, ports, ports, ports, ports], white)
    p.box(5, H + 5.4, Z - 2.6, 17, H + 8, Z + 2.6, ports, white, white, white, white)
    p.box(6, H + 8, Z - 2, 13, H + 9.8, Z + 2, white, white, white, white, white)
    p.lathe(9.4, Z, [(1.7, H + 13, 0), (1.9, H + 9.8, 1)], p.add(rows(6, (1, WHITE), (2, '#cd837b'))), 12, cap=line)
    p.box(18, H + 5.4, Z - 1.2, 20.4, H + 7.4, Z + 1.2, white, white, white, white, white)
    p.box(18.9, H + 7.4, Z - .3, 19.5, H + 11, Z + .3, grey, grey, grey, grey, grey)
    return p


@prop
def fac_desk_plain():
    """240,242 / 248,24A: the desk alone"""
    return desk('fac_desk_plain', False)


@prop
def fac_desk():
    """241,242 / 249,24A: a lilac desk on red legs, a computer on it with its keyboard before it"""
    return desk('fac_desk', True)


def desk(name, computer):
    p = Prop(name, 2, 2, 0x202)
    pic = tiles(SETS, '241,242;249,24A')
    H, z0, z1 = 8, 18.6, 31.4
    top = flat(32, 13, PALE, DARK)
    for y in range(1, 12):
        for x, c in ((1, '#bd6252' if y % 2 else '#deaca4'), (2, DARK), (29, '#6a7b7b'), (30, '#bd6252' if y % 2 else '#deaca4')):
            top.putpixel((x, y), hexa(c))
    edge = p.add(rows(32, (3, LILAC), (1, LINE)))
    es = p.add(rows(13, (3, '#deaca4'), (1, LINE)))
    p.box(0, H - 4, z0, 32, H, z1, edge, p.add(top), es, es, edge, p.color(DARK))
    leg = Image.new('RGBA', (3, 5), hexa(LINE))
    for y in range(4):
        leg.putpixel((1, y), hexa('#deaca4' if y < 2 else '#bd6252'))
    leg = p.add(leg)
    for x in (.6, 28.4):
        for z in (z0 + .5, z1 - 3.3):
            p.box(x, 0, z, x + 3, H - 4, z + 2.8, leg, None, leg, leg, leg)
    if not computer:
        return p
    white, pale, dark, lilac = (p.color(v) for v in (WHITE, PALE, DARK, LILAC))
    scr = pic.crop((2, 9, 15, 17))
    side = p.add(rim(flat(6, 9, PALE), DARK))
    p.box(3, H, z0 + .8, 15, H + 1.2, z0 + 5.8, dark, dark, dark, dark, dark)
    p.box(2.5, H + 1, z0 + .4, 15.5, H + 10, z0 + 5.4, None, white, side, side, side)
    p.face(rim(scr.resize((13, 9), 0), DARK), 2.5, H + 1, z0 + 5.45, [(2, 2, 11, 7, .8, flat(9, 5, LINE))], dark)
    keys = pic.crop((3, 17, 16, 23))
    ks = p.add(rows(6, (1, WHITE), (1, LILAC)))
    p.box(2.6, H, z0 + 6.6, 15.4, H + 1.6, z1 - .4, lilac, p.add(rim(keys, DARK)), ks, ks, lilac)
    return p


# --- crates ------------------------------------------------------------------------------------------------------------
def planks(name, cells, H):
    """boards stacked on each other, two stacks side by side (21F, 227, 22F, 237): the drawing `cells` squares long, its lowest H pixels
    the boards' ends; it stands H pixels high, so its top is seen where it is drawn"""
    D = 16 * cells - H
    p = Prop(name, 1, cells, 0x228)
    pic = tiles(SETS, '227;22F')
    ends = tiles(SETS, '237').crop((0, 0, 16, 4))
    f = Image.new('RGBA', (16, H))
    for y in range(0, H, 4):
        f.paste(ends, (0, y))
    f = p.add(f)
    z = 16 * cells - D
    while z < 16 * cells - .01:                    # (in pieces no wider than the picture may be)
        d = min(48, 16 * cells - z)
        first, last = z == 16 * cells - D, z + d >= 16 * cells - .01
        top, s = Image.new('RGBA', (16, d)), Image.new('RGBA', (d, H), hexa('#c55a41'))
        for y in range(d):
            top.paste(pic.crop((0, 4, 16, 5)), (0, y))
        for y in range(0, H, 4):
            s.paste(hexa('#a4522f'), (0, y + 2, d, y + 3))
            s.paste(hexa(LINE), (0, y + 3, d, y + 4))
        for on, k in ((first, 0), (last, d - 1)):
            if on:
                top.paste(hexa(LINE), (0, k, 16, k + 1))
                s.paste(hexa(LINE), (k, 0, k + 1, H))
        sd = p.add(s)
        p.box(.05, 0, z, 15.95, H, z + d - (.05 if last else 0), f if last else None, p.add(top), sd, sd, f if first else None)
        z += d
    return p


def planks_name(cells, H):
    return 'fac_planks_%d_%d' % (cells, H)


def _planks(cells, H):
    def make():
        return planks(planks_name(cells, H), cells, H)
    make.__name__ = planks_name(cells, H)
    prop(make)


for _c, _h in ((1, 8), (2, 8), (3, 8), (4, 8), (3, 16), (4, 16), (3, 24), (4, 24)):
    _planks(_c, _h)


def crates(name, n):
    """n crates one behind the other, two squares wide (3D8,3D9 / 3DA,3DB ... / 3DC,3DD); the first stands against the wall"""
    p = Prop(name, 2, n + 1, 0x228)
    pic = tiles(SETS, '3D8,3D9;3DA,3DB;3DC,3DD')
    front = pic.crop((0, 32, 32, 48))
    for x in range(32):
        front.putpixel((x, 14), hexa('#4a4a62'))
        front.putpixel((x, 15), hexa('#4a4a62'))
    front = rim(front, '#4a4a62')
    side = Image.new('RGBA', (16, 16), hexa('#6a6a73'))
    for x in range(16):
        if x % 4 in (1, 2):
            side.paste(hexa('#946a39'), (x, 0, x + 1, 16))
    f, s, t = p.add(front), p.add(rim(side, '#4a4a62')), p.add(rim(pic.crop((0, 0, 32, 16)), '#4a4a62'))
    for i in range(n):
        z = 16 + 16 * i
        p.box(.1, 0, z + .15, 31.9, 16, z + 15.85, f, t, s, s, f)
    return p


@prop
def fac_crates_2():
    return crates('fac_crates_2', 2)


@prop
def fac_crates_3():
    return crates('fac_crates_3', 3)


# --- low walls for the railings that run north-south, walls and posts --------------------------------------------------
def low_wall(name, z0, z1, x0, x1, H=12):
    """solid, as high as the railings that run east-west; z0 to z1 in pixels from its first square"""
    p = Prop(name, 1, int(math.ceil(z1 / 16)), 0x228)
    n = int(round(z1 - z0))
    w = int(x1 - x0)

    def end(im):
        return p.add(im)
    e = p.add(rim(rows(w, (H - 4, GREY), (1, '#dedede'), (3, GREY))))
    # (its sides in pieces no wider than the picture may be)
    z = z0
    while z < z1 - .01:
        d = min(96, z1 - z)
        m = int(round(d))
        side = Image.new('RGBA', (m, H), hexa(GREY))
        top = Image.new('RGBA', (w, m), hexa('#dedede'))
        for k in range(m):
            first, last = k == 0 and z == z0, k == m - 1 and z + d >= z1 - .01
            for y in range(H):
                side.putpixel((k, y), hexa(LINE if y in (0, H - 1) or first or last else '#6a7b7b' if y == H - 2 else GREY))
            for x in range(w):
                top.putpixel((x, k), hexa(LINE if x in (0, w - 1) or first or last else '#acb4bd' if x == w - 2 else WHITE if x < 3 else '#dedede'))
        s = p.add(side)
        p.box(x0, 0, z, x1, H, z + d, e if z + d >= z1 - .01 else None, p.add(top), s, s, e if z == z0 else None)
        z += d
    return p


# (the railings' runs in the hideout and the shipyard: how many pixels from the square under the corner to the end, on which side)
RUNS = {}


def low(name, z0, z1, side):
    RUNS[name] = (z0, z1, side)

    def make():
        return low_wall(name, z0, z1, *((.5, 7.5) if side == 'w' else (8.5, 15.5)))
    make.__name__ = name
    prop(make)


for _n in range(1, 8):                             # to the railing in the square after the last
    low('fac_low_w%d' % _n, 0, 16 * _n + 12.2, 'w')
    low('fac_low_e%d' % _n, 0, 16 * _n + 12.2, 'e')


@prop
def fac_wall_fill():
    """the white-topped wall that runs north-south, on to the post it ends at: the old ones stopped a square and a half before it"""
    p = Prop('fac_wall_fill', 1, 2, 0x228)
    side = p.add(rows(29, (1, LINE), (21, '#6a7b7b'), (1, LINE)))
    top = Image.new('RGBA', (16, 29))
    a = tiles(SETS, '20A').crop((0, 0, 16, 1))
    for y in range(29):
        top.paste(a, (0, y))
    p.box(0, 0, 0, 16, 23, 29, None, p.add(top), side, side, None)
    return p


@prop
def fac_post():
    """a wall's end post (210 / 220), as the others: its foot three pixels past its square"""
    p = Prop('fac_post', 1, 3, 0x228)
    pic = tiles(SETS, '21E;210;220;213')
    H, z0, z1 = 29, 38, 51
    front = pic.crop((0, 22, 16, 51))
    front.paste(hexa(LINE), (0, 27, 16, 29))
    f, t = p.add(front), p.add(pic.crop((0, 9, 16, 22)))
    s = p.add(flat(13, 29, '#acb4bd', LINE))
    p.box(0, 0, z0, 16, H, z1, f, t, s, s, f)
    return p


@prop
def fac_rail_corner():
    """the last half square of the railing south of the pool in B2F (26A), up to the low wall"""
    p = Prop('fac_rail_corner', 1, 1, 0x228)
    pic = tiles(SETS, '269')
    front = pic.crop((0, 4, 9, 16))
    for x in range(front.width):
        for y in range(front.height):
            r, g, b, _ = front.getpixel((x, y))
            if g > b and g > r - 12:                       # the floor seen through it
                front.putpixel((x, y), (0, 0, 0, 0))
    f, t = p.add(front), p.add(pic.crop((0, 0, 9, 4)))
    p.box(0, 0, 12.5, 9, 12, 16, f, t, None, None, f.flip())
    return p


@prop
def fac_wall_south():
    """Stern's Shipyard: the wall between its two rooms, up to the map's south edge (208, 211, 20A): the old one stuck out past it"""
    p = Prop('fac_wall_south', 1, 5, 0x229)
    H, z0, z1 = 28, 37, 80
    a = tiles(SETS, '20A').crop((0, 0, 16, 1))
    top = Image.new('RGBA', (16, z1 - z0))
    for y in range(z1 - z0):
        top.paste(a, (0, y))
    top.paste(hexa(LINE), (0, 0, 16, 1))
    side = p.add(rows(z1 - z0, (1, LINE), (H - 2, '#6a7b7b'), (1, LINE)))
    end = p.add(rim(rows(16, (6, '#dedede'), (H - 10, GREY), (1, '#dedede'), (3, GREY))))
    p.box(0, 0, z0, 16, H, z1, end, p.add(top), side, side, end)
    return p


@prop
def ship_side_wall():
    """the Abandoned Ship's deck: the side of an upper deck's block, two squares of it, over the deck beside it"""
    p = Prop('ship_side_wall', 1, 2, 0x228)
    s = p.add(rows(32, (26, '#839473'), (1, '#dedec5'), (4, '#839473'), (1, '#6a7b41')))
    p.quad((15.7, 32, 0), (15.7, 32, 32), (15.7, 0, 32), (15.7, 0, 0), s)
    return p
