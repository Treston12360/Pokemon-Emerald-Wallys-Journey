"""Navel Rock's summit, the whole mountain (the map NavelRock_Top is its drawing). Made by make_props.py (see there).

Brennan: "the lower rocks needs to be same texture, the main rock formation does not look 3D, the background sky needs to be the
nebula sky like sky pillar. stairs need to revert back". The tall pale rock stands on a dark mountain six levels under its top:
its sides, its two upper terraces and its south face are solid rock here, the mountain's terraces are drawn with the map's own squares
at their own depth and run on past the map's edges and round its south side with the same squares. Only the lower floor is still the map's own
(voxel_mesh_builder.c SpaceCell leaves the rest out); the heights people walk at are tools/voxel3ds/navel_top_relief.py's."""
from cave_corner import CORNER
from wjkit import Art, Prop, prop, tiles

SETS = ('general', 'navel_rock')
SKY = None


def tile(mt):
    """a square's drawing, the sky's blue cleared"""
    global SKY
    if SKY is None:
        SKY = tiles(SETS, '33C').convert('RGBA').getpixel((3, 3))
    im = tiles(SETS, mt).convert('RGBA')
    px = im.load()
    for y in range(16):
        for x in range(16):
            if px[x, y] == SKY:
                px[x, y] = (0, 0, 0, 0)
    return im


def spread(**at):
    return {int(k.replace('_', '-').replace('x', '')): v for k, v in at.items()}


def run(first, values):
    """{first: v, first - 1: v, ...}: a row for every column from the pillar's side (x 8) westward"""
    return {first - i: v for i, v in enumerate(values)}


# the terraces, by level under the pillar's floor: the row their north rim is drawn in, the row of their south face. Columns 8 to 0 of
# the rims are the map's own; the east side is the west's mirror (as the map has it)
TIERS = {
    -6: (run(8, [25, 25, 26, 27, 27]), run(8, [32, 32, 31, 30, 30])),
    -7: (run(8, [23, 23, 23, 23, 24, 24, 24, 25, 26, 26, 28, 29]), run(8, [36, 36, 36, 35, 35, 34, 34, 33, 32, 32, 31, 31])),
    -8: (run(8, [19, 19, 19, 21, 22, 23, 23, 23, 23, 23, 23, 24, 24, 24, 25, 25, 26, 27, 28]),
         run(8, [42, 42, 42, 42, 41, 41, 41, 40, 40, 40, 39, 39, 38, 38, 37, 36, 35, 34, 33])),
    -9: (run(8, [17, 17, 18, 18, 19, 20, 21, 22, 22, 22, 22, 22, 23, 23, 23, 24, 24, 24, 25, 25, 25, 26, 26, 27, 27, 28, 29]),
         run(8, [46, 46, 46, 46, 46, 45, 45, 45, 44, 44, 44, 43, 43, 42, 42, 41, 41, 40, 40, 39, 39, 38, 37, 36, 35, 34, 33])),
}
VOID = -9            # under this one there is nothing: its rim is the mountain's outline


def outer(level, wider, down):
    """one more terrace round the one above it: its rim hidden behind that one's, wider at the sides, further out in the south"""
    rn, rs = TIERS[level + 1]
    lo = min(rn)
    a, b = dict(rn), {x: v + down for x, v in rs.items()}
    for i in range(1, wider + 1):
        a[lo - i] = rn[lo] + 1 + (i + 1) // 2
        b[lo - i] = max(a[lo - i] + 2, rs[lo] + down - i)
    return a, b


TIERS[-10] = outer(-10, 8, 6)
TIERS[-11] = outer(-11, 8, 6)


def both(rows):
    """the west side's columns, the ones under the pillar, the east side's mirror"""
    out = dict(rows)
    for x in range(9, 13):
        out[x] = rows[8]
    for x in list(out):
        out[24 - x] = out[x]
    return out


class Rock:
    def __init__(self, p):
        self.p, self.pic = p, {}

    def tex(self, mt):
        if mt not in self.pic:
            self.pic[mt] = self.p.add(tile(mt))
        return self.pic[mt]

    def patch(self, mt, x, row, h):
        """a square of the map: h(c, r) -> its height in levels at its 5 x 5 points; it stands as far south as it is high"""
        t, p = self.tex(mt), self.p
        flat = len({h(c, r) for c in range(5) for r in range(5)}) == 1
        step = 4 if flat else 1
        for r in range(0, 4, step):
            for c in range(0, 4, step):
                q = [(c, r), (c + step, r), (c + step, r + step), (c, r + step)]
                v = [(16 * x + 4 * a, 16 * h(a, b), 16 * row + 4 * b + 16 * h(a, b)) for a, b in q]
                p.quad(*v, [t.at(min(max(a / 4, .003), .997), min(max(b / 4, .003), .997)) for a, b in q])

    def wall(self, mt, a, b, c, d):
        self.p.quad(a, b, c, d, self.tex(mt) if isinstance(mt, str) else mt)


def mountain(k):
    rn = {t: both(v[0]) for t, v in TIERS.items()}
    rs = {t: both(v[1]) for t, v in TIERS.items()}

    def has(t, x, r):
        return x in rn[t] and rn[t][x] <= r <= rs[t][x]
    for t in TIERS:
        for x in rn[t]:
            for r in range(rn[t][x], rs[t][x] + 1):
                if t + 1 in rn and has(t + 1, x, r):
                    continue                      # (the next one up stands there)
                w, e = has(t, x - 1, r), has(t, x + 1, r)
                n, s = r > rn[t][x], r < rs[t][x]
                void = t <= VOID
                hi, lo = t, t - 1
                if not n:
                    mt = ('344' if void else '35C') if w and e else ('343' if void else '35B') if not w else ('345' if void else '35D')
                elif not s:
                    w, e = w or has(t, x - 1, r - 1), e or has(t, x + 1, r - 1)       # (a step in the face, not its end)
                    mt = '36C' if w and e else '3AB' if not w else '3AC'
                elif not w:
                    mt = '34B' if void else '363'
                elif not e:
                    mt = '34D' if void else '365'
                else:                             # under a corner or a side: the rim's end
                    nw, ne = has(t, x - 1, r - 1), has(t, x + 1, r - 1)
                    mt = '346' if not nw else '347' if not ne else '34C'
                if n and s and w and e or not n and w and e:
                    f = lambda c, q: hi
                elif not n:
                    f = lambda c, q, m=not w: lo + CORNER[q][c if m else 4 - c]
                elif not s and w and e:
                    f = lambda c, q: hi - q / 4
                elif not s:
                    f = lambda c, q, m=not w: lo + (c if m else 4 - c) / 4 * (1 - q / 4)
                else:
                    f = lambda c, q, m=not w: lo + (c if m else 4 - c) / 4
                k.patch(mt, x, r, f)
                # the terrace under this one runs on under its edge
                if t - 1 in rn and s and not (n and w and e and mt == '34C'):
                    y = 16 * lo - .4
                    z0, z1 = 16 * (r + lo) - .5, 16 * (r + 1 + hi)
                    k.wall('34C', (16 * x, y, z0), (16 * x + 16, y, z0), (16 * x + 16, y, z1), (16 * x, y, z1))


STEEP = [[0, 0, 0, .4, 1], [0, 0, .5, .9, 1], [0, .25, .8, 1, 1], [0, .4, .93, 1, 1], [0, .475, .95, 1, 1]]


def pillar(k):
    """the pale rock: its floor's level is 0, x 10 to 15, z 16 to 22; its south face, its sides, two terraces on its north half"""
    p, lim = k.p, lambda v: min(max(v, .003), .997)

    def side(mts, z0, xt, ht, xb, hb):
        """a side's face from its upper edge (xt, ht) down to (xb, hb), a square of the map a tile along"""
        west = xb < xt
        for i, mt in enumerate(mts):
            z, t = 16 * (z0 + i), k.tex(mt)
            hi, lo = (lim(1), lim(0)) if west else (lim(0), lim(1))
            q = [(16 * xt, 16 * ht, z), (16 * xt, 16 * ht, z + 16), (16 * xb, 16 * hb, z + 16), (16 * xb, 16 * hb, z)]
            uv = [t.at(hi, lim(0)), t.at(hi, lim(1)), t.at(lo, lim(1)), t.at(lo, lim(0))]
            if not west:
                q, uv = [q[1], q[0], q[3], q[2]], [uv[1], uv[0], uv[3], uv[2]]
            p.quad(*q, uv)

    def floor(x0, x1, h, z0, z1):
        """level rock, the map's floor tile lying where the map's squares are"""
        t, x = k.tex('211'), x0
        while x < x1 - 1e-6:
            u, z = min(int(x + 1e-6) + 1, x1), z0
            while z < z1 - 1e-6:
                v = min(int(z + 1e-6) + 1, z1)
                fx, fz = x - int(x + 1e-6), z - int(z + 1e-6)
                p.quad((16 * x, 16 * h, 16 * z), (16 * u, 16 * h, 16 * z), (16 * u, 16 * h, 16 * v), (16 * x, 16 * h, 16 * v),
                       t.part(lim(fx), lim(fz), lim(fx + u - x), lim(fz + v - z)))
                z = v
            x = u

    def corner(mt, x0, x1, lo, hi, shape=CORNER):
        """a north corner: round, the sky's part of its drawing clear; x0 its low side, x1 its high one; its south edge as the side's"""
        t, west = k.tex(mt), x0 < x1
        for r in range(4):
            for c in range(4):
                q, uv = [], []
                for a, b in ((c, r), (c + 1, r), (c + 1, r + 1), (c, r + 1)):
                    q.append((16 * (x0 + (x1 - x0) * a / 4), 16 * (lo + (hi - lo) * shape[b][a]), 16 * 11 + 4 * b))
                    uv.append(t.at(lim(a / 4 if west else 1 - a / 4), lim(b / 4)))
                if not west:
                    q, uv = [q[1], q[0], q[3], q[2]], [uv[1], uv[0], uv[3], uv[2]]
                p.quad(*q, uv)

    def face(x0, rows, z, h, edge):
        """a front as wide as the rock is at every height: edge(height) -> how far its west side stands from x0 (the east one the same)"""
        n = len(rows[0])
        for j, r in enumerate(rows):
            top, foot = h - j, h - j - 1
            for i, mt in enumerate(r):
                if mt is None:
                    continue
                xs = [x0 + i, x0 + i + 1, x0 + i + 1, x0 + i]
                if i == 0:
                    xs[0], xs[3] = x0 + edge(top), x0 + edge(foot)
                if i == n - 1:
                    xs[1], xs[2] = x0 + n - edge(top), x0 + n - edge(foot)
                t, ys = k.tex(mt), (top, top, foot, foot)
                pts = [(16 * x, 16 * y, 16 * z) for x, y in zip(xs, ys)]
                uv = [t.at(lim(x - x0 - i), lim(top - y)) for x, y in zip(xs, ys)]
                if xs[1] - xs[0] < 1e-6:
                    p.tri(pts[0], pts[2], pts[3], [uv[0], uv[2], uv[3]])
                else:
                    p.quad(*pts, uv)

    # the two terraces on the north half, their sides steep; the rock's own sides lean out over a level and a half, then go straight
    # down into the mountain
    for f, e in ((lambda x: x, 0), (lambda x: 25 - x, 1)):
        nw, wall = ('350', '352')[e], ('210', '212')[e]
        for x, h in ((11, 2), (10, 1)):
            side([wall] * 4, 12, f(x + .55), h, f(x + .05), h - 1)
            corner(nw, f(x + .05), f(x + 1), h - 1, h, STEEP)
        floor(*sorted((f(11.55), f(12))), 2, 12, 16)
        floor(*sorted((f(10.55), f(11.05))), 1, 12, 16)
        floor(*sorted((f(10), f(10.05))), 0, 12, 16)
        side([('358', '35A')[e]] * 5 + [('370', '372')[e]] * 5, 12, f(10), 0, f(9), -1.5)
        corner(nw, f(9), f(10), -1.5, 0)
        x, h = 9.0, -1.5
        for i in range(9):
            side([('363', '365')[e]] * 11, 11, f(x), h, f(x - .06), h - 1)
            x, h = x - .06, h - 1
    # the top's floor, its rim, and the stairs: eight steps as drawn, their upper half cut into the terraces, their foot half a tile out
    # on the floor (navel_top_relief.py lifts who walks there)
    t = k.tex('351')
    p.quad((192, 32, 176), (208, 32, 176), (208, 32, 192), (192, 32, 192), t)
    floor(12, 13, 2, 12, 15)
    floor(12, 13, 0, 16, 17)
    t, n, z0, deep = k.tex('204'), 8, 15.0, 1.5
    for i in range(n):
        a, c, y1, y0, v = 16 * (z0 + deep * i / n), 16 * (z0 + deep * (i + 1) / n), 32 - 4 * i, 28 - 4 * i, (i % 4) / 4
        p.quad((192, y1, a), (208, y1, a), (208, y1, c), (192, y1, c), t.part(0, v + .01, 1, v + .115))
        p.quad((192, y1, c), (208, y1, c), (208, y0, c), (192, y0, c), t.part(0, v + .135, 1, v + .24))
        for x, e in ((192, 0), (208, 1)):         # its ends, and the walls of the cut over them
            dark = t.part(.01, .2, .05, .24)
            q = [(x, y1, a), (x, y1, c), (x, 0, c), (x, 0, a)]
            p.quad(*(q if e == 0 else [q[1], q[0], q[3], q[2]]), dark)
            if c <= 256.5 and i:
                w = k.tex(('210', '212')[1 - e])
                q = [(x, 32, a), (x, 32, c), (x, y1, c), (x, y1, a)]
                u0, u1, v1 = lim((a - 240) / 16), lim((c - 240) / 16), lim(i / 8)
                uv = [w.at(u0, .01), w.at(u1, .01), w.at(u1, v1), w.at(u0, v1)]
                p.quad(*(q if e == 1 else [q[1], q[0], q[3], q[2]]), uv if e == 1 else [uv[1], uv[0], uv[3], uv[2]])
    steep = lambda top: lambda y: .05 + .5 * (y - top + 1)
    face(11, [['218', None, '21A']], 16 - .02, 2, steep(2))
    face(10, [['218', '219', None, '219', '21A']], 16 - .01, 1, steep(1))
    face(9, [['393'] + ['219'] * 5 + ['394'], ['39B'] + ['219'] * 5 + ['39C'], ['3A3'] + ['3C1'] * 5 + ['3A4']]
         + [['3AB'] + ['36C'] * 5 + ['3AC']] * 4, 22, 0, lambda y: 1 + y / 1.5 if y > -1.5 else -.06 * (-y - 1.5))


@prop
def navel_mountain():
    p = Prop('navel_mountain', 1, 1, 0x33C)
    k = Rock(p)
    mountain(k)
    pillar(k)
    return p
