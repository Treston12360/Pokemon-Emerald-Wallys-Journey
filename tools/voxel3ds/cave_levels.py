#!/usr/bin/env python3
"""The heights of a cave map on the Cave tile set, worked out from what the map draws, into relief.bin.

usage: cave_levels.py RELIEF.bin LAYOUT [--out FILE] [--report] [--keep x0,y0,x1,y1 ...] [--only x0,y0,x1,y1 ...]
                      [--where PX]

Brennan, Change 13 pages (Victory Road, Shoal Cave): "shouldnt be like this underneath the bridges they should be hovering
over the ground not the ground sloped up into the bottom of it"; Change 12: "weird sloping rock", "ground looks like its
shooting upward", "black boxes". The generated heights had let one wrong step (a floor two levels under the same floor on
the other side of a bridge) spread over a whole cave: platforms that slope, cliffs of 0.4 or 2.6 levels, a passage climbing
to the underside of its bridge.

How: every square has four corner heights. What is drawn says how they hang together -
  a front face, a stair, a cave mouth, a ladder up a face: one level a square down
  a side face: one level or more across; the corners of a platform by their drawing
  a floor people walk on: level; the two ends of a bridge at one height; the floors the game marks as its ground
  (elevation 3) at one height unless the faces between them say otherwise; rock nobody can stand on: as level as the
  faces round it allow
  the back edge of a platform (its light rim): the ground behind it is lower, how much is not drawn
- and least squares gives the rest. Walked floors come out on whole levels. The shapes of the faces are the ones the
relief had (a corner cell's face, a side's slope). A bridge's planks stand at its ends' height; under them the floor and the
faces on both sides run on (voxel_mesh_builder.c EmitCaveUnderBridge).
Session of 2026-12-29 (Project QA Change 14).
"""
import json
import os
import struct
import sys
from collections import Counter, defaultdict

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from relief_at import ROOT, cells, layout_number  # noqa: E402
from splice_relief import parse  # noqa: E402

# (the General's cave cliffs, then the same shapes over sand, shallow water, deep water, and in Shoal Cave's ice)
FRONT = {0x219, 0x20B, 0x20D, 0x213, 0x215, 0x228, 0x229, 0x22A, 0x22C, 0x22D, 0x22E, 0x236, 0x254, 0x232, 0x234, 0x235,
         0x237, 0x204, 0x206, 0x20C, 0x214, 0x22B, 0x233, 0x20F,
         0x0B3, 0x0B9, 0x0BB, 0x0BC,                              # a waterfall
         0x2AC, 0x2B4, 0x389, 0x363, 0x377}
WEST = {0x210, 0x256, 0x25B, 0x27A, 0x2A3, 0x343, 0x380}          # a platform's west side (it stands east of it)
EAST = {0x212, 0x257, 0x25D, 0x27C, 0x2A5, 0x392, 0x382}          # its east side
BACK = {0x209, 0x221, 0x223, 0x224, 0x247, 0x25E, 0x25F, 0x355, 0x2A4, 0x26E, 0x29B, 0x29C, 0x29D, 0x35D, 0x379,
        0x383}                                                    # floor of a platform, its rim along the north edge
BACKW = {0x208, 0x220, 0x230, 0x354, 0x26D, 0x270, 0x378, 0x25A}  # the platform's north-west corner (the last: beside a
BACKE = {0x20A, 0x222, 0x231, 0x356, 0x26F, 0x271, 0x35E, 0x37A, 0x258}   # way out south), its north-east corner
INNER = {0x21D, 0x21E}                                            # floor, the rim's end where the edge turns north
SW, SE = {0x218, 0x253, 0x268, 0x2AB, 0x2B3, 0x388}, {0x21A, 0x255, 0x269, 0x2AD, 0x2B5, 0x38A}   # its front corners
CSW, CSE = {0x21C, 0x37C}, {0x21B, 0x246, 0x37B}                  # the front's inner corners: the low side south-west, south-east
DECK = set(range(0x2BB, 0x2C0)) | set(range(0x2C3, 0x2C8)) | {0x393, 0x394, 0x395, 0x39B, 0x39C, 0x39D}
MACHINE = set()                                                   # a machine's squares
RISE, RISEW, RISEE = set(), set(), set()                          # the near wall of a pit, up to the south; its west, east end
FACE = FRONT | WEST | EAST | BACKW | BACKE | SW | SE | CSW | CSE
# the same for caves drawn with another tile set (load() takes the map's own): the Magma Hideout's red rock
TILES = {'gTileset_Lavaridge': dict(
    FRONT={0x274, 0x32D, 0x323, 0x347, 0x256, 0x25E, 0x2AF, 0x2EA, 0x2EC, 0x0AF, 0x0CF, 0x32B}, RISE={0x33B}, RISEW={0x33A}, RISEE={0x33C},
    EAST={0x272, 0x307, 0x331, 0x34D, 0x346, 0x332}, WEST={0x270, 0x306, 0x289, 0x334},
    BACK={0x269, 0x30C, 0x3A3, 0x3A4, 0x214, 0x20D, 0x20E, 0x20F}, BACKW={0x268, 0x30A, 0x213}, BACKE={0x26A, 0x30B, 0x215},
    INNER={0x27E, 0x27F}, SW={0x278, 0x30E, 0x21B}, SE={0x27A, 0x30F, 0x21D}, CSW={0x27C, 0x32C}, CSE={0x27B, 0x32A}, DECK=set(),
    MACHINE=set(range(0x358, 0x364)) - {0x35C} | set(range(0x365, 0x3A2)) | {0x3A8, 0x3A9})}
ZERO_WALKED = {'gTileset_Lavaridge'}                              # their floors carry elevation 0 as well as 3
NW_, NE_, SW_, SE_ = 0, 1, 2, 3
# how far up a platform's north-west corner stands at its 5 x 5 points (0x208's drawing: outside its curved outline is the
# ground behind); a north-east corner is its mirror
CORNER = [[0, 0, 0, 0, 1], [0, 0, 0.2, 0.6, 1], [0, 0.1, 0.4, 0.7, 1], [0, 0.25, 0.5, 0.75, 1], [0, 0.25, 0.5, 0.75, 1]]


def machines(lid):
    """[(x, y, w, h, back)] of the models that stand on this map (buildings.bin); back: how far (px) its body reaches behind its last row"""
    from splice_buildings import parse as parse_buildings
    f = parse_buildings(os.path.join(ROOT, 'pc_data/voxel/buildings.bin'))
    out = []
    for p in f['places']:
        l, m, x, y = struct.unpack_from('<4H', p, 0)
        if l == lid:
            w, h, _, first, n, _ = struct.unpack('<BBHIII', bytes(f['models'][struct.unpack_from('<H', f['pms'][m], 0)[0]]))
            v = np.array([struct.unpack_from('<3f', bytes(q)) for q in f['verts'][first:first + (n & 0x7FFFFFFF)]]).reshape(-1, 3, 3)
            body = v[v[..., 1].max(1) > 0.12]
            out.append((x, y, w, h, int(round(16 * max(0.0, h - 1 - body[..., 2].min()))) if len(body) else 0))
    return out


def load(lid, tiles=None):
    L = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'][lid - 1]
    w, h = L['width'], L['height']
    raw = struct.unpack('<%dH' % (w * h), open(os.path.join(ROOT, L['blockdata_filepath']), 'rb').read()[:2 * w * h])
    t = tiles or TILES.get(L['secondary_tileset'])
    if t:
        globals().update(t)
        globals()['FACE'] = set().union(*(t[k] for k in ('FRONT', 'WEST', 'EAST', 'BACKW', 'BACKE', 'SW', 'SE', 'CSW', 'CSE')))
    globals()['ANY_FLOOR'] = L['secondary_tileset'] in ZERO_WALKED
    return w, h, [v & 0x3FF for v in raw], [v >> 12 for v in raw], [(v >> 10) & 3 for v in raw]


class Solver:
    def __init__(self, lid, relief, tiles=None):
        """tiles: what each square is (the names above), for a map drawn with another tile set"""
        self.lid = lid
        self.w, self.h, self.m, self.el, self.co = load(lid, tiles)
        self.old = cells(relief, lid)
        # a machine stands on its last row (its body goes no further back); what is behind it is not drawn: a cliff's face or floor,
        # as the squares beside it say
        self.foot, self.hidden = set(), {}
        for x, y, w, h, back in machines(lid):
            if self.mt(x, y) in MACHINE:
                self.foot |= {(x + i, y + h - 1) for i in range(w)}
                self.hidden.update({(x + i, y + j): (back, (x + i, y + h - 1)) for i in range(w) for j in range(h - 1)})
        n = self.w * self.h * 4
        self.up = list(range(n))
        self.build()

    def mt(self, x, y):
        return self.m[y * self.w + x]

    def v(self, x, y, k):
        return (y * self.w + x) * 4 + k

    def find(self, a):
        while self.up[a] != a:
            self.up[a] = self.up[self.up[a]]
            a = self.up[a]
        return a

    def join(self, a, b):
        a, b = self.find(a), self.find(b)
        if a != b:
            self.up[b] = a

    def floor(self, x, y):
        return self.mt(x, y) not in FACE and self.mt(x, y) not in DECK

    def walked(self, x, y):
        if (x, y) in self.foot:
            return True
        return self.floor(x, y) and (x, y) not in self.hidden and self.co[y * self.w + x] == 0 and (ANY_FLOOR or self.el[y * self.w + x] != 0)

    def build(self):
        w, h = self.w, self.h
        for y in range(h):
            for x in range(w):
                m = self.mt(x, y)
                if m in DECK:
                    continue
                if self.walked(x, y):
                    for k in (1, 2, 3):
                        self.join(self.v(x, y, 0), self.v(x, y, k))
                if x + 1 < w and self.mt(x + 1, y) not in DECK:
                    self.join(self.v(x, y, NE_), self.v(x + 1, y, NW_))
                    self.join(self.v(x, y, SE_), self.v(x + 1, y, SW_))
                if y + 1 < h and self.mt(x, y + 1) not in DECK:
                    b = self.mt(x, y + 1)
                    if b not in BACK and b not in INNER and b not in BACKE:
                        self.join(self.v(x, y, SW_), self.v(x, y + 1, NW_))
                    if b not in BACK and b not in INNER and b not in BACKW:
                        self.join(self.v(x, y, SE_), self.v(x, y + 1, NE_))
        self.ground = [self.v(x, y, 0) for y in range(h) for x in range(w) if self.walked(x, y) and (x, y) not in self.foot
                       and (self.el[y * w + x] == 3 or ANY_FLOOR and self.el[y * w + x] == 0)]
        # the two ends of a bridge
        self.decks = []
        for y in range(h):
            x = 0
            while x < w:
                if self.mt(x, y) in DECK:
                    e = x
                    while e < w and self.mt(e, y) in DECK:
                        e += 1
                    ends = ([self.v(x - 1, y, NE_)] if x > 0 else []) + ([self.v(e, y, NW_)] if e < w else [])
                    if len(ends) == 2:
                        self.join(ends[0], ends[1])
                    self.decks.append((x, e, y, ends))
                    x = e
                else:
                    x += 1

    def rows(self):
        """(corner a, corner b, a - b, weight)"""
        size = Counter(self.find(a) for a in self.ground)
        if size:
            most = size.most_common(1)[0][0]
            for f in size:
                if f != most:
                    yield f, most, 0, 0.5
        for y in range(1, self.h):              # a rim: what is behind it is lower, faintly by a level
            for x in range(self.w):
                if self.mt(x, y) in BACK and self.mt(x, y - 1) not in DECK:
                    yield self.v(x, y, 0), self.v(x, y - 1, 2), 1, 0.05
        for y in range(self.h):
            for x in range(self.w):
                m = self.mt(x, y)
                nw, ne, sw, se = (self.v(x, y, k) for k in range(4))
                if m in DECK:
                    continue
                if m in FRONT:
                    yield nw, sw, 1, 3
                    yield ne, se, 1, 3
                elif m in SW:
                    yield ne, se, 1, 3
                    yield nw, sw, 0, 2
                    yield se, sw, 0, 2
                elif m in SE:
                    yield nw, sw, 1, 3
                    yield ne, se, 0, 2
                    yield sw, se, 0, 2
                elif m in CSW:
                    yield nw, sw, 1, 3
                    yield ne, se, 0, 2
                    yield ne, nw, 0, 2
                elif m in CSE:
                    yield ne, se, 1, 3
                    yield nw, sw, 0, 2
                    yield nw, ne, 0, 2
                elif m in WEST or m in BACKW:
                    yield ne, nw, 1, 0.7
                    yield se, sw, 1, 0.7
                    yield nw, sw, 0, 0.5
                    yield ne, se, 0, 0.5
                elif m in EAST or m in BACKE:
                    yield nw, ne, 1, 0.7
                    yield sw, se, 1, 0.7
                    yield nw, sw, 0, 0.5
                    yield ne, se, 0, 0.5
                elif m in RISE:
                    yield sw, nw, 1, 3
                    yield se, ne, 1, 3
                elif m in RISEW or m in RISEE:
                    lo, hi, far, near = (ne, nw, sw, se) if m in RISEW else (nw, ne, se, sw)
                    yield hi, lo, 1, 2
                    yield near, lo, 1, 2
                    yield far, hi, 0, 2
                elif (x, y) in self.hidden:
                    yield nw, ne, 0, 1
                    yield sw, se, 0, 1
                elif not self.walked(x, y):
                    for a, b in ((nw, ne), (sw, se), (nw, sw), (ne, se)):
                        yield a, b, 0, 6

    def solve(self, fixed):
        idx = {}
        A, B, D = [], [], []
        r = 0

        def term(a, s, wt):
            f = self.find(a)
            if f in fixed:
                D[-1] -= s * wt * fixed[f]
                return
            j = idx.setdefault(f, len(idx))
            A.append((r, j, s * wt))
        for a, b, d, wt in self.rows():
            if self.find(a) == self.find(b):
                continue
            D.append(d * wt)
            term(a, 1, wt)
            term(b, -1, wt)
            r += 1
        for y in range(self.h):         # (a faint pull to the old heights settles what hangs on nothing)
            for x in range(self.w):
                if self.mt(x, y) in DECK:
                    continue
                g = self.old.get((x, y), [0] * 25)
                for k, q in ((0, 0), (1, 4), (2, 20), (3, 24)):
                    D.append(0.004 * g[q] / 16.0)
                    term(self.v(x, y, k), 1, 0.004)
                    r += 1
        i, j, s = zip(*A)
        X = lsqr(coo_matrix((s, (i, j)), shape=(r, len(idx))).tocsr(), np.array(D), atol=1e-10, btol=1e-10, iter_lim=20000)[0]
        out = dict(fixed)
        for f, k in idx.items():
            out[f] = float(X[k])
        return out

    def run(self, fixed=None):
        """fixed: {corner: level} known beforehand (then the ground is not pinned to its old height)"""
        pinned, fixed = fixed is not None, {self.find(a): float(v) for a, v in (fixed or {}).items()}
        if self.ground and not pinned:
            most = Counter(self.find(a) for a in self.ground).most_common(1)[0][0]
            v = sorted(self.old.get((x, y), [0] * 25)[12] for y in range(self.h) for x in range(self.w)
                       if self.walked(x, y) and self.find(self.v(x, y, 0)) == most)
            fixed[most] = float(round(v[len(v) // 2] / 16.0))
        X = self.solve(fixed)
        # walked floors on whole levels, the largest first
        size = Counter(self.find(self.v(x, y, 0)) for y in range(self.h) for x in range(self.w) if self.walked(x, y))
        self.off = {}
        for f, n in size.most_common():
            if f in fixed:
                continue
            self.off[f] = X[f]
            fixed[f] = float(round(X[f]))
            X = self.solve(fixed)
        # the rest: a patch of rock that came out level within a fifth of a level stands on the whole one
        flat = defaultdict(list)
        for y in range(self.h):
            for x in range(self.w):
                if self.floor(x, y) and not self.walked(x, y):
                    c = [X[self.find(self.v(x, y, k))] for k in range(4)]
                    if max(c) - min(c) < 0.12 and abs(sum(c) / 4 - round(sum(c) / 4)) < 0.2:
                        for k in range(4):
                            fixed.setdefault(self.find(self.v(x, y, k)), float(round(sum(c) / 4)))
        self.X = self.solve(fixed)
        self.fixed = fixed
        return self.X

    def lattice(self, x, y):
        m = self.mt(x, y)
        nw, ne, sw, se = (16.0 * self.X[self.find(self.v(x, y, k))] for k in range(4))
        g = []
        for r in range(5):
            for c in range(5):
                u, t = c / 4.0, r / 4.0
                q = (nw * (1 - u) + ne * u) * (1 - t) + (sw * (1 - u) + se * u) * t
                if m in CSW or m in CSE:        # an inner corner: the platform to the face's own edge
                    hi = nw + (ne - nw) * u if r == 0 else None
                    if m in CSW:
                        if r < 4 and c > 0:
                            q = (nw * (1 - u) + ne * u) * (1 - t) + ((nw + (se - ne)) * (1 - u) + se * u) * t
                    elif r < 4 and c < 4:
                        q = (nw * (1 - u) + ne * u) * (1 - t) + (sw * (1 - u) + (ne + (sw - nw)) * u) * t
                if m in BACKW or m in BACKE:    # a rounded back corner: the ground behind it level up to the drawn outline
                    k = CORNER[r][c if m in BACKW else 4 - c]
                    lo, hi = (sw, se) if m in BACKW else (se, sw)
                    q = lo + (hi - lo) * k
                g.append(int(round(q)))
        if (x, y) in self.hidden:       # (a cliff's face behind a machine stands back as far as the machine reaches)
            back, foot = self.hidden[(x, y)]
            floor = int(round(16.0 * self.X[self.find(self.v(*foot, 0))]))
            g = [max(floor, q - back) for q in g]
        return g


def write(path, lid, new, out, always=()):
    """relief.bin with these squares' heights (a map that has none yet gets its row)"""
    p = parse(path)
    if lid not in [l for l, _, _ in p['rows']]:
        import json
        m = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'][lid - 1]
        p['rows'].append((lid, struct.pack('<HHHHIh', lid, 0, m['width'], m['height'], 0, 0), b''))
        p['rows'].sort(key=lambda q: q[0])
    for i, (l, r, d) in enumerate(p['rows']):
        if l != lid:
            continue
        _, count, w, hh, _ = struct.unpack_from('<HHHHI', r, 0)
        wide, unit = bool(w & 0x4000), 2 if hh & 0x4000 else 1
        stride = 52 if wide else 27
        have = {}
        for k in range(count):
            o = k * stride
            have[(d[o], d[o + 1])] = [v * unit for v in struct.unpack_from('<25h' if wide else '<25b', d, o + 2)]
        for (x, y), g in new.items():
            if any(g) or (x, y) in always:
                have[(x, y)] = g
            else:
                have.pop((x, y), None)
        wide = max(max(abs(v) for v in g) for g in have.values()) > 127     # (then two bytes a point)
        body = b''.join(bytes(k) + struct.pack('<25h' if wide else '<25b', *v)
                        for k, v in sorted(have.items(), key=lambda t: (t[0][1], t[0][0])))
        r = bytearray(r)
        struct.pack_into('<HHH', r, 2, len(have), (w & ~0x4000) | (0x4000 if wide else 0), hh & ~0x4000)
        p['rows'][i] = (l, r, body)
    blob = bytearray(p['head'])
    n = len(p['rows'])
    struct.pack_into('<H', blob, 4, n)      # (a map that got its first row: without this the last map of the file, Sky Pillar's mended top, was cut off)
    blob += b'\0' * (14 * n)
    for i, (l, r, d) in enumerate(p['rows']):
        struct.pack_into('<I', r, 8, len(blob))
        blob[8 + 14 * i:8 + 14 * (i + 1)] = r
        blob += d
    at = len(blob)
    blob += struct.pack('<HH', len(p['variants']), len(p['cells']))
    for v in p['variants'] + p['cells']:
        blob += v
    if p['edges']:
        blob += p['edge_head']
        for e in p['edges']:
            blob += e
    blob += struct.pack('<I', at) + b'CUTS'
    open(out, 'wb').write(blob)


def main():
    a = sys.argv[1:]
    out, keep, report = None, [], '--report' in a
    a = [v for v in a if v != '--report']
    if '--out' in a:
        i = a.index('--out')
        out = a[i + 1]
        del a[i:i + 2]
    while '--keep' in a:
        i = a.index('--keep')
        keep.append([int(v) for v in a[i + 1].split(',')])
        del a[i:i + 2]
    only = []                       # (these squares alone are written; the rest of the map still has its say in their heights)
    while '--only' in a:
        i = a.index('--only')
        only.append([int(v) for v in a[i + 1].split(',')])
        del a[i:i + 2]
    where = None                    # (only squares whose heights are off by PX or more, and those round them)
    if '--where' in a:
        i = a.index('--where')
        where = int(a[i + 1])
        del a[i:i + 2]
    path, lid = a[0], layout_number(a[1])
    s = Solver(lid, path)
    s.run()
    new, change = {}, Counter()
    worst = []
    for y in range(s.h):
        for x in range(s.w):
            if s.mt(x, y) in DECK or any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in keep):
                continue
            if only and not any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in only):
                continue
            g = s.lattice(x, y)
            o = s.old.get((x, y), [0] * 25)
            d = max(abs(p - q) for p, q in zip(g, o))
            change[min(4, (d + 7) // 8)] += 1
            new[(x, y)] = g
            if where is not None and d >= where:
                worst.append((x, y))
    if where is not None:
        near = {(x + i, y + j) for x, y in worst for i in (-1, 0, 1) for j in (-1, 0, 1)}
        new = {k: v for k, v in new.items() if k in near}
    # under a bridge: the ground and the platforms' sides, as the square south of it begins (its north edge), on both rows
    under = set()
    for x0, e, y, ends in s.decks:
        if not ends:
            continue
        for x in range(x0, e):
            sy = y
            while sy < s.h and s.mt(x, sy) in DECK:
                sy += 1
            ny = y
            while ny >= 0 and s.mt(x, ny) in DECK:
                ny -= 1
            if sy < s.h:
                row = s.lattice(x, sy)[0:5]
            elif ny >= 0:
                row = s.lattice(x, ny)[20:25]
            else:
                continue
            new[(x, y)] = row * 5
            under.add((x, y))
    bad = [(round(o, 2), n) for n, o in ((f, v) for f, v in s.off.items()) if abs(o - round(o)) > 0.1]
    res = [(x, y, '%03X' % s.mt(x, y)) for y in range(s.h) for x in range(s.w) if s.mt(x, y) in FRONT
           and abs(s.X[s.find(s.v(x, y, 0))] - s.X[s.find(s.v(x, y, 2))] - 1) > 0.25]
    print('%s: %d squares; changed by 0 / to 8 / 16 / 24 / more px: %s; walked floors off a whole level: %s; faces not one level: %d %s'
          % (a[1], len(new), [change[k] for k in range(5)], bad, len(res), res[:12] if report else ''))
    if out:
        write(path, lid, new, out, under)
        print('written', out)


if __name__ == '__main__':
    main()
