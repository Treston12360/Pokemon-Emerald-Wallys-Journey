#!/usr/bin/env python3
"""Mt Pyre summit: the rock where ridges meet rebuilt as even blocks (relief.bin, in place; layout 303).

usage: summit_relief.py RELIEF.bin [--region X0 Y0 X1 Y1 ...]

Brennan 2026-11-30 14:04 (marked summit picture, 8 spots: corners, T-junctions and ridge ends by the stairs): "Fix all
these spots as there is blue sky and they look deformed by the shadows and just formation." Each spot is a junction
whose Emerald 3DS height data zig-zags cell to cell (ramps one way beside drops the other) and whose rock "cuts"
(relief.bin's carved tile shapes) no longer meet - sky between them, crumpled faces in shadow.

Inside each region (default: the 8 spots, a few cells round each) and only for ROCK cells (the summit's mountain
metatiles; every walkable cell - sand, graves, path, stairs - keeps its heights exactly, so nothing about walking
changes), with the rules that fixed Route 122 (route122_relief.py v7, Brennan 13:10 "Much better"):
  - a rock cell joined (through rebuilt rock) to a kept ridge stands as high as that ridge's top (15:13: ends taller
    than their ridge were nubs); any other stands one level (16 px) over the highest walkable ground nearest it (breadth first through rock);
    a ridge between two terraces stands a level over the upper one
  - its top is flat; where it meets a cell that is kept (walkable ground, or rock outside the region) its edge points
    ARE that cell's edge points, so no seam is left open
  - heights live on one lattice for the whole map (4 points a tile), so two rebuilt cells share their edge points
  - rock rises from the kept ground round it at most 4 px a lattice step every way: a ridge's flanks are slopes a
    tile across (the drawn flanks), not upright slabs (first try 14:2x: dark slab ends)
  - toward the camera (south) ground never drops more than 4 px a lattice step (16 px a row: an upright wall);
    steeper folds back over itself (the dark boxes on Route 122, 12:59)
  - the rebuilt cells' carved-tile cuts are dropped (their shapes were made for the old heights)
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

LAYOUT = 303          # LAYOUT_MT_PYRE_SUMMIT
W, H = 50, 37
ROCK = set(range(0x068, 0x07E)) | {0x089, 0x091, 0x0A9, 0x0BE, 0x0BF, 0x0D3, 0x0D4, 0x002}
# (0x0D3/0x0D4/0x002: the grass rims in the map's top corners, by the sea - a yellow block standing alone at 0 px
#  over the -64 px sea once the rock round it was rebuilt; Brennan 15:13 marked it)
# Brennan's 8 marks (14:04), as map cells, with a margin
REGIONS = [(0, 0, 6, 17), (3, 22, 8, 29), (18, 13, 21, 16), (25, 13, 28, 16), (32, 4, 46, 27)] + ([(0, 17, 5, 36)] if os.environ.get('SUMMIT_SW', 'raise') == 'flat' else [])
# rock held at one level (Brennan 17:25: the south-west corner's plates at the water's level read as an overhang)
FLATS = [((0, 17, 5, 36), -32)] if os.environ.get('SUMMIT_SW', 'raise') == 'flat' else []
# SUMMIT_SW=raise: keep the corner's own steps, only none lower than RAISE_TO px (no plates at the water)
RAISES = [((0, 17, 8, 36), -48)] if os.environ.get('SUMMIT_SW', 'raise') == 'raise' else []
LEVEL = 16
STEP = 4              # most px a lattice step may drop toward the camera


def main():
    path = sys.argv[1]
    regions = REGIONS
    if "--region" in sys.argv:
        a = list(map(int, sys.argv[sys.argv.index("--region") + 1:]))
        regions = [tuple(a[i:i + 4]) for i in range(0, len(a), 4)]
    raw = open(os.path.join(ROOT, "data/layouts/MtPyre_Summit/map.bin"), "rb").read()
    mt = struct.unpack("<%dH" % (len(raw) // 2), raw)
    rock = lambda x, y: (mt[y * W + x] & 0x3FF) in ROCK
    relief = vrf.parse(open(path, "rb").read())
    t = relief["layouts"][LAYOUT]
    cells = t["cells"]
    zero = [0] * 25
    cell = lambda x, y: cells.get((x, y), zero)
    inreg = lambda x, y: any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in regions)
    redo = {(x, y) for x in range(W) for y in range(H) if inreg(x, y) and rock(x, y)}

    # each rebuilt cell's level: a level over the highest walkable ground nearest it
    import collections
    near = {}
    dq = collections.deque()
    for (x, y) in redo:
        best = None
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                nx, ny = x + dx, y + dy
                if 0 <= nx < W and 0 <= ny < H and not rock(nx, ny):
                    h = cell(nx, ny)[12]
                    best = h if best is None else max(best, h)
        if best is not None:
            near[(x, y)] = best
            dq.append((x, y))
    while dq:
        c = dq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d = (c[0] + dx, c[1] + dy)
            if d in redo and d not in near:
                near[d] = near[c]
                dq.append(d)
    level = {c: near.get(c, cell(*c)[12]) + LEVEL for c in redo}
    # (15:13: a rebuilt end standing a level over its floor was taller than the kept ridge it ends - a nub on it. A
    # rebuilt cell joined to a kept ridge, through rebuilt rock, stands as high as that ridge's top instead.)
    ridge = {}
    dq = collections.deque()
    for (x, y) in redo:
        tops = [max(cell(x + dx, y + dy)) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                if 0 <= x + dx < W and 0 <= y + dy < H and rock(x + dx, y + dy) and (x + dx, y + dy) not in redo
                and (x + dx, y + dy) in cells]
        if tops:
            ridge[(x, y)] = max(tops)
            dq.append((x, y))
    while dq:
        c = dq.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d = (c[0] + dx, c[1] + dy)
            if d in redo and d not in ridge:
                ridge[d] = ridge[c]
                dq.append(d)
    # (17:25, the black band on the east side: a rebuilt rock joined to the edge's low flank sat UNDER the sand beside
    # it - a trench. Joined to a ridge or not, rock never stands lower than the walkable ground nearest it.)
    for c, h in ridge.items():
        level[c] = max(h, near[c]) if c in near else h
    # (17:25, the south-west corner: rock stepping down to the sea in rows of plates at the water's level, which read
    # as an overhang under the slab above. The corner is one rock shelf at the slab's level, its walls straight down
    # to the sea at the map's edges.)
    for (x0, y0, x1, y1), h in FLATS:
        for c in redo:
            if x0 <= c[0] <= x1 and y0 <= c[1] <= y1:
                level[c] = h

    # one lattice for the map: point (X, Y) = cell (X//4, Y//4)'s point (X%4, Y%4), shared on edges
    fixed, free = {}, {}
    for y in range(H):
        for x in range(W):
            for j in range(5):
                for i in range(5):
                    P = (4 * x + i, 4 * y + j)
                    if (x, y) in redo:
                        free[P] = max(free.get(P, -1 << 20), level[(x, y)])
                    elif (x, y) in cells or not (x, y) in redo:
                        v = cell(x, y)[j * 5 + i]
                        fixed[P] = max(fixed.get(P, -1 << 20), v) if P in fixed else v
    pts = {P: (fixed[P] if P in fixed else free[P]) for P in set(fixed) | set(free)}
    isfree = lambda P: P not in fixed
    # rock rises from the ground round it at most STEP a lattice step, every way (a ridge's flanks are the drawn
    # slopes, one tile across, as the drawing shows them - not upright slabs with the tile's dark outline stretched
    # down them): a distance transform from the kept points, run to a fixed point
    # (15:13, Brennan's marks on the ridge ends: the slopes all round made a ridge's end a pointed nub. A rock cell
    # slopes only ACROSS its ridge - the axis its rock neighbours do not run along; along the ridge its end is cut
    # square, as the kept ridges' ends are. A corner or junction cell, rock both ways, slopes both ways.)
    def run(x, y, dx, dy):
        n = 1
        for sgn in (1, -1):
            k = 1
            while 0 <= x + sgn * k * dx < W and 0 <= y + sgn * k * dy < H and rock(x + sgn * k * dx, y + sgn * k * dy):
                n += 1
                k += 1
        return n
    def axes(c):
        # a ridge runs the way its rock runs longest (a ridge is drawn 2-3 tiles thick: its end has rock on two sides
        # but runs long only one way); 4 tiles or more both ways is a corner or a junction
        ew, ns = run(*c, 1, 0) >= 4, run(*c, 0, 1) >= 4
        if ew and not ns:
            return {"ns"}
        if ns and not ew:
            return {"ew"}
        return {"ns", "ew"}
    pax = {}
    for (x, y) in redo:
        a = axes((x, y))
        for j in range(5):
            for i in range(5):
                pax.setdefault((4 * x + i, 4 * y + j), set()).update(a)
    changed = True
    while changed:
        changed = False
        for P in free:
            if not isfree(P):
                continue
            X, Y = P
            nb = ([(X + 1, Y), (X - 1, Y)] if "ew" in pax[P] else []) + ([(X, Y + 1), (X, Y - 1)] if "ns" in pax[P] else [])
            lim = min((pts[N] + STEP for N in nb if N in pts), default=pts[P])
            if pts[P] > lim:
                pts[P] = lim
                changed = True
    # toward the camera no steeper than STEP a lattice step: from the north down raise, from the south up lower
    for X in range(4 * W + 1):
        for Y in range(1, 4 * H + 1):
            P, Q = (X, Y), (X, Y - 1)
            if isfree(P) and pts[Q] - pts[P] > STEP:
                pts[P] = pts[Q] - STEP
        for Y in range(4 * H - 1, -1, -1):
            P, S = (X, Y), (X, Y + 1)
            if isfree(P) and pts[P] - pts[S] > STEP:
                pts[P] = pts[S] + STEP
    for (x, y) in redo:
        cells[(x, y)] = [int(round(pts[(4 * x + i, 4 * y + j)])) for j in range(5) for i in range(5)]
    dropped = [k for k in relief["cuts"] if k[0] == LAYOUT and (k[1], k[2]) in redo]
    for k in dropped:
        del relief["cuts"][k]
    for (x0, y0, x1, y1), lo in RAISES:
        for (x, y), g in list(cells.items()):
            if x0 <= x <= x1 and y0 <= y <= y1 and (x, y) not in redo and min(g) < lo:
                cells[(x, y)] = [max(lo, v) for v in g]
    t["flags"] &= ~0x4000
    open(path, "wb").write(vrf.pack(relief))
    print("LAYOUT_MT_PYRE_SUMMIT: %d rock cells rebuilt in %d regions, %d cuts dropped" % (len(redo), len(regions), len(dropped)))


if __name__ == "__main__":
    main()
