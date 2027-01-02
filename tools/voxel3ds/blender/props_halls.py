"""Halls, lobbies and public rooms: the Game Corner's glass case, stairs up through a wall, desks, terminals, pillars, displays. Made by
make_props.py (see there); where they stand: places_halls.json.

Brennan's marks of Project QA Change 13, one a prop: his words stand with each.
"""
from PIL import Image

from wjkit import ALL, Art, Prop, Rect, paint, prop, tiles

LINE = '#414a6a'


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    """a colour (or a picture's every colour) t of the way to another"""
    b = rgb(b) if isinstance(b, str) else b
    if isinstance(a, Image.Image):
        out = a.copy()
        px = out.load()
        for y in range(a.height):
            for x in range(a.width):
                if px[x, y][3]:
                    px[x, y] = mix(px[x, y][:3], b, t) + (px[x, y][3],)
        return out
    a = rgb(a) if isinstance(a, str) else a[:3]
    return tuple(int(round(a[i] * (1 - t) + b[i] * t)) for i in range(3))


def flat(w, h, c):
    return Image.new('RGBA', (w, h), (rgb(c) if isinstance(c, str) else tuple(c[:3])) + (255,))


def wall(p, im, x0, foot, z, holes=(), step=112):
    """a wall's face looking south at z, the picture on it a pixel a pixel, its foot at `foot`: cut into pieces the pages take, open where
    holes [(x0, y0, x1, y1)] (the picture's pixels, y down) are"""
    w, h = im.size
    cuts = sorted({0, w} | set(range(0, w, step)) | {v for q in holes for v in (q[0], q[2])})
    for a, b in zip(cuts, cuts[1:]):
        ys = [(0, h)]
        for q in holes:
            if q[0] <= a and b <= q[2]:
                ys = [(t, u) for s, e in ys for t, u in ((s, min(e, q[1])), (max(s, q[3]), e)) if u > t]
        for t, u in ys:
            r = p.add(im.crop((a, t, b, u)))
            p.quad((x0 + a, foot + h - t, z), (x0 + b, foot + h - t, z), (x0 + b, foot + h - u, z), (x0 + a, foot + h - u, z), r)


def flight(p, x0, x1, z, high, tread, riser, side, dark, n=4, rise=3.4, run=3.6, fade=(0, .12, .4, .75), top=32):
    """stairs going up and north through an opening x0..x1, `high` high, in the wall at z: every step a little darker, dark at the top;
    tread, riser: pictures as wide as the opening; side: the walls beside them; top: the wall's height - behind it nothing stands so high
    that it looks out over the wall"""
    lid = lambda d: min(high + 1, top - .95 * d)
    for i in range(n):
        f = fade[min(i, len(fade) - 1)]
        a, b, y, t = z - run * i, z - run * (i + 1), rise * i, rise * (i + 1)
        p.quad((x0, t, a), (x1, t, a), (x1, y, a), (x0, y, a), p.add(mix(riser, dark, f)))
        p.quad((x0, t, b), (x1, t, b), (x1, t, a), (x0, t, a), p.add(mix(tread, dark, f)))
        for x, e, m in ((x0, 0, .12), (x1, 1, 0)):
            c = p.color(mix(side, dark, min(1, f + m)))
            q = [(x, lid(run * i), a), (x, lid(run * (i + 1)), b), (x, t, b), (x, t, a)]
            p.quad(*(q if e else [q[1], q[0], q[3], q[2]]), c)
    y, a = rise * n, z - run * n
    if lid(run * n) > y:
        p.quad((x0, lid(run * n), a), (x1, lid(run * n), a), (x1, y, a), (x0, y, a), p.color(dark))


def block(p, x0, y0, z0, x1, y1, z1, front, top, side=None, back=None):
    """a box with pictures: front, top, its west and east sides (a Rect, or a pair)"""
    w, e = side if isinstance(side, tuple) else (side, side)
    p.box(x0, y0, z0, x1, y1, z1, front, top, w, e, back)


# --- Mauville's Game Corner -----------------------------------------------------------------------------------------------------------
@prop
def gamecorner_case():
    """The light blue panel behind the prize counter as a glass case with depth. Brennan, asked (a) a glass case with depth, (b) lower or
    (c) gone: "lets try options a and c". (c) is places_halls_c.json."""
    p = Prop('gamecorner_case', 7, 2)
    art = Art('MauvilleCity_GameCorner')
    X, Z, D, CH = 144, 32, 7, 6                              # its corner on the map; how deep; the chamfer at its corners
    c = {k: art.pixel(*v)[:3] for k, v in dict(glass=(170, 21), red=(170, 25), pale=(170, 26), teal=(170, 27),
                                               line=(170, 30)).items()}
    white, line = (255, 255, 255), rgb(LINE)
    w0, w1 = 1, 111                                          # its width in the model's pixels
    H, G = 25, 9                                             # its height; where the glass begins
    fw = w1 - w0 - 2 * CH
    # the front: the glass with the wall's clouds behind it, brighter, with glints; under it the red line and the teal foot as drawn
    f = Image.new('RGBA', (fw, H), c['glass'] + (255,))
    clouds = tiles(('building', 'mauville_game_corner'), '212;21A')
    for x in range(fw):
        for y in range(H - G):
            if y in (0, H - G - 1) or x in (0, fw - 1):
                f.putpixel((x, y), white + (255,))
            elif 1 < y < H - G - 3 and 2 < x < fw - 3:
                f.putpixel((x, y), mix(clouds.getpixel(((x + CH + w0) % 16, min(9 + y, 24))), c['glass'], .45) + (255,))
            if (x + y) % 27 in (3, 4, 7) and 1 < y < H - G - 2:
                f.putpixel((x, y), mix(f.getpixel((x, y)), white, .6) + (255,))
    foot = [c['red'], c['pale'], c['teal'], c['teal'], c['teal'], c['teal'], c['teal'], line, line]
    for y in range(G):
        for x in range(fw):
            f.putpixel((x, H - G + y), tuple(foot[y][:3]) + (255,))
    for x in (int(fw / 3), int(2 * fw / 3)):                 # two bars between its panes
        for y in range(H - G):
            f.putpixel((x, y), white + (255,))
    r = p.add(f)
    z0, z1, zc = Z, Z + D, Z + D - CH
    p.quad((w0 + CH, H, z1), (w1 - CH, H, z1), (w1 - CH, 0, z1), (w0 + CH, 0, z1), r)
    corner = r.part(0, 0, 9 / fw, 1)
    p.quad((w0, H, zc), (w0 + CH, H, z1), (w0 + CH, 0, z1), (w0, 0, zc), corner)
    p.quad((w1 - CH, H, z1), (w1, H, zc), (w1, 0, zc), (w1 - CH, 0, z1), corner.flip())
    s = r.part(0, 0, 3 / fw, 1)
    p.quad((w0, H, z0), (w0, H, zc), (w0, 0, zc), (w0, 0, z0), s)
    p.quad((w1, H, zc), (w1, H, z0), (w1, 0, z0), (w1, 0, zc), s)
    # its lid: a pane, white at the edge
    lid = Image.new('RGBA', (fw + 2 * CH, D), mix(c['glass'], white, .35) + (255,))
    for x in range(lid.width):
        lid.putpixel((x, D - 1), white + (255,))
        if (x // 3) % 9 == 2:
            for y in range(1, D - 1):
                lid.putpixel((min(x + y, lid.width - 1), y), white + (255,))
    r = p.add(lid)
    f = lambda x, z: r.at((x - w0) / (w1 - w0), (z - z0) / D)
    poly = [(w0, z0), (w1, z0), (w1, zc), (w1 - CH, z1), (w0 + CH, z1), (w0, zc)]
    for i in range(1, 5):
        t = (poly[0], poly[i], poly[i + 1])
        p.tri(*[(x, H, z) for x, z in t], uv=[f(*q) for q in t])
    return p


# --- Mauville's Gym -------------------------------------------------------------------------------------------------------------------
def gym_end(name, x0, x1, east):
    """The south end of the walls either side of the way in, which were open there. Brennan: "it looks to just need to be made bigger to
    align with whats above it", "needs to be realigned together"."""
    p = Prop(name, (x1 - x0 + 15) // 16, 4)
    top = Art('MauvilleCity_Gym').cut(x0, 19 * 16, x1, 19 * 16 + 1)          # the wall's top, its last row of pixels, let down its end
    im = Image.new('RGBA', (x1 - x0, 24))
    for y in range(24):
        im.paste(mix(top, (0, 0, 0), .06), (0, y))
    p.quad((0, 24, 64.4), (x1 - x0, 24, 64.4), (x1 - x0, -1, 64.4), (0, -1, 64.4), p.add(im))
    return p


@prop
def gym_end_west():
    return gym_end('gym_end_west', 0, 32, False)


@prop
def gym_end_east():
    return gym_end('gym_end_east', 128, 160, True)


# --- Mt. Pyre -------------------------------------------------------------------------------------------------------------------------
@prop
def pyre_steps_up():
    """The way up in Mt. Pyre's back walls: steps going up into the dark. Brennan: "the inside frame on the left corner needs fixed"
    (the drawing's own shadow beside the steps was folded round the corner)."""
    p = Prop('pyre_steps_up', 3, 2)
    art = Art('MtPyre_1F')
    pale, white, green, grey, dark = (art.pixel(*v)[:3] for v in ((190, 17), (189, 18), (190, 20), (190, 19), (190, 13)))
    tread, riser = flat(32, 4, pale), flat(32, 4, green)
    for x in range(32):
        tread.putpixel((x, 3), (white if x % 2 else pale) + (255,))
        riser.putpixel((x, 0), grey + (255,))
    flight(p, 8, 40, 32, 21, tread, riser, mix(grey, dark, .35), mix(dark, (0, 0, 0), .35), rise=3.6)
    return p


@prop
def pyre_stair_cheeks():
    """The flight up through the wall between two levels: its walls. Brennan, on the gap between the stairs and the pillar beside them: "fill
    in the empty space"."""
    return stair_cheeks('pyre_stair_cheeks', 1)


@prop
def pyre_stair_cheeks_wide():
    """... of the 4F, whose flight is three squares wide"""
    return stair_cheeks('pyre_stair_cheeks_wide', 3)


def stair_cheeks(name, wide):
    p = Prop(name, 2 + wide, 2)
    east = 16 + 16 * wide
    art = Art('MtPyre_5F')
    body, light, line, shade = (art.pixel(*v)[:3] for v in ((52, 80), (49, 80), (47, 80), (55, 80)))
    im = flat(20, 32, body)
    for y in range(32):
        for x in range(20):
            if x in (0, 19) or y in (0, 31):
                im.putpixel((x, y), line + (255,))
            elif y == 1 or x == 18:
                im.putpixel((x, y), light + (255,))
    s = p.add(im)
    top = flat(8, 20, light)
    for y in range(20):
        top.putpixel((0, y), line + (255,))
        top.putpixel((7, y), line + (255,))
    for x in range(8):
        top.putpixel((x, 0), line + (255,))
    t = p.add(top)
    b = p.color(shade)
    p.box(8, 0, 12, 16, 32, 31.9, None, t, b, s, b)
    p.box(east, 0, 12, east + 8, 32, 31.9, None, t, s, b, b)
    p.quad((14.5, 32, 31.95), (16, 32, 31.95), (16, 0, 31.95), (14.5, 0, 31.95), p.color(body))
    return p


# --- the Battle Frontier's lobbies ----------------------------------------------------------------------------------------------------
@prop
def palace_table():
    """The Battle Palace lobby's white table behind a terminal, whole (the terminal's drawing had cut it off). Brennan: "desk is cut off fill
    it back in", "left foot of desk is missing". The one opposite is whole; this is it mirrored."""
    p = Prop('palace_table', 2, 3)
    art = Art('BattleFrontier_BattlePalaceLobby')
    white, e = art.pixel(40, 90)[:3], art.pixel(56, 104)[:3]
    tops = art.cut(32, 80, 56, 96), art.cut(56, 96, 80, 112)     # the two boards; the second as the one beside it, which is whole
    gold, bright, line = art.pixel(64, 115)[:3], art.pixel(54, 116)[:3], rgb(LINE)
    band = flat(24, 3, white)
    for x in range(24):
        for y, c in enumerate((art.pixel(64, 112)[:3], e, gold)):
            band.putpixel((x, y), tuple(c) + (255,))
    f, s = p.add(band), p.add(mix(band, e, .45))
    g, d, b = p.color(gold), p.color(mix(gold, line, .45)), p.color(bright)
    for top, z in zip(tops, (6, 22)):
        for y in range(16):                                      # (their corners are drawn with the floor behind them)
            for x in range(24):
                c = top.getpixel((x, y))[:3]
                if sum(abs(a - b) for a, b in zip(c, white)) > 40 or x in (0, 23) or y in (0, 15):
                    top.putpixel((x, y), e + (255,))
        p.box(0.1, 3, z, 23.9, 6, z + 16, f if z == 22 else None, p.add(top), s, s, s if z == 6 else None)
    for x in (.6, 20.4):
        for z in (6.6, 33.8):
            p.box(x, 0, z, x + 3, 3, z + 3, g, None, d, d, d)
            p.box(x + .8, 0, z + 3, x + 2.2, 1.4, z + 3.8, b, b, d, d)
    return p


@prop
def factory_terminal():
    """The terminal on the Battle Factory lobby's counters. Brennan: "needs to be 3D"."""
    p = Prop('factory_terminal', 1, 1)
    art = Art('BattleFrontier_BattleFactoryLobby')
    line, green, lid = rgb(LINE), art.pixel(177, 110)[:3], art.pixel(184, 103)[:3]
    front = art.cut(176, 105, 192, 119)                          # as drawn: its green frame, gilded corners, the bright glass, the keys
    for y in range(14):
        for x in range(16):
            if x in (0, 15) or y in (0, 13):
                front.putpixel((x, y), line + (255,))
    side = flat(9, 14, mix(green, line, .15))
    for y in range(14):
        for x in range(9):
            if x in (0, 8) or y in (0, 13):
                side.putpixel((x, y), line + (255,))
            elif y in (4, 6, 8) and 1 < x < 7:
                side.putpixel((x, y), mix(green, line, .65) + (255,))
    s = p.add(side)
    top = flat(16, 9, lid)
    for x in range(16):
        for y in range(9):
            if x in (0, 15) or y in (0, 8):
                top.putpixel((x, y), line + (255,))
            elif x in (1, 14) and y in (1, 7):
                top.putpixel((x, y), art.pixel(177, 105)[:3] + (255,))
            elif x in (1, 14) or y == 7:
                top.putpixel((x, y), green + (255,))
    H = 10
    p.box(0.2, H, 6, 15.8, H + 14, 15, p.add(front), p.add(top), s, s, s)
    return p


def planter(name, x, y, flip):
    """The Battle Arena's planters: a stone trough on feet with leaves standing in it. Brennan: "needs to be 3D", then "not correct"."""
    p = Prop(name, 1, 1)
    art = Art('BattleFrontier_BattleArenaCorridor')
    X, Y = 16 * x, 16 * y
    d = art.cut(X, Y, X + 16, Y + 16)
    line, rim, body, soil = rgb(LINE), art.pixel(4, 3 * 16 + 10)[:3], art.pixel(5, 3 * 16 + 12)[:3], '#5a3a2a'
    leaf = Image.new('RGBA', (16, 9))
    for j in range(9):                                           # the leaves alone: what is green or red in the drawing
        for i in range(16):
            r, g, b = d.getpixel((i, j))[:3]
            if (g > r + 24 and g > b + 40) or (r > g + 60 and r > b + 60):
                leaf.putpixel((i, j), (r, g, b, 255))
    if flip:
        leaf = leaf.transpose(Image.FLIP_LEFT_RIGHT)
    greens = [leaf.getpixel((i, j)) for j in range(9) for i in range(16) if leaf.getpixel((i, j))[3]]
    front = flat(14, 6, body)
    for i in range(14):
        front.putpixel((i, 0), rim + (255,))
        front.putpixel((i, 1), rim + (255,))
        front.putpixel((i, 2), mix(rim, line, .5) + (255,))
        front.putpixel((i, 5), line + (255,))
    for j in range(6):
        front.putpixel((0, j), line + (255,))
        front.putpixel((13, j), line + (255,))
    f = p.add(front)
    s = p.add(mix(front.crop((0, 0, 8, 6)), line, .15))
    Z0, Z1, H = 5.5, 14, 6.5
    p.box(1, 1, Z0, 15, H, Z1, f, None, s, s, s)
    c, k = p.color(rim), p.color(line)
    for q in ((1, Z0, 15, Z0 + 1.2), (1, Z1 - 1.2, 15, Z1), (1, Z0 + 1.2, 2.2, Z1 - 1.2), (13.8, Z0 + 1.2, 15, Z1 - 1.2)):
        p.box(q[0], H, q[1], q[2], H + .7, q[3], c, c, c, c, c)
    p.quad((2.2, H - .6, Z0 + 1.2), (13.8, H - .6, Z0 + 1.2), (13.8, H - .6, Z1 - 1.2), (2.2, H - .6, Z1 - 1.2), p.color(soil))
    for x0 in (2, 11):
        p.box(x0, 0, Z0 + .5, x0 + 3, 1, Z1 - .5, k, None, k, k, k)
    # the leaves: the drawn tuft three times through the trough, turned, and small blades between
    t = p.add(leaf)
    cz = (Z0 + Z1) / 2
    for dx, dz, w, h in ((8, 0, 0, 10.5), (6.2, 3.4, 0, 9.5), (6.2, -3.4, 0, 9.5)):
        a, b = (8 - dx, cz - dz), (8 + dx, cz + dz)
        p.quad((a[0], H - .6 + h, a[1]), (b[0], H - .6 + h, b[1]), (b[0], H - .6, b[1]), (a[0], H - .6, a[1]), t)
        p.quad((b[0], H - .6 + h, b[1]), (a[0], H - .6 + h, a[1]), (a[0], H - .6, a[1]), (b[0], H - .6, b[1]), t.flip())
    for i, (x0, z0, h, lx, lz) in enumerate(((4, 8, 6, -1.6, .8), (6.5, 11, 5, -.6, 1.8), (9, 8.5, 7, .4, -1.2), (11.5, 11, 5.5, 1.4, 1.4),
                                             (12.2, 8, 6, 2, -.6), (7.6, 9.6, 8, .2, .6))):
        k = p.color(greens[(i * 7) % len(greens)][:3])
        p.quad((x0 + lx, H + h, z0 + lz), (x0 + lx + .4, H + h, z0 + lz), (x0 + 1.5, H - .6, z0), (x0, H - .6, z0), k)
        p.quad((x0 + lx + .4, H + h, z0 + lz), (x0 + lx, H + h, z0 + lz), (x0, H - .6, z0), (x0 + 1.5, H - .6, z0), k)
    return p


@prop
def arena_planter_red():
    return planter('arena_planter_red', 0, 3, False)


@prop
def arena_planter_green():
    return planter('arena_planter_green', 17, 3, False)


# --- Lavaridge's Pokemon Center -------------------------------------------------------------------------------------------------------
def potted_palm(p, art, x0, y0, cx, cz, x1=None):
    """the Centers' palm in its pot: the pot turned, the drawn leaves on two cards across each other; (x0, y0): its drawing on the map"""
    x1 = x1 or x0 + 16
    line = rgb(LINE)
    d = art.cut(x0, y0, x0 + 16, y0 + 32)
    pot = [d.getpixel((8, j))[:3] for j in range(20, 30)]
    white, grey, pale = (255, 255, 255), (139, 139, 156), (205, 189, 197)
    side = flat(12, 9, grey)
    for i in range(12):
        side.putpixel((i, 0), white + (255,))
        side.putpixel((i, 1), white + (255,))
        side.putpixel((i, 8), line + (255,))
        if 3 < i < 8:
            for j in (4, 5):
                side.putpixel((i, j), pale + (255,))
    p.lathe(cx, cz, [(4.6, 8.5, 0), (4.6, 7, .2), (3.6, 0, 1)], p.add(side), 14)
    p.lathe(cx, cz, [(4.6, 8.5, 0), (3.7, 8.5, .9)], p.color(line), 14, floor=None, project=False)
    e = p.color('#ac7331')
    p.cylinder(cx, cz, 3.8, 6, 7.4, e, p.color(line), 12)
    leaf = Image.new('RGBA', (16, 18))
    for j in range(18):
        for i in range(16):
            r, g, b = d.getpixel((i, j + 10))[:3]
            if g > r + 20 and g > b + 30:
                leaf.putpixel((i, j), (r, g, b, 255))
    # (its outline, where it touches the leaves)
    out = leaf.copy()
    for j in range(18):
        for i in range(16):
            if not leaf.getpixel((i, j))[3] and d.getpixel((i, j + 10))[:3] == line and any(
                    0 <= i + a < 16 and 0 <= j + b < 18 and leaf.getpixel((i + a, j + b))[3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                out.putpixel((i, j), line + (255,))
    t = p.add(out)
    for dx, dz in ((8, 0), (5.7, 5.7), (5.7, -5.7)):
        a, b = (cx - dx, cz - dz), (cx + dx, cz + dz)
        p.quad((a[0], 24, a[1]), (b[0], 24, b[1]), (b[0], 6, b[1]), (a[0], 6, a[1]), t)
        p.quad((b[0], 24, b[1]), (a[0], 24, a[1]), (a[0], 6, a[1]), (b[0], 6, b[1]), t.flip())


@prop
def lavaridge_spring():
    """The way out to the hot spring in Lavaridge's Pokemon Center: a doorway with its blue curtain, a palm either side. Brennan: "this
    whole sections needs fixed" (it was a table of thin boards)."""
    p = Prop('lavaridge_spring', 7, 3)
    art = Art('LavaridgeTown_PokemonCenter_1F')
    sets = art.sets
    X = 16
    im = Image.new('RGBA', (112, 33))
    for cx, col in enumerate(('20B;213',) * 6 + ('24A;252',)):
        im.paste(tiles(sets, col), (16 * cx, 0))
    im.paste(im.crop((32, 31, 33, 32)).resize((112, 1)), (0, 32))
    # the door's frame as drawn, the wall beside it plain
    line = rgb(LINE)
    l, r, t = 28 - X, 52 - X, 7
    for y in range(t, 33):
        for x in range(l, r):
            im.putpixel((x, y), line + (255,))
    wall(p, im, 0, -1, 32, [(l + 1, t + 1, r - 1, 33)])
    dark, floor = mix(art.pixel(40, 20)[:3], (0, 0, 0), .25), art.pixel(40, 30)[:3]
    x0, x1, H, Z = l + 1, r - 1, 32 - t - 1, 32
    p.quad((x0, H, Z), (x0, H, Z - 12), (x0, 0, Z - 12), (x0, 0, Z), p.color(mix(dark, (0, 0, 0), .15)))
    p.quad((x1, H, Z - 12), (x1, H, Z), (x1, 0, Z), (x1, 0, Z - 12), p.color(mix(dark, (0, 0, 0), .3)))
    p.quad((x0, H, Z - 12), (x1, H, Z - 12), (x1, 0, Z - 12), (x0, 0, Z - 12), p.color(dark))
    p.quad((x0, .5, Z - 12), (x1, .5, Z - 12), (x1, .5, Z - 4), (x0, .5, Z - 4), p.color(mix(floor, dark, .55)))
    p.quad((x0, .5, Z - 4), (x1, .5, Z - 4), (x1, .5, Z), (x0, .5, Z), p.color(floor))
    # posts and lintel
    c, s = p.color(mix(line, (255, 255, 255), .12)), p.color(line)
    for a in (l - .5, r - 1.5):
        p.box(a, 0, Z, a + 2, H + 1, Z + 1.2, c, c, s, s)
    p.box(l - .5, H, Z, r + .5, H + 2, Z + 1.6, c, c, s, s)
    # the curtain: a rail and three lengths of cloth, the spring's mark across them
    cloth = art.cut(29, 8, 51, 17)
    for y in range(9):
        for x in range(22):
            if cloth.getpixel((x, y))[:3] == line:
                cloth.putpixel((x, y), cloth.getpixel((11, y)))
    q = p.add(cloth)
    for i, (a, b, out) in enumerate(((0, 7, .5), (7.4, 14.6, .9), (15, 22, .6))):
        z = Z - .6
        k = q.part(a / 22, 0, b / 22, 1)
        p.quad((x0 + a, H, z), (x0 + b, H, z), (x0 + b, H - 11, z + out), (x0 + a, H - 11, z + out), k)
        p.quad((x0 + b, H, z), (x0 + a, H, z), (x0 + a, H - 11, z + out), (x0 + b, H - 11, z + out), k.flip())
    potted_palm(p, art, 16, 0, 24 - X, 36)
    potted_palm(p, art, 48, 0, 56 - X, 36)
    return p


# --- the Devon Corporation ------------------------------------------------------------------------------------------------------------
DEVON = ('building', 'facility')


def devon_wall(cols, doors, rows=33):
    """the back wall's face, `cols` the squares of its upper row and lower row ('388;390' each), plain where a doorway was drawn"""
    im = Image.new('RGBA', (16 * len(cols), rows))
    for i, c in enumerate(cols):
        im.paste(tiles(DEVON, c), (16 * i, 0))
    im.paste(im.crop((0, 31, im.width, 32)), (0, 32))
    plain = tiles(DEVON, '388;390')
    for x0, _ in doors:                                          # (the frame is drawn from x0 to x0 + 32)
        for x in range(x0 - 1, x0 + 33):
            im.paste(plain.crop((x % 16, 0, x % 16 + 1, 32)), (x, 0))
    return im


def devon_frame(p, x0, z, foot=0):
    """the grey frame round a doorway, standing out of the wall; the opening is x0 + 4 to x0 + 28, 21 high"""
    line, grey, dark, pale = p.color(LINE), p.color('#a0949c'), p.color('#7b7b8b'), p.color('#bdacb4')
    for a in (x0, x0 + 28):
        p.box(a, foot, z, a + 4, 21, z + 1.6, grey, None, dark, dark)
        p.box(a, foot, z + 1.6, a + .8, 24, z + 1.9, line, line, line, line)
        p.box(a + 3.2, foot, z + 1.6, a + 4, 21, z + 1.9, line, line, line, line)
    p.box(x0, 21, z, x0 + 32, 24.4, z + 1.8, pale, grey, dark, dark, None, dark)
    p.box(x0, 24.4, z, x0 + 32, 25, z + 2, line, line, line, line)
    p.box(x0 + 3.2, 20.6, z, x0 + 28.8, 21.2, z + 2, line, None, line, line, None, line)


def devon_up(p, x0, z, top=32):
    """the red carpet's stairs going up into the dark"""
    tread, riser = flat(24, 4, '#e66a39'), flat(24, 4, '#cd3118')
    for y in range(4):
        for x, c in ((0, '#94391a'), (23, '#cd3118'), (1, '#83a49c'), (22, '#83a49c')):
            tread.putpixel((x, y), rgb(c) + (255,))
            riser.putpixel((x, y), mix(c, (0, 0, 0), .12) + (255,))
    for x in range(24):
        riser.putpixel((x, 0), mix(riser.getpixel((x, 0)), '#94391a', .5) + (255,))
    flight(p, x0 + 4, x0 + 28, z, 21, tread, riser, '#525a7b', '#1f2338', top=top)


def devon_down(p, x0, z):
    """the head of the stairs down: the carpet's edge, two steps falling away, dark behind"""
    a, b, d = x0 + 4, x0 + 28, 13
    side, dark = '#414a6a', '#1f2338'
    p.quad((a, 21, z), (a, 21, z - d), (a, 0, z - d), (a, 0, z), p.color(mix(side, dark, .55)))
    p.quad((b, 21, z - d), (b, 21, z), (b, 0, z), (b, 0, z - d), p.color(mix(side, dark, .35)))
    p.quad((a, 21, z - d), (b, 21, z - d), (b, 0, z - d), (a, 0, z - d), p.color(mix(side, dark, .75)))
    for i, (z0, z1, c) in enumerate(((0, 2.6, '#cd3118'), (2.6, 3.4, '#94391a'), (3.4, 6, '#8a2a20'), (6, 6.8, '#5a2224'), (6.8, d, dark))):
        p.quad((a, .6, z - z1), (b, .6, z - z1), (b, .6, z - z0), (a, .6, z - z0), p.color(c))


@prop
def devon_wall_1f():
    """Devon 1F: the stairs in the east alcove. Brennan: "stairs need to be going up into the entrance like its going up then dark at top of
    stairs"."""
    p = Prop('devon_wall_1f', 3, 2)
    im = devon_wall(['38A;392', '38B;393', '38C;394'], [(8, 0)]).crop((0, 4, 48, 33))
    wall(p, im, 0, -1, 32, [(12, 7, 36, 29)])
    devon_frame(p, 8, 32)
    devon_up(p, 8, 32, 28)
    return p


@prop
def devon_wall_2f():
    """Devon 2F's back wall: one stairway up, one down, and its two corners, solid. Brennan: "looks like the wall that connects to the corner is a
    black void, its not all the way upwards", "the stairs need to look like theyre going upwards"."""
    p = Prop('devon_wall_2f', 19, 3)
    row = '39A 38A 38B 38C 388 389 388 389 388 389 388 389 388 38A 38B 38C 389 388 39B'.split()
    low = '3A0 392 393 394 390 391 390 391 390 391 390 391 390 395 396 397 391 390 3A1'.split()
    im = devon_wall(['%s;%s' % (a, b) if a not in ('39A', '39B') else '388;390' for a, b in zip(row, low)], [(24, 0), (216, 0)])
    wall(p, im, 0, -1, 32, [(28, 11, 52, 33), (220, 11, 244, 33)])
    devon_frame(p, 24, 32)
    devon_up(p, 24, 32)
    devon_frame(p, 216, 32)
    devon_down(p, 216, 32)
    # the corners: a block a square deep, as high as the wall, its top the wall's own coping
    face = tiles(DEVON, '388;390')
    f = p.add(face)
    top = flat(16, 16, '#e6a462')
    for i in range(16):
        for q in ((i, 0), (0, i), (15, i)):
            top.putpixel(q, rgb('#835a31') + (255,))
    t = p.add(top)
    for x in (0, 288):
        p.box(x, 0, 32, x + 16, 32, 48, f, t, f, f)
    return p


@prop
def devon_wall_3f():
    """Devon 3F: the stairs down. Brennan: "small sliver still here"."""
    p = Prop('devon_wall_3f', 19, 2)
    row = '388 38A 38B 38C'.split() + ['388', '389'] * 7 + ['388']
    low = '390 395 396 397'.split() + ['390', '391'] * 7 + ['390']
    im = devon_wall(['%s;%s' % q for q in zip(row, low)], [(24, 0)])
    wall(p, im, 0, -1, 32, [(28, 11, 52, 33)])
    devon_frame(p, 24, 32)
    devon_down(p, 24, 32)
    return p


@prop
def devon_desk():
    """Devon 2F's desk with its computer. Brennan: "all computers and desks need to be 3D"."""
    p = Prop('devon_desk', 2, 2)
    c = {k: p.color(v) for k, v in dict(line=LINE, top='#d5def6', edge='#a4acde', side='#838bb4', white='#ffffff', grey='#acb4bd', dark='#5a5a73',
                                        shade='#c5cde6').items()}
    pic = flat(32, 13, '#d5def6')
    for x in range(32):
        for y in range(13):
            if x in (0, 31) or y == 0:
                pic.putpixel((x, y), rgb(LINE) + (255,))
            elif y == 12:
                pic.putpixel((x, y), rgb('#a4acde') + (255,))
    Z0, Z1, H = 18.5, 31.5, 8
    p.box(.2, H - 2.4, Z0, 31.8, H, Z1, c['edge'], p.add(pic), c['side'], c['side'], c['side'])
    p.box(.2, H - 3, Z0, 31.8, H - 2.4, Z1, c['line'], None, c['line'], c['line'], c['line'])
    for x in (1, 28.6):                                          # its feet: a leg front and back, a bar between
        for z in (Z0 + .8, Z1 - 3):
            p.box(x, 0, z, x + 2.4, H - 3, z + 2.2, c['grey'], None, c['side'], c['side'], c['side'])
        p.box(x + .5, 1.6, Z0 + 3, x + 1.9, 2.8, Z1 - 3, None, c['line'], c['line'], c['line'])
    # the computer: a case with its keys before a screen
    keys = flat(13, 6, '#ffffff')
    for y in (1, 3):
        for x in range(1, 12):
            if (x + y // 2) % 2:
                keys.putpixel((x, y), rgb('#acb4bd') + (255,))
    for x in range(13):
        keys.putpixel((x, 5), rgb('#a4acde') + (255,))
    for x in (8, 9, 10):
        keys.putpixel((x, 5), rgb('#5a5a73') + (255,))
    p.box(2.5, H, Z0 + 6, 15.5, H + 1.6, Z1 - 1, c['shade'], p.add(keys), c['grey'], c['grey'], c['grey'])
    screen = paint('''
        wwwwwwwwwwwww
        wsssssssssssw
        wslllllllllsw
        wsldddddddlsw
        wsldggddddlsw
        wsldddggddlsw
        wsldddddddlsw
        wslllllllllsw
        wsssssssssssw
        wwwwwwwwwwwww''', w='#ffffff', s='#d5def6', l=LINE, d='#5a5a73', g='#83c5de')
    p.box(2.5, H, Z0 + .8, 15.5, H + 10, Z0 + 6, p.add(screen), c['white'], c['shade'], c['shade'], c['grey'])
    p.box(3.4, H + 1.2, Z0, 14.6, H + 8.6, Z0 + .8, None, c['shade'], c['grey'], c['grey'], c['grey'])
    return p


@prop
def devon_stool():
    p = Prop('devon_stool', 1, 1)
    seat = paint('''
        ...wwwwww...
        .wwrrrrrrww.
        .wrrrrrrrrw.
        wrrrrrrrrrrw
        wrrrrrrrrrrw
        wrrrrrrrrrrw
        wrrrrrrrrrrw
        wrrrrrrrrrrw
        wrrrrrrrrrrw
        .wrrrrrrrrw.
        .wwrrrrrrww.
        ...wwwwww...''', w='#f6d5cd', r='#cd7b73')
    s = p.add(paint('wwwwwwww\nrrrrrrrr\nrrrrrrrr\nllllllll', w='#f6d5cd', r='#bd5a4a', l=LINE))
    p.lathe(8, 8, [(5.8, 7, 0), (5.8, 4.6, 1)], s, 16, p.add(seat))
    g = p.color('#8b949c')
    p.cylinder(8, 8, 1.4, .8, 4.6, g, None, 8)
    p.cylinder(8, 8, 4, 0, 1, p.color(LINE), p.color('#a4b4cd'), 14)
    return p


@prop
def devon_bin():
    p = Prop('devon_bin', 1, 1)
    side = p.add(paint('''
        wwwwwwwwwwww
        gghhhhgggggd
        gghhhhgggggd
        gghhhhgggggd
        gghhhhgggggd
        gghhhhgggggd
        gghhhhgggggd
        gghhhhgggggd
        llllllllllll''', w='#ffffff', g='#a4b4bd', h='#bdc5cd', d='#83949c', l=LINE))
    p.lathe(8, 9, [(5.6, 10, 0), (5.6, 0, 1)], side, 16)
    w, v, d = p.color('#ffffff'), p.color('#a4acde'), p.color('#5a5a73')
    p.lathe(8, 9, [(5.6, 10, 0), (3.6, 10, 1)], w, 16)
    p.lathe(8, 9, [(3.6, 10, 0), (2.4, 9, 1)], v, 16, project=False)
    p.lathe(8, 9, [(2.4, 9, 0), (2.2, 6, 1)], d, 16, floor=d, project=False)
    return p


@prop
def devon_drawing_table():
    p = Prop('devon_drawing_table', 2, 2)
    d = Art('RustboroCity_DevonCorp_2F').cut(32, 65, 64, 89)
    t = p.add(d)
    c = {k: p.color(v) for k, v in dict(line=LINE, grey='#a4b4bd', green='#6a7b7b', side='#7b8b94').items()}
    Z0, Z1, H = 8, 31, 8
    p.box(0.2, H - 2, Z0, 31.8, H, Z1, c['green'], t, c['side'], c['side'], c['side'])
    p.box(0.2, H - 2.7, Z0, 31.8, H - 2, Z1, c['line'], None, c['line'], c['line'], c['line'])
    for x in (1.4, 27.4):
        for z in (Z0 + 1, Z1 - 4.4):
            p.box(x, 0, z, x + 3.2, H - 2.7, z + 3.2, c['grey'], None, c['side'], c['side'], c['side'])
    return p


@prop
def devon_case():
    """Devon 1F's round glass cases. Brennan: "weird top part of the display still on both of these needs fixed"."""
    p = Prop('devon_case', 1, 2)
    d = Art('RustboroCity_DevonCorp_1F').cut(48, 24, 64, 48)
    glass = paint('''
        wwwwwwwwwwwwwwww
        wabbbwwabbbbbacw
        wabbwwabbbbbbacw
        wabwwabbbbwwbacw
        wawwabbbbwwbbacw
        wabbabbbwwbbbacw
        wabbbbbwwbbbbacw
        wabbbbbbbbbbbacw
        wabbggggggbbbacw
        wabbgttttgbbbacw''', w='#ffffff', a='#bdcde6', b='#9cb4de', c='#83a4d5', g='#83838b', t='#62b4d5')
    base = paint('''
        llllllllllllllll
        yyywttttttttgggg
        yyywttttttttgggg
        yyywttttttttgggg
        yyywttttttttgggg
        nnnnnnnnnnnnnnnn''', l='#bdcde6', y='#eee6a4', w='#ffffff', t='#cd9c52', g='#838394', n='#202452')
    b, g = p.add(base), p.add(glass)
    line, white = p.color(LINE), p.color('#ffffff')
    cx, cz = 8, 23.5
    p.lathe(cx, cz, [(7.6, 6.5, 0), (7.6, 0, 1)], b, 16)
    p.lathe(cx, cz, [(7.6, 6.5, 0), (6.8, 6.5, 1)], white, 16)
    p.lathe(cx, cz, [(6.8, 17, 0), (6.8, 6.5, 1)], g, 16)
    lid = paint('''
        ..wwwwwwww..
        .waabbbbaaw.
        waabbbbwwaaw
        wabbbbwwbbaw
        wabbbwwbbbaw
        wabbwwbbbbaw
        wabwwbbbbwaw
        wawwbbbbwwaw
        wawbbbbwwbaw
        waabbbwwbaaw
        .waabbbbaaw.
        ..wwwwwwww..''', w='#ffffff', a='#d5e6f6', b='#bdcde6')
    p.lathe(cx, cz, [(7.4, 18.4, 0), (7.4, 17, 1)], line, 16, p.add(lid))
    return p


# --- the flower shop ------------------------------------------------------------------------------------------------------------------
def shop_pillar(name, x0, x1, west, east):
    """a pillar of the flower shop's back wall: a square block 7 px out of it, as high. Brennan: "square this out"."""
    p = Prop(name, 1, 3)
    d = Art('Route104_PrettyPetalFlowerShop').cut(x0, 7, x1, 40)
    w = x1 - x0
    o = x0 % 16
    f = p.add(d.crop((0, 0, w, 32)))
    col = d.crop((w // 2, 0, w // 2 + 1, 32)).resize((8, 32), 0)
    line = rgb(LINE)
    back = col.copy()
    for y in range(32):
        col.putpixel((0, y), line + (255,))
        back.putpixel((7, y), line + (255,))
    sw, se = p.add(back), p.add(col)                             # (seen from the west its front edge is on the right, from the east on the left)
    top = flat(w, 8, d.getpixel((w // 2, 0)))
    for y in range(8):
        for x, on in ((0, west), (w - 1, east)):
            if on:
                top.putpixel((x, y), line + (255,))
    p.box(o, 0, 32, o + w, 32, 39.5, f, p.add(top), sw if west else None, se if east else None)
    return p


@prop
def shop_pillar_west():
    return shop_pillar('shop_pillar_west', 0, 8, False, True)


@prop
def shop_pillar_mid():
    return shop_pillar('shop_pillar_mid', 80, 96, True, True)


@prop
def shop_pillar_east():
    return shop_pillar('shop_pillar_east', 232, 240, True, False)


def vase(p, cx, cz, H=9.5, r=3.7):
    s = p.add(paint('''
        lwwwwwwl
        lwwwwggl
        nwwwgggn
        nwwwgggn
        nwwwgggn
        nwwwgggn
        nwwwgggn
        nwwwgggn
        nnnnnnnn''', w='#ffffff', g='#a4a4ac', n=LINE, l='#d5d5de'))
    p.lathe(cx, cz, [(r + .5, H, 0), (r + .5, H - 1.4, .2), (r, H - 1.4, .2), (r, 0, 1)], s, 14)
    p.lathe(cx, cz, [(r + .5, H, 0), (r - .6, H - .2, 1)], p.color('#ffffff'), 14, project=False)
    p.cylinder(cx, cz, r - .5, H - 3, H - 1, p.color(LINE), p.color('#314a39'), 12)


def blossom(p, x, y, z, petal, deep, heart, s=2.1):
    """a flower's head: four petals round its heart, thick, looking up and south"""
    a, b, h = p.color(petal), p.color(deep), p.color(heart)
    p.box(x - s, y - s * .55, z - s * .45, x + s, y + s * .55, z + s * .45, a, a, b, b, b, b)
    p.box(x - s * .55, y - s, z - s * .45, x + s * .55, y + s, z + s * .45, a, a, b, b, b, b)
    p.box(x - s * .45, y - s * .45, z - s, x + s * .45, y + s * .45, z + s * .8, h, a, b, b, b, b)


def stem(p, a, b, c='#62a462', r=.45):
    p.tube([a, ((a[0] + b[0]) / 2 + .4, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2), b], r, p.color(c), 5)


@prop
def shop_vases():
    """The flower shop's two vases, yellow flowers and blue. Brennan: "need to be 3D"."""
    p = Prop('shop_vases', 1, 2)
    for cx, petal, deep, heart in ((4.4, '#dede18', '#bdbd00', '#ffffff'), (12.4, '#4a8bee', '#2f62bd', '#ffffff')):
        vase(p, cx, 20.4)
        for dx, dz, y, s in ((-1.9, -.4, 16.2, 2.2), (2.0, .6, 14.6, 1.9), (.4, -1.6, 18.2, 1.8)):
            stem(p, (cx + dx * .3, 7.5, 20.4 + dz * .3), (cx + dx, y - 1, 20.4 + dz))
            blossom(p, cx + dx, y, 20.4 + dz, petal, deep, '#ffee29' if cx > 8 else heart, s)
        g = p.color('#83cd83'), p.color('#4a8b4a')
        for i, (dx, dz, y) in enumerate(((-3.2, .8, 12.5), (3.0, -.6, 13), (.6, 2.0, 12))):
            q = [(cx + dx, y, 20.4 + dz), (cx + dx + .5, y, 20.4 + dz), (cx + dx * .2 + 1.1, 8, 20.4 + dz * .3), (cx + dx * .2 - .7, 8, 20.4 + dz * .3)]
            p.quad(*q, g[i % 2])
            p.quad(q[1], q[0], q[3], q[2], g[i % 2])
    return p


@prop
def shop_vase_pink():
    p = Prop('shop_vase_pink', 1, 2)
    cx, cz = 12.2, 20.4
    vase(p, cx, cz)
    for dx, dz, y, s in ((-3.6, .4, 14, 1.9), (-.2, -.4, 16.2, 2)):
        stem(p, (cx + dx * .3, 7.5, cz + dz * .3), (cx + dx, y - 1, cz + dz))
        x = cx + dx
        a, b, w = p.color('#f68394'), p.color('#ffb4bd'), p.color('#ffffff')
        p.box(x - s, y - 1.4, cz + dz - s, x + s, y + .4, cz + dz + s, a, b, a, a, a, a)
        p.box(x - s * .7, y + .4, cz + dz - s * .7, x + s * .7, y + 1.6, cz + dz + s * .7, b, w, b, b, b)
    return p


@prop
def shop_vase_green():
    p = Prop('shop_vase_green', 1, 2)
    cx, cz = 12.2, 20.4
    vase(p, cx, cz)
    for (dx, dz, y), c in zip(((-3.6, .4, 20), (-1.2, -.8, 21.5), (1.4, .6, 19.5), (3.4, -.2, 17), (.2, 1.4, 17)),
                              ('#62a462', '#4a8b4a', '#83c583', '#629c62', '#31623a')):
        p.tube([(cx + dx * .2, 7.5, cz + dz * .3), (cx + dx * .55, (7.5 + y) / 2, cz + dz * .7), (cx + dx * .9, y - 1.5, cz + dz),
                (cx + dx * 1.15, y, cz + dz)], .8, p.color(c), 6, p.color(c))
    return p


# --- the Oceanic Museum ---------------------------------------------------------------------------------------------------------------
@prop
def museum_round_case():
    """The museum's round cases: a cylinder, as wide at its foot as above. Brennan: "pillar needs to be a cylinder and not wider on the
    bottom"."""
    p = Prop('museum_round_case', 1, 2)
    line, white = p.color('#293a5a'), p.color('#ffffff')
    glass = p.add(paint('\n'.join(['bbacwwacaccaccbb'] * 3 + ['bbacwwacwccaccbb'] * 9), a='#acc5ff', b='#6a83e6', c='#8bacf6', w='#ffffff'))
    gold = p.add(paint('\n'.join(['llllnnnnnnmmmmmm'] * 5 + ['kkkkkkkkkkkkkkkk']), l='#eee6b4', n='#dec57b', m='#cd9c41', k='#293a5a'))
    ring = p.add(paint('\n'.join(['llllnnnnnnmmmmmm'] * 3), l='#eee6b4', n='#dec57b', m='#cd9c41'))
    cx, cz, r = 8, 23, 7.3
    p.lathe(cx, cz, [(r, 5.4, 0), (r, 0, 1)], gold, 20)
    p.lathe(cx, cz, [(r, 6.2, 0), (r, 5.4, 1)], white, 20)
    p.lathe(cx, cz, [(r - .1, 18.4, 0), (r - .1, 6.2, 1)], glass, 20)
    p.lathe(cx, cz, [(r, 19, 0), (r, 18.4, 1)], line, 20)
    lid = Image.new('RGBA', (16, 16), rgb('#fffff6') + (255,))
    for y in range(16):
        for x in range(16):
            if (x - 7.5) ** 2 + (y - 7.5) ** 2 > 44:
                lid.putpixel((x, y), rgb('#dec57b') + (255,))
    p.lathe(cx, cz, [(r, 22, 0), (r, 19, 1)], ring, 20, p.add(lid))
    return p


@prop
def museum_glass_case():
    """The museum's square cases, with a back and nothing of them on the floor. Brennan: "backs of display is stil on the ground"."""
    p = Prop('museum_glass_case', 1, 2)
    art = Art('SlateportCity_OceanicMuseum_1F')
    line = '#293a5a'
    lid, pane, base = art.cut(240, 54, 254, 63), art.cut(240, 63, 254, 71), art.cut(240, 72, 254, 79)

    def framed(im, w, h):
        im = im.resize((w - 2, h - 2), 0)
        out = flat(w, h, line)
        out.paste(im, (1, 1))
        return p.add(out)
    front = Image.new('RGBA', (15, 17), rgb(line) + (255,))
    front.paste(pane.resize((13, 8), 0), (1, 1))
    front.paste(base.resize((13, 6), 0), (1, 10))
    side = Image.new('RGBA', (11, 17), rgb(line) + (255,))
    side.paste(mix(pane.resize((9, 8), 0), '#6a83e6', .25), (1, 1))
    side.paste(mix(base.resize((9, 6), 0), '#4a5a9c', .3), (1, 10))
    s = p.add(side)
    p.box(.6, 0, 20.4, 15.4, 17, 31.4, p.add(front), framed(lid, 15, 11), s, s, s)
    return p


@prop
def museum_desk():
    """The museum's reception desks: one height all round. Brennan: "desk looks to raised in some spots"."""
    p = Prop('museum_desk', 4, 4)
    X, Y, H = 80, 80, 7
    d = Art('SlateportCity_OceanicMuseum_1F').cut(X, Y, X + 64, Y + 64)
    cream, beige, line = '#fff6de', '#dec57b', '#293a5a'
    im = flat(64, 48, cream)
    for y in range(12, 28):                                      # the papers on it
        for x in range(64):
            c = d.getpixel((x, y))[:3]
            if y < 24 and c[2] > 240 and c[0] < 250:
                im.putpixel((x, y - 12), c + (255,))
    t = p.add(im)
    band = p.add(paint('\n'.join(['a' * 8] * 2 + ['b' * 8] * 2 + ['c' * 8] * 2 + ['l' * 8]), a='#fff6de', b=beige, c='#cd9c41', l=line))
    # in plan, from the room's side: the bar and its two arms, their ends round
    z0, z1, ze = 20.5, 31.5, 63.4                                # (its back, the bar's front, the arms' ends)
    bar = [(5, z0), (59, z0), (63.5, z0 + 5), (63.5, z1), (.5, z1), (.5, z0 + 5)]
    arm = lambda a, b: [(a, z1), (b, z1), (b, ze - 5), (b - 2.4, ze - 1.4), (b - 5.4, ze), (a + 5.4, ze), (a + 2.4, ze - 1.4), (a, ze - 5)]
    faces = []

    def lid(poly):
        f = lambda q: t.at(q[0] / 64, min(max((q[1] - z0) / 48, 0), 1))
        for i in range(1, len(poly) - 1):
            k = (poly[0], poly[i], poly[i + 1])
            p.tri(*[(x, H, z) for x, z in k], uv=[f(q) for q in k])

    def rim(poly, skip):
        n = len(poly)
        for i in range(n):
            if i in skip:
                continue
            a, b = poly[(i + 1) % n], poly[i]
            p.quad((a[0], H, a[1]), (b[0], H, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1]), band)
    lid(bar)
    rim(bar, (3,))
    p.quad((16, H, z1), (48, H, z1), (48, 0, z1), (16, 0, z1), band)
    for a, b in ((.5, 16), (48, 63.5)):
        q = arm(a, b)
        lid(q)
        rim(q, (0,))
    # its edge, a dark line round the top
    c = p.color(line)

    def edge(a, b):
        import math
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dz)
        ox, oz = -dz / n * .8, dx / n * .8                       # inwards
        p.quad((a[0], H + .05, a[1]), (b[0], H + .05, b[1]), (b[0] + ox, H + .05, b[1] + oz), (a[0] + ox, H + .05, a[1] + oz), c)
    w, e = arm(.5, 16), arm(48, 63.5)
    way = [(.5, z0 + 5), (5, z0), (59, z0), (63.5, z0 + 5)] + e[2:] + [(48, z1), (16, z1)] + w[2:] + [(.5, z0 + 5)]
    for a, b in zip(way, way[1:]):
        edge(a, b)
    return p


@prop
def museum_wall():
    """What stands on the museum's back wall: the long glass case, the archway with stairs, the round window. Brennan: "should be 3D", "still needs
    fixed"."""
    p = Prop('museum_wall', 20, 3)
    art = Art('SlateportCity_OceanicMuseum_1F')
    line, Z = '#293a5a', 32
    im = Image.new('RGBA', (320, 33))
    plain = tiles(art.sets, '204;20C')
    for x in range(20):
        im.paste(plain, (16 * x, 0))
    im.paste(im.crop((0, 31, 320, 32)), (0, 32))
    wall(p, im, 0, -1, Z, [(92, 3, 114, 33)])
    n = p.color(line)

    def plate(x0, y0, x1, y1, out, z=Z, side='#8b94c5'):
        """a piece of the drawing standing out of the wall as a plate"""
        r, s = p.add(art.cut(x0, y0, x1, y1)), p.color(side)
        p.box(x0, 32 - y1, z, x1, 32 - y0, z + out, r, s, s, s, None, s)
    # the long case: its foot, its glass with the drawn shells, its lid
    x0, x1, D, G, H = 32, 64, 7, 8, 20
    base = art.cut(x0, 24, x1, 32)
    p.quad((x0, G, Z + D), (x1, G, Z + D), (x1, 0, Z + D), (x0, 0, Z + D), p.add(base))
    pane = art.cut(x0, 12, x1, 24)
    p.quad((x0, H, Z + D), (x1, H, Z + D), (x1, G, Z + D), (x0, G, Z + D), p.add(pane))
    s = flat(D, H, line)
    for y in range(H):
        for x in range(D):
            if 0 < x < D - 1 and y not in (0, H - G - 1, H - 1):
                s.putpixel((x, y), rgb('#acc5f6' if y < H - G else '#cdb462') + (255,))
    s = p.add(s)
    p.quad((x0, H, Z), (x0, H, Z + D), (x0, 0, Z + D), (x0, 0, Z), s)
    p.quad((x1, H, Z + D), (x1, H, Z), (x1, 0, Z), (x1, 0, Z + D), s)
    lid = flat(x1 - x0, D, '#d5e6ff')
    for x in range(lid.width):
        lid.putpixel((x, D - 1), rgb(line) + (255,))
        if x % 9 in (2, 3):
            for y in range(D - 1):
                lid.putpixel((min(x + y, lid.width - 1), y), (255, 255, 255, 255))
    p.quad((x0, H, Z), (x1, H, Z), (x1, H, Z + D), (x0, H, Z + D), p.add(lid))
    plate(36, 4, 61, 11, 1.4)                                     # its sign, and the small one beside it
    plate(65, 11, 78, 20, 1.2)
    # the archway: its stone frame round the opening, stairs going up behind
    grey, dark, pale = p.color('#a4a4a4'), p.color('#83838b'), p.color('#cdcdcd')
    a, b, t = 92, 114, 29
    for u in (a - 4, b):
        p.box(u, 0, Z, u + 4, t - 3, Z + 2, grey, None, dark, dark)
    p.quad((a - 4, t - 3, Z + 2), (a, t - 3, Z + 2), (a, t - 3.1, Z + 2), (a - 4, t - 3.1, Z + 2), grey)
    outer = [(a - 4, t - 3), (a - 1, t + 2), (a + 2, t + 3), (b - 2, t + 3), (b + 1, t + 2), (b + 4, t - 3)]
    inner = [(a, t - 4), (a + 1.4, t - 1.6), (a + 4, t), (b - 4, t), (b - 1.4, t - 1.6), (b, t - 4)]
    for (o0, o1), (i0, i1) in zip(zip(outer, outer[1:]), zip(inner, inner[1:])):
        p.quad((o0[0], o0[1], Z + 2), (o1[0], o1[1], Z + 2), (i1[0], i1[1], Z + 2), (i0[0], i0[1], Z + 2), grey)
        p.quad((o0[0], o0[1], Z), (o1[0], o1[1], Z), (o1[0], o1[1], Z + 2), (o0[0], o0[1], Z + 2), pale)
        p.quad((i0[0], i0[1], Z + 2), (i1[0], i1[1], Z + 2), (i1[0], i1[1], Z - .1), (i0[0], i0[1], Z - .1), dark)
    for q in ([(a, t - 4), (a, t + .2), (a + 4, t), (a + 1.4, t - 1.6)], [(b, t + .2), (b, t - 4), (b - 1.4, t - 1.6), (b - 4, t)]):
        p.quad(*[(x, y, Z + .1) for x, y in q], grey)            # (the wall's hole is square: its corners)
    tread, riser = flat(22, 4, '#cdcdcd'), flat(22, 4, '#8b8b8b')
    for x in range(22):
        tread.putpixel((x, 3), rgb('#e6e6e6') + (255,))
        riser.putpixel((x, 0), rgb('#6a6a73') + (255,))
    flight(p, a, b, Z, t, tread, riser, '#3f5270', '#1d2b45', n=4, rise=4, run=3.8, fade=(0, .14, .4, .72))
    # the round window in its grating, the plates over and under it
    plate(259, 8, 285, 24, 1.2)
    plate(264, 1, 280, 6, 1.4)
    plate(264, 24, 280, 29, 1.4)
    ring = art.cut(265, 9, 279, 23)
    import math
    cx, cy, r0, r1 = 272, 16, 8, 6.4
    q = p.add(ring)
    f = lambda x, y: q.at((x - 265) / 14, (32 - y - 9) / 14)
    pts = [(math.sin(2 * math.pi * k / 16), math.cos(2 * math.pi * k / 16)) for k in range(17)]
    for (s0, c0), (s1, c1) in zip(pts, pts[1:]):
        A, B = (cx + r1 * s0, cy + r1 * c0), (cx + r1 * s1, cy + r1 * c1)
        o0, o1 = (cx + r0 * s0, cy + r0 * c0), (cx + r0 * s1, cy + r0 * c1)
        p.tri((cx, cy, Z + 3.2), (A[0], A[1], Z + 2.4), (B[0], B[1], Z + 2.4), [f(cx, cy), f(*A), f(*B)])      # the glass, bulging
        p.quad((o0[0], o0[1], Z + 2.6), (o1[0], o1[1], Z + 2.6), (B[0], B[1], Z + 2.6), (A[0], A[1], Z + 2.6), n)
        p.quad((o0[0], o0[1], Z + 1), (o1[0], o1[1], Z + 1), (o1[0], o1[1], Z + 2.6), (o0[0], o0[1], Z + 2.6), n)
    return p


# --- Trainer Hill ---------------------------------------------------------------------------------------------------------------------
@prop
def hill_lobby():
    """Trainer Hill's lobby: its walls in one piece, as high as the corridor's (their upper half stood back from the lower, a low block), the
    lift, the counters' whole tops, the gate in the counter. Brennan: "back wall height is wrong", "whole top of the wall is not aligned
    correctly", "door needs to be 3D", "top of desk is on the floor"."""
    p = Prop('hill_lobby', 19, 4)                                # (its side walls go on south of its squares: those are the map's own floor)
    art = Art('TrainerHill_Entrance')
    Y = 112                                                      # the map's row its first cell begins at
    plain = tiles(art.sets, '321;329')
    line = p.color(LINE)

    def upright(x0, x1, repaint, holes=()):
        im = art.cut(x0, Y, x1, Y + 33)
        for c in repaint:
            im.paste(plain, (16 * c - x0, 0))
        im.paste(plain.crop((0, 31, 16, 32)).resize((x1 - x0, 1)), (0, 32))
        wall(p, im, x0, -1, 32, holes)
    upright(0, 112, (1, 2, 3, 6))
    upright(192, 304, (12, 13, 14, 15), [(266 - 192, 12, 294 - 192, 33)])
    s = p.add(plain)
    for z in range(32, 160, 16):                                 # the side walls, and the corridor's down to the lobby's
        p.quad((0, 32, z + 16), (0, 32, z), (0, 0, z), (0, 0, z + 16), s)
        p.quad((304, 32, z), (304, 32, z + 16), (304, 0, z + 16), (304, 0, z), s)
    for z in (0, 16):
        p.quad((112, 32, z + 16), (112, 32, z), (112, 0, z), (112, 0, z + 16), s)
        p.quad((192, 32, z), (192, 32, z + 16), (192, 0, z + 16), (192, 0, z), s)
    # the lift: its doors set back, a housing over them
    x0, x1, Z, D = 266, 294, 32, 4
    p.quad((x0, 20, Z - D), (x1, 20, Z - D), (x1, 0, Z - D), (x0, 0, Z - D), p.add(art.cut(x0, 124, x1, 144)))
    d = p.color('#4a83c5')
    p.quad((x0, 20, Z), (x0, 20, Z - D), (x0, 0, Z - D), (x0, 0, Z), d)
    p.quad((x1, 20, Z - D), (x1, 20, Z), (x1, 0, Z), (x1, 0, Z - D), d)
    p.quad((x0, .5, Z - D), (x1, .5, Z - D), (x1, .5, Z), (x0, .5, Z), p.color('#7b7b7b'))
    g, w, k = p.color('#9c9c94'), p.color('#ffffff'), p.color('#73737b')
    p.box(264, 20, Z, 295, 27.6, Z + 4, p.add(art.cut(264, 117, 295, 124)), w, g, g, None, k)
    for a in (264, 294):
        p.box(a, 0, Z, a + 1.6, 20, Z + 1.4, line, None, line, line)
    # the counters along the hall: their tops as deep as they are drawn
    for a, b, l, r in ((64, 96, 0, 0), (192, 240, 0, 0), (256, 272, 0, 1), (288, 304, 1, 0)):
        t, f = p.add(art.cut(a, 156, b, 164)), p.add(art.cut(a, 164, b, 177))
        p.quad((a, 12.02, 168 - Y), (b, 12.02, 168 - Y), (b, 12.02, 176 - Y), (a, 12.02, 176 - Y), t)
        p.quad((a, 12, 176.02 - Y), (b, 12, 176.02 - Y), (b, -1, 176.02 - Y), (a, -1, 176.02 - Y), f)
        c, e = p.color('#527b73'), p.color('#a4a494')
        p.quad((b, 12, 168 - Y), (a, 12, 168 - Y), (a, 0, 168 - Y), (b, 0, 168 - Y), c)
        for on, x, east in ((l, a, 0), (r, b, 1)):
            if on:
                q = [(x, 12, 176 - Y), (x, 12, 168 - Y), (x, 0, 168 - Y), (x, 0, 176 - Y)]
                p.quad(*(q if east else [q[1], q[0], q[3], q[2]]), e)
    # the west end of the counter behind the PC: the white sheet's end lies on it, no PC drawn on it (hill_pc stands before it)
    end = art.cut(0, 132, 16, 164)
    for y in range(20, 32):
        end.paste(end.crop((0, 19, 16, 20)), (0, y))
    p.quad((0, 12.02, 144 - Y), (16, 12.02, 144 - Y), (16, 12.02, 176 - Y), (0, 12.02, 176 - Y), p.add(end))
    p.quad((0, 12, 176.02 - Y), (16, 12, 176.02 - Y), (16, -1, 176.02 - Y), (0, -1, 176.02 - Y), p.add(art.cut(24, 164, 40, 177)))
    # the gate between two of them: a flap hung on a post
    x0, x1, z0, z1 = 272.4, 287.6, 170 - Y, 173 - Y
    f = art.cut(272, 162, 286, 172)
    p.box(x0 + .6, 1, z0, x1 - .8, 11, z1, p.add(f), w, k, k, p.add(f))
    for a in (x0 - .2, x1 - 1):
        p.box(a, 0, z0 - .4, a + 1.2, 11.6, z1 + .4, line, k, line, line, line)
    return p


@prop
def hill_pc():
    """The PC at the counter's end, whole and upright. Brennan: "pc bottom is on the floor"."""
    p = Prop('hill_pc', 1, 1)
    art = Art('TrainerHill_Entrance')
    front, lid = art.cut(0, 160, 16, 184), art.cut(0, 152, 16, 160)
    line = rgb('#62627b')
    for x in range(16):
        for y in range(24):
            if y > 20 and x in (0, 15) or y == 23 and x in (1, 14):   # (the floor beside its foot)
                front.putpixel((x, y), line + (255,))
    f = p.add(front)
    grey = lid.getpixel((8, 5))[:3]
    top = flat(16, 8, grey)
    for x in range(16):
        for y in range(8):
            c = lid.getpixel((x, y))[:3]
            inset = max(0, 3 - y)
            if x < inset or x > 15 - inset:
                top.putpixel((x, y), (0, 0, 0, 0))
            elif x == inset or x == 15 - inset or y == 0:
                top.putpixel((x, y), line + (255,))
            else:
                top.putpixel((x, y), c + (255,))
    side = flat(5, 24, '#a4a4b4')
    for y in range(24):
        for x in range(5):
            if x in (0, 4) or y in (0, 15, 20, 23):
                side.putpixel((x, y), line + (255,))
    s, d = p.add(side), p.color('#7b7b8b')
    t = p.add(top)
    p.quad((0, 24, 0), (16, 24, 0), (16, 24, 8), (0, 24, 8), t)
    p.quad((0, 24, 8), (16, 24, 8), (16, 0, 8), (0, 0, 8), f)
    p.quad((0, 24, 3), (0, 24, 8), (0, 0, 8), (0, 0, 3), s)
    p.quad((16, 24, 8), (16, 24, 3), (16, 0, 3), (16, 0, 8), s)
    p.quad((3, 24, 0), (0, 24, 3), (0, 0, 3), (3, 0, 0), d)
    p.quad((16, 24, 3), (13, 24, 0), (13, 0, 0), (16, 0, 3), d)
    p.quad((13, 24, 0), (3, 24, 0), (3, 0, 0), (13, 0, 0), d)
    return p


# --- the Slateport Fan Club -----------------------------------------------------------------------------------------------------------
GREEN = dict(l='#bde694', m='#83cd73', d='#628362', o='#31415a', k='#4a6a52')


def cushion(p, w, h, c, seam, n=0):
    im = flat(w, h, c)
    for x in range(w):
        for y in range(h):
            if n and x % n == n - 1 or y == h - 1:
                im.putpixel((x, y), rgb(seam) + (255,))
    return p.add(im)


def couch(p, x0, x1, z0, z1, pal, seats, backs):
    """a sofa looking south; pal: l light, m middle, d dark, k its sides, o its feet"""
    c = {k: p.color(v) for k, v in pal.items()}
    soft = p.color(mix(pal['l'], '#ffffff', .1))
    w = x1 - x0 - 10
    pad = lambda h, a, b, n: cushion(p, int(w), h, pal[a], pal[b], n)
    p.box(x0 + 5, 0, z0 + 5, x1 - 5, 3, z1 - .6, c['d'], None, None, None)                      # its body
    p.box(x0 + 5, 3, z0 + 5, x1 - 5, 5.6, z1, pad(3, 'm', 'd', seats), pad(9, 'l', 'm', seats), None, None)    # the seat
    p.box(x0, 0, z0, x1, 11, z0 + 4.4, c['d'], None, c['k'], c['k'], c['k'])                    # the back, padded
    p.box(x0 + 5, 5.6, z0 + 4.4, x1 - 5, 11, z0 + 5.6, pad(6, 'm', 'd', backs), c['m'], None, None)
    p.box(x0 + .3, 11, z0, x1 - .3, 12.6, z0 + 5, c['m'], soft, c['m'], c['m'], c['d'])
    for a in (x0, x1 - 5):                                       # the arms
        p.box(a, 0, z0 + 4.4, a + 5, 7, z1 + .3, c['d'], None, c['k'], c['k'])
        p.box(a - .1, 7, z0 + 4.4, a + 5.1, 8.6, z1 + .4, c['m'], soft, c['m'], c['m'])
    for a in (x0 + 1, x1 - 4):
        for z in (z0 + 1, z1 - 3):
            p.box(a, 0, z, a + 3, .6, z + 2.4, c['o'], None, c['o'], c['o'])
    return p


def armchair(name, west, pal=GREEN, h=2, z0=8, z1=31.5):
    """one of the two armchairs at its sides, its back to the west or to the east"""
    p = Prop(name, 1, h)
    c = {k: p.color(v) for k, v in pal.items()}
    soft = p.color(mix(pal['l'], '#ffffff', .1))
    # as if its back were in the west: x from the back to the front, z from arm to arm
    x0, x1 = .6, 15.4
    p.box(x0 + 5, 0, z0 + 5, x1 - .4, 3, z1 - 5, None, None, None, c['d'])
    p.box(x0 + 5, 3, z0 + 5, x1, 5.6, z1 - 5, None, cushion(p, 10, 14, pal['l'], pal['m']), None, c['m'])
    p.box(x0, 0, z0, x0 + 4.4, 11, z1, c['d'], None, c['k'], c['d'], c['k'])
    p.box(x0 + 4.4, 5.6, z0 + 5, x0 + 5.6, 11, z1 - 5, None, c['m'], None, c['m'])
    p.box(x0, 11, z0 + .3, x0 + 5, 12.6, z1 - .3, c['m'], soft, c['d'], c['m'], c['m'])
    for a in (z0, z1 - 5):
        p.box(x0 + 4.4, 0, a, x1 - .2, 7, a + 5, c['d'], None, None, c['d'], c['k'])
        p.box(x0 + 4.4, 7, a - .1, x1 - .1, 8.6, a + 5.1, c['m'], soft, None, c['m'], c['m'])
    return p if west else p.moved(mirror=True, about=(8, 8 * h))


@prop
def fan_sofa():
    """The Fan Club's long green sofa. Brennan: "couches need to be 3D"."""
    return couch(Prop('fan_sofa', 4, 2), .5, 63.5, 18.5, 32.5, GREEN, 8, 13)


@prop
def fan_chair_west():
    return armchair('fan_chair_west', True)


@prop
def fan_chair_east():
    return armchair('fan_chair_east', False)


@prop
def fan_pillar():
    """The two pillars of the Fan Club's back wall, standing out of it. Brennan: "back wall pillars need to be 3D"."""
    p = Prop('fan_pillar', 1, 3)
    d = Art('SlateportCity_PokemonFanClub').cut(33, 12, 47, 44)
    f = p.add(d)
    side = Image.new('RGBA', (8, 32))
    for y in range(32):
        for x in range(8):
            side.putpixel((x, y), d.getpixel((1 + x % 6, y)))
    line = rgb(LINE)
    for y in range(32):
        side.putpixel((0, y), line + (255,))
        side.putpixel((7, y), line + (255,))
    s = p.add(side)
    top = flat(14, 8, d.getpixel((7, 0)))
    for y in range(8):
        for x in (0, 13):
            top.putpixel((x, y), line + (255,))
    p.box(1, 0, 40, 15, 32, 48, f, p.add(top), s, s)
    return p


# --- the Battle Palace's battle room ----------------------------------------------------------------------------------------------------
PALACE = ('general', 'battle_palace')


@prop
def palace_hall():
    """The Battle Palace's battle room: its back wall two squares high with the drawn floor before it, lamps, columns on their pedestals, the
    door in its gold frame; the side walls. Brennan: "all of this area should be 3D, the back wall looks flat upright"."""
    p = Prop('palace_hall', 15, 3)                               # (its side walls reach past its squares: the pool's are the map's own)
    art = Art('BattleFrontier_BattlePalaceBattleRoom')
    Z = 32
    im = art.cut(0, 0, 240, 32)
    bare = art.cut(50, 0, 51, 32)
    for x0 in (32, 80, 128, 176):                                # the wall behind the columns, as beside them
        im.paste(bare.resize((16, 32), 0), (x0, 0))
    im.paste(bare.resize((8, 32), 0), (192, 0))
    door = art.cut(200, 0, 232, 32)
    im.paste(bare.resize((40, 32), 0), (200, 0))
    foot = Image.new('RGBA', (240, 33))
    foot.paste(im, (0, 0))
    foot.paste(im.crop((0, 31, 240, 32)), (0, 32))
    wall(p, foot, 0, -1, Z, [(206, 8, 226, 33)])
    gold, bright, deep = '#cdb429', '#ffde83', '#94731a'
    g, b, k = p.color(gold), p.color(bright), p.color(deep)
    # the mouldings: two bands and the gilded foot, standing out of the wall as drawn; the lamps' light goes over them
    for y0, y1, out in ((16, 20, .9), (20, 24, .9), (27, 32, 1.6)):
        for a, e in ((0, 112), (112, 200)):
            r = p.add(im.crop((a, y0, e, y1)))
            c = p.add(mix(im.crop((a, y0, e, y0 + 1)), '#ffffff', .15))
            p.box(a, 32 - y1, Z, e, 32 - y0, Z + out, r, c, None, None, None, k)
        r = p.add(im.crop((232, y0, 240, y1)))
        p.box(232, 32 - y1, Z, 240, 32 - y0, Z + out, r, p.color(bright), None, None, None, k)
    # the lamps over each bay
    for x in (9, 57, 105, 153):
        lamp = art.cut(x, 0, x + 14, 8)
        s = p.add(mix(lamp.crop((0, 0, 5, 8)), '#94731a', .25))
        p.box(x, 24, Z, x + 14, 32, Z + 5, p.add(lamp), p.color('#ffffff'), s, s, None, p.color('#fff6d5'))
    # the columns: fluted, on a gilded ring, on a block of stone
    flute = art.cut(35, 0, 45, 27)
    shaft = Image.new('RGBA', (40, 27))
    for i in range(4):
        shaft.paste(flute, (10 * i, 0))
    fl = p.add(shaft)
    ring = p.add(paint('hhhhhhhh\ngggggggg\ndddddddd', h=bright, g=gold, d=deep))
    stone = art.cut(33, 36, 47, 48)
    st, side = p.add(stone), p.add(mix(stone.crop((0, 0, 12, 12)), '#31314a', .2))
    top = flat(16, 14, '#a4a4b4')
    for i in range(16):
        for q in ((i, 0), (i, 13)):
            top.putpixel(q, rgb('#dedee6') + (255,))
    for j in range(14):
        for q in ((0, j), (15, j)):
            top.putpixel(q, rgb('#dedee6') + (255,))
    tp = p.add(top)
    for x in (32, 80, 128, 176):
        p.box(x + .3, 0, Z + 1.8, x + 15.7, 12, Z + 15.6, st, tp, side, side, side)
        cx, cz = x + 8, Z + 8.6
        p.lathe(cx, cz, [(6.6, 14.6, 0), (6.6, 12, 1)], ring, 16, p.color(bright), project=False)
        p.lathe(cx, cz, [(5.2, 15.8, 0), (5.8, 14.6, 1)], ring, 16, project=False)
        p.lathe(cx, cz, [(4.9, 36, 0), (4.9, 15.8, 1)], fl, 16, p.color('#83311a'), project=False)
        p.lathe(cx, cz, [(6, 37.6, 0), (6, 35.6, .6), (4.9, 34.4, 1)], ring, 16, p.color(bright), project=False)
    # the door: the drawn frame as a plate round the opening, darkness behind
    f = door
    r = p.add(f)
    zf = Z + 2.6
    for a, t, e, u in ((0, 0, 32, 8), (0, 8, 6, 32), (26, 8, 32, 32)):
        q = r.part(a / 32, t / 32, e / 32, u / 32)
        p.quad((200 + a, 32 - t, zf), (200 + e, 32 - t, zf), (200 + e, 32 - u, zf), (200 + a, 32 - u, zf), q)
    p.quad((200, 24, Z), (200, 24, zf), (200, 0, zf), (200, 0, Z), k)
    p.quad((232, 24, zf), (232, 24, Z), (232, 0, Z), (232, 0, zf), k)
    d1, d2 = p.color('#a43918'), p.color('#40303f')
    p.quad((206, 24, zf), (206, 24, Z - 7), (206, 0, Z - 7), (206, 0, zf), d1)
    p.quad((226, 24, Z - 7), (226, 24, zf), (226, 0, zf), (226, 0, Z - 7), d1)
    p.quad((206, 24, Z - 7), (226, 24, Z - 7), (226, 0, Z - 7), (206, 0, Z - 7), d2)
    p.quad((206, .5, Z - 7), (226, .5, Z - 7), (226, .5, Z), (206, .5, Z), d2)
    # the side walls: the same wall going south, a lamp's light every three squares, pilasters between
    lit = art.cut(48, 0, 80, 32)
    a, e = p.add(lit), p.add(bare.resize((16, 32), 0))
    for i, z in enumerate(range(Z, 160, 16)):
        if i % 3 == 2 or z + 32 > 160 and i % 3 == 0:
            q = e
        else:
            q = a.part(0, 0, .5, 1) if i % 3 == 0 else a.part(.5, 0, 1, 1)
        p.quad((0, 32, z + 16), (0, 32, z), (0, 0, z), (0, 0, z + 16), q.flip())
        p.quad((240, 32, z), (240, 32, z + 16), (240, 0, z + 16), (240, 0, z), q)
    # where the water comes up to them it lies 8 px lower: the bank goes on under the wall
    bank = art.cut(0, 48, 16, 56)
    b = p.add(bank)
    p.quad((0, 0, 64), (0, 0, 40), (0, -8, 40), (0, -8, 56), b)
    p.quad((240, 0, 136), (240, 0, 160), (240, -8, 152), (240, -8, 136), b)
    return p


# --- Devon 3F: Mr. Stone's room -------------------------------------------------------------------------------------------------------
SLATE = dict(l='#6a7198', m='#5a5e7c', d='#414a6a', k='#31364f', o='#23233a')


@prop
def devon_sofa():
    return couch(Prop('devon_sofa', 3, 1), .6, 47.4, .6, 14.6, SLATE, 12, 12)


@prop
def devon_chair_west():
    return armchair('devon_chair_west', True, SLATE, 3, 17, 40)


@prop
def devon_chair_east():
    return armchair('devon_chair_east', False, SLATE, 3, 17, 40)


def stone_table(name, x0, w):
    """one of the white tables, 10 px high: its board, the scalloped cloth under it, four white legs"""
    p = Prop(name, w, 5)
    art = Art('RustboroCity_DevonCorp_3F')
    W, Z0, Z1, H = 16 * w, 23, 72, 10
    f = p.add(art.cut(x0, 110, x0 + W, 114))
    side = p.add(mix(art.cut(x0 + 20, 110, x0 + 21, 114).resize((8, 4), 0), '#52526a', .12))
    board = art.cut(x0, 61, x0 + W, 110)
    for x in (0, W - 1):
        board.putpixel((x, 0), rgb('#52526a') + (255,))
    p.box(0, H - 4, Z0, W, H, Z1, f, p.add(board), side, side, side, p.color('#52526a'))
    frill = art.cut(120, 114, 128, 117)                          # one wave of the cloth, clear where the floor looks through
    for y in range(3):
        for x in range(8):
            r, g, b, a = frill.getpixel((x, y))
            if r - g > 40 and abs(g - b) < 25:
                frill.putpixel((x, y), (0, 0, 0, 0))
    long = Image.new('RGBA', (W - 10, 3))
    deep = Image.new('RGBA', (Z1 - Z0 - 10, 3))
    for im in (long, deep):
        for x in range(0, im.width, 8):
            im.paste(frill, (x, 0))
    a, b = p.add(long), p.add(deep)
    n, z = .8, Z1 - .8
    p.quad((5, H - 4, z), (W - 5, H - 4, z), (W - 5, H - 7, z), (5, H - 7, z), a)
    p.quad((W - 5, H - 4, Z0 + n), (5, H - 4, Z0 + n), (5, H - 7, Z0 + n), (W - 5, H - 7, Z0 + n), a)
    p.quad((n, H - 4, Z0 + 5), (n, H - 4, Z1 - 5), (n, H - 7, Z1 - 5), (n, H - 7, Z0 + 5), b)
    p.quad((W - n, H - 4, Z1 - 5), (W - n, H - 4, Z0 + 5), (W - n, H - 7, Z0 + 5), (W - n, H - 7, Z1 - 5), b)
    leg, shade, foot = p.color('#ffffff'), p.color('#cdc5cd'), p.color('#a4a4b4')
    for x, out in ((1, -.6), (W - 5, .6)):
        for zz, back in ((Z0 + 1, -.6), (Z1 - 5, .6)):
            p.box(x, 1.6, zz, x + 4, H - 4, zz + 4, leg, None, shade, shade, shade)
            p.box(x + out, 0, zz + back, x + 4 + out, 1.6, zz + 4 + back, leg, foot, shade, shade, shade)
    return p


@prop
def devon_table():
    return stone_table('devon_table', 112, 5)


@prop
def devon_table_small():
    return stone_table('devon_table_small', 240, 2)


# --- the Trick House ------------------------------------------------------------------------------------------------------------------
@prop
def trick_walls():
    """The first puzzle's low walls, in one piece: 12 px high, their cream tops as deep as they are drawn. The top of a wall is drawn over the
    square north of it (21A to 21D are floor with a wall's top on their last rows): laid on the floor there it stood out behind every wall.
    Brennan: "looks like the tops of all the walls in this area are not lined up properly and show onto the floor above it"."""
    art = Art('Route110_TrickHousePuzzle1')
    W, Hh, H = art.w, len(art.ids) // art.w, 12
    p = Prop('trick_walls', W, Hh)
    FRONT = {0x223, 0x224, 0x225, 0x230, 0x22A}                  # a wall's front in the square's lower part
    ON = {0x22B, 0x221, 0x222, 0x22C, 0x228}                     # it goes on south
    UP = {0x21A, 0x21B, 0x21C, 0x21D, 0x232, 0x233, 0x234}       # the square north of it has the first 5 rows of its top
    at = lambda x, y: art.ids[y * W + x] if 0 <= x < W and 0 <= y < Hh else 0
    made = {}

    def pic(im):
        k = im.tobytes()
        if k not in made:
            made[k] = p.add(im)
        return made[k]
    span = {}                                                    # column -> [north, south) of the wall there
    for x in range(W):
        for y in range(Hh):
            m = at(x, y)
            if m in FRONT or m in ON:
                a = 16 * y - (5 if at(x, y - 1) in UP else 0)
                b = 16 * y + (16 if m in ON else 4)
                top = art.cut(16 * x, a, 16 * x + 16, b)
                for i in range(16):                              # (its north edge: the floor at its rounded corners; two walls end under a bush, undrawn)
                    r, g, u = top.getpixel((i, 0))[:3]
                    if at(x, y - 1) not in ON and (g > r or at(x, y - 1) not in UP):
                        top.putpixel((i, 0), rgb(LINE) + (255,))
                p.quad((16 * x, H, a + H), (16 * x + 16, H, a + H), (16 * x + 16, H, b + H), (16 * x, H, b + H), pic(top))
                span.setdefault(x, []).append((a + H, b + H))
            if m in FRONT:
                z = 16 * y + 16
                p.quad((16 * x, H, z), (16 * x + 16, H, z), (16 * x + 16, 0, z), (16 * x, 0, z), pic(art.cut(16 * x, z - H, 16 * x + 16, z)))
    plank = art.cut(3 * 16, 6 * 16 + 4, 4 * 16, 7 * 16)          # the sides: the same planks
    lone = lambda x: [(max(a, c), min(b, d)) for a, b in span.get(x, []) for c, d in [(0, 16 * Hh)]]

    def less(q, others):
        out = [q]
        for c, d in others:
            out = [r for a, b in out for r in ((a, min(b, c)), (max(a, d), b)) if r[1] > r[0]]
        return out
    for x in range(W):
        for side, n in ((0, x - 1), (16, x + 1)):
            for q in lone(x):
                for a, b in less(q, lone(n) if 0 <= n < W else [(0, 16 * Hh)]):
                    X = 16 * x + side
                    for c in range(a, b, 16):
                        d = min(c + 16, b)
                        t = pic(plank.crop((0, 0, d - c, H)))
                        if side:
                            p.quad((X, H, d), (X, H, c), (X, 0, c), (X, 0, d), t)
                        else:
                            p.quad((X, H, c), (X, H, d), (X, 0, d), (X, 0, c), t)
    return p


def trick_floors():
    """the plain floor under the first puzzle's walls and where a wall's top was drawn on it: {"x,y": metatile}"""
    art = Art('Route110_TrickHousePuzzle1')
    out = {}
    for i, m in enumerate(art.ids):
        if m in (0x21B, 0x21C, 0x21D) or 0x221 <= m <= 0x230 and m not in (0x226, 0x227, 0x229, 0x22D, 0x22E, 0x22F):
            out['%d,%d' % (i % art.w, i // art.w)] = '208'
        elif m == 0x21A:
            out['%d,%d' % (i % art.w, i // art.w)] = '25A'
    return out


@prop
def trick_door_frame():
    """The door at a puzzle's end: its frame standing out of the wall. Brennan: "looks like the door is laying flat it needs to be upright"."""
    p = Prop('trick_door_frame', 3, 2)
    art = Art('Route110_TrickHousePuzzle1')
    X = 192
    line, Z = p.color(LINE), 32
    beam = art.cut(203, 10, 229, 14)
    p.box(203 - X, 18, Z, 229 - X, 22, Z + 3, p.add(beam), p.color('#d5b483'), line, line, line, line)
    for a, b in ((204, 208), (224, 228)):
        f = p.add(art.cut(a, 14, b, 32))
        s = p.add(mix(art.cut(a + 1, 14, a + 3, 32), LINE, .2))
        p.box(a - X, 0, Z, b - X, 18, Z + 2, f, None, s, s)
    return p


@prop
def trick_door_shut():
    """... the paper door in it, shut"""
    p = Prop('trick_door_shut', 1, 2)
    art = Art('Route110_TrickHousePuzzle1')
    p.quad((0, 18, 31), (16, 18, 31), (16, 0, 31), (0, 0, 31), p.add(art.cut(208, 14, 224, 32)))
    return p


@prop
def trick_door_open():
    """... and open: the stairs down behind it"""
    p = Prop('trick_door_open', 1, 1)
    dark, deep = p.color('#2c3350'), p.color('#1b2038')
    step, shade = p.color('#bdac29'), p.color('#94831a')
    Z = 16
    p.quad((0, 18, Z - 11), (16, 18, Z - 11), (16, 0, Z - 11), (0, 0, Z - 11), deep)
    p.quad((0, 18, Z), (0, 18, Z - 11), (0, 0, Z - 11), (0, 0, Z), dark)
    p.quad((16, 18, Z - 11), (16, 18, Z), (16, 0, Z), (16, 0, Z - 11), dark)
    p.quad((0, 18, Z), (16, 18, Z), (16, 18, Z - 11), (0, 18, Z - 11), deep)
    for a, b, c in ((0, 3.4, step), (3.4, 4.2, dark), (4.2, 5.6, shade), (5.6, 11, deep)):
        p.quad((0, .6, Z - b), (16, .6, Z - b), (16, .6, Z - a), (0, .6, Z - a), c)
    return p


@prop
def trick_top():
    """The third puzzle's three long chests: the first rows of their tops, which are drawn on the floor north of them"""
    p = Prop('trick_top', 2, 1)
    d = Art('Route110_TrickHousePuzzle3').cut(64, 138, 96, 144)
    t, s = p.add(d), p.color('#946a29')
    H, a, b = 12, 10 + 12, 16 + 12
    p.quad((0, H, a), (32, H, a), (32, H, b), (0, H, b), t)
    p.quad((0, H, a), (0, H, b), (0, 0, b), (0, 0, a), s)
    p.quad((32, H, b), (32, H, a), (32, 0, a), (32, 0, b), s)
    p.quad((32, H, a), (0, H, a), (0, 0, a), (32, 0, a), s)
    return p


def trick_side(name, east):
    """a square of the Trick House's side walls (two of the puzzles had none where a script changes the square beside it); it reaches
    behind the walls beside it, or the seam showed as a dotted line"""
    p = Prop(name, 1, 1)
    im = tiles(Art('Route110_TrickHousePuzzle3').sets, '201;209')
    wide = Image.new('RGBA', (22, 32))                            # (the old walls end a pixel short of their square)
    for x in (-13, 3, 19):
        wide.paste(im, (x, 0))
    t, d = p.add(wide), .12
    if east:
        p.quad((16 + d, 32, -3), (16 + d, 32, 19), (16 + d, 0, 19), (16 + d, 0, -3), t)
    else:
        p.quad((-d, 32, 19), (-d, 32, -3), (-d, 0, -3), (-d, 0, 19), t)
    return p


@prop
def trick_side_west():
    return trick_side('trick_side_west', False)


@prop
def trick_side_east():
    return trick_side('trick_side_east', True)


@prop
def shore_sign():
    """The board on Faraway Island's beach. Brennan, on its drawing lying on the sand: "sign needs to be 3D"."""
    p = Prop('shore_sign', 1, 1)
    im = Art('FarawayIsland_Entrance').cut(49, 514, 63, 523)
    dark = im.getpixel((0, 0))
    im.putpixel((13, 8), dark)                                    # (its shadow's corner)
    c, mid, pale = p.color(dark), p.color(im.getpixel((2, 7))), p.color('#bb9189')
    post, side = p.color('#825a5a'), p.color('#9c7373')
    z = 12.0
    p.box(6, 0, z - 1.4, 9, 6, z + .6, side, None, post, c, post)
    back = Image.new('RGBA', (14, 9), im.getpixel((2, 7)))
    for x in range(14):
        for y in range(9):
            if x in (0, 13) or y in (0, 8):
                back.putpixel((x, y), dark)
    p.box(1, 4, z - 1, 15, 13, z + 1.4, p.add(im), pale, mid, c, p.add(back), c)
    return p


@prop
def pier_square():
    """Faraway Island's pier: the square at its inner corner, which its model had left out (a hole 3 pixels deep, a dark line beside it)"""
    p = Prop('pier_square', 1, 2)
    p.quad((0, 3, 0), (16, 3, 0), (16, 3, 19), (0, 3, 19), p.add(Art('FarawayIsland_Entrance').cut(224, 37 * 16 - 3, 240, 38 * 16)))
    return p


def slide_tiles(color, state):
    """the four squares of a sliding door of the third puzzle, 32 x 32 (its drawn height is 20 px: the six blank rows of paper go, to stand
    between chests 12 px high)"""
    ids = {('red', 'shut'): '238,239;240,241', ('blue', 'shut'): '23B,23C;243,244', ('red', 'open'): '248,249;250,251', ('blue', 'open'): '24B,24C;253,254'}
    im = tiles(Art('Route110_TrickHousePuzzle3').sets, ids[color, state])
    front = Image.new('RGBA', (32, 14))
    front.paste(im.crop((0, 12, 32, 13)), (0, 0))
    front.paste(im.crop((0, 19, 32, 32)), (0, 1))
    return im.crop((0, 8, 32, 12)), front


def slide_shut(color):
    """The third puzzle's sliding paper doors, shut: they stand between two chests. (They lay on the floor, as the end doors did.)"""
    p = Prop('slide_%s_shut' % color, 2, 3)                       # (from one square further north: the open ones start there)
    top, front = slide_tiles(color, 'shut')
    edge = p.color(rgb_of(front, 0, 13))
    Z = 48 - 1
    p.box(0, 0, Z - 4, 32, 14, Z, p.add(front), p.add(top), edge, edge, p.add(front.transpose(Image.FLIP_LEFT_RIGHT)))
    return p


def slide_open(color):
    """... slid into the chests, their edges still out"""
    p = Prop('slide_%s_open' % color, 2, 2)
    top, front = slide_tiles(color, 'open')
    edge = p.color(rgb_of(front, 0, 13))
    Z = 32 - 1
    for a, b in ((0, 3), (29, 32)):
        f = p.add(front.crop((a, 0, b, 14)))
        p.box(a, 0, Z - 4, b, 14, Z, f, p.add(top.crop((a, 0, b, 4))), edge, edge, f)
    return p


def slide_across(color):
    """... the ones that come out of a chest's front and reach the next chest"""
    p = Prop('slide_%s_across' % color, 1, 1)
    strip = tiles(Art('Route110_TrickHousePuzzle3').sets, '23A;242' if color == 'red' else '23D;245').crop((5, 4, 11, 32))
    front = slide_tiles(color, 'shut')[1]
    side = Image.new('RGBA', (28, 12))
    side.paste(front.crop((2, 0, 30, 3)), (0, 0))
    side.paste(front.crop((2, 5, 30, 14)), (0, 3))
    s = p.add(side)
    p.box(5, 0, 0, 11, 12, 28, None, p.add(strip), s, s, None)
    return p


def slide_in(color):
    """... and those drawn back into their chest: the edge in its front"""
    p = Prop('slide_%s_in' % color, 1, 1)
    im = tiles(Art('Route110_TrickHousePuzzle3').sets, '24A' if color == 'red' else '24D').crop((5, 4, 11, 16))
    p.quad((5, 12, 16.4), (11, 12, 16.4), (11, 0, 16.4), (5, 0, 16.4), p.add(im))
    return p


def rgb_of(im, x, y):
    return '#%02x%02x%02x' % im.getpixel((x, y))[:3]


for _c in ('red', 'blue'):
    for _f in (slide_shut, slide_open, slide_across, slide_in):
        ALL['slide_%s_%s' % (_c, _f.__name__[6:])] = (lambda f=_f, c=_c: f(c))


@prop
def hall_partition():
    """The Dewford Hall's first partition: its two long sides (they repeated the end's outline every half square: dashes all along)"""
    p = Prop('hall_partition', 1, 7)
    t = p.add(Art('DewfordTown_Hall').cut(166, 84, 167, 112))
    Z0, Z1 = 27, 111
    p.quad((0, 27, Z0), (0, 27, Z1), (0, -1, Z1), (0, -1, Z0), t)
    p.quad((16, 27, Z1), (16, 27, Z0), (16, -1, Z0), (16, -1, Z1), t)
    return p
