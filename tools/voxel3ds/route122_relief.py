#!/usr/bin/env python3
"""Route 122's Mt Pyre island raised (relief.bin, in place; layout 38).

usage: route122_relief.py RELIEF.bin

Brennan 2026-11-30 09:52 ("Mt pyre looked to be still 2D not 3D") and 11:07 (Route 122 picture, the island circled:
"This is 2D needs to be 3D"). Route 122 had no relief record at all: Emerald 3DS's generator leaves it out on purpose
(gen_voxel_relief.py DRAWN_EXCLUDED "route122": "Mt Pyre's island is a massif of one band tile: counted a level a band
it spikes"); forced through it (VOXEL_DRAWN_OK=route122) it gives a jagged massif with pits and a chasm at the door.
Here the island is read off its own drawing (General tileset mountain metatiles), column by column from the sea in
the south going north, the way a 45-degree drawing is built:
  face   (0x7A-0x7D front edge, 0x89/0x74 inner corners, 0x91/0x9F/0xA7 the door's face, 0xA9 cliff fill): a cliff
         drawn k cells tall rises k levels (FACE px each) from the ground in front of it
  top    (0x71 flat top, 0x73/0x75 west/east rims, 0x6B-0x6D back rims, 0xBE/0xBF): the level the last face reached;
         a top seen past a back rim (the ground behind a mesa's back edge) is a level lower
  shore and sea (everything else: water, Lilycove shore 0x220-0x239, the door's grass 0x001): level 0
A cell's 5x5 lattice runs between its corners; each corner is the lowest of what its four cells put there (as
island_relief.py), so rims between columns at different levels fall as short slopes.
"""
import json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

LAYOUT = 38           # LAYOUT_ROUTE122
FACE = 16             # px a face cell climbs (v1/v2: R122_COLUMNS=1)
TIER = int(os.environ.get('R122_TIER', '16'))   # px a ring climbs (v3)
FACES = {0x7A, 0x7B, 0x7C, 0x7D, 0x89, 0x74, 0x91, 0x9F, 0xA7, 0xA9}
TOPS = {0x71, 0x73, 0x75, 0x6B, 0x6C, 0x6D, 0xBE, 0xBF}
RIMS = {0x6B, 0x6C, 0x6D}


def build(entry):
    W, H = entry["width"], entry["height"]
    raw = open(os.path.join(ROOT, entry["blockdata_filepath"]), "rb").read()
    v = struct.unpack("<%dH" % (len(raw) // 2), raw)
    mt = lambda x, y: v[y * W + x] & 0x3FF
    n, s = {}, {}    # each cell's north and south edge heights, px
    for x in range(W):
        level, run, prev = 0, 0, None
        for y in range(H - 1, -1, -1):
            m = mt(x, y)
            if m in FACES:
                if run == 0:
                    foot = level
                s[(x, y)] = foot + FACE * run
                run += 1
                n[(x, y)] = foot + FACE * run
                level = n[(x, y)]
            elif m in TOPS:
                run = 0
                if prev in RIMS and m not in RIMS:
                    level = max(FACE, level - FACE)
                n[(x, y)] = s[(x, y)] = level
            else:
                run, level = 0, 0
                n[(x, y)] = s[(x, y)] = 0
            prev = m
    if os.environ.get("R122_V5", "1") == "1":
        # v5 (Brennan 11:4x: "I like the very first one we had. It just needs to be fixed" - it was "peaked too high"
        # and "slanted and smoothed out"): the first one's levels (the column scan above) with
        #   - lone columns evened out (3x3 median of each cell's level, twice: the pillars between columns go),
        #   - every height times SCALE (default 0.6: the peak at ~6 tiers instead of 11),
        #   - tops flat to within one lattice step of their edges, so each terrace reads as a shelf with a steep edge
        #     (the first one sloped across whole cells).
        import statistics
        SCALE = float(os.environ.get("R122_SCALE", "0.75"))
        lv = {c: (n[c] + s[c]) / 2.0 for c in n}
        for _ in range(2):
            lv = {(x, y): statistics.median(lv.get((x + i, y + j), 0) for i in (-1, 0, 1) for j in (-1, 0, 1))
                  if (x, y) in n and n[(x, y)] > 0 else lv[(x, y)] for (x, y) in lv}
        # v6 (Brennan 11:49: "I like it a little higher up but these portions don't look right. It should be stepped up
        # to look like the other side"): every row climbs from its shores to its highest cell in clean steps, as the
        # east side already did - from each end inward, a cell is never lower than the one before it (pits filled to a
        # shelf) and never more than one level (16 px) higher (spikes cut to a step).
        # v7 (Brennan 12:59: "These are still sticking out like pillars still wrong. Needs to be even around the whole
        # mountain"): the level is no longer read from the drawing's cliffs at all - it is the ring the cell sits in,
        # counted in from the shore all round (8-way, so the rings run straight along the sides and square at the
        # corners, as the east side was), one level a ring, up to the same peak. Every side climbs the same way.
        if os.environ.get("R122_RINGS", "1") == "1":
            import collections as _c
            land = {c for c in n if n[c] > 0 or s[c] > 0 or mt(*c) in FACES | TOPS}
            ring = {}
            dq = _c.deque()
            for c in land:
                if any((c[0] + i, c[1] + j) not in land for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    ring[c] = 1
                    dq.append(c)
            while dq:
                c = dq.popleft()
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        d = (c[0] + i, c[1] + j)
                        if d in land and d not in ring:
                            ring[d] = ring[c] + 1
                            dq.append(d)
            peak = max(lv.values())
            cap = int(os.environ.get("R122_RINGCAP", "0")) or int(round(peak / 16))
            lv = {c: (16 * min(ring[c], cap) if c in ring else 0) for c in lv}
        if os.environ.get("R122_ROWSTEP", "1") == "1":
            for y in range(H):
                xs = [x for x in range(W) if (x, y) in n and n[(x, y)] > 0]
                if not xs:
                    continue
                row = {x: lv[(x, y)] for x in range(min(xs) - 1, max(xs) + 2)}
                peak = max(xs, key=lambda x: row[x])
                for rng in (range(min(xs), peak + 1), range(max(xs), peak - 1, -1)):
                    prev = 0.0
                    for x in rng:
                        step = min(max(row[x], prev), prev + 16)
                        row[x] = prev = step
                for x in xs:
                    lv[(x, y)] = row[x]
            # (and every column the same from its south and north shores: no pit left between two higher rows)
            for x in range(W):
                ys = [y for y in range(H) if (x, y) in n and n[(x, y)] > 0]
                if not ys:
                    continue
                col = {y: lv[(x, y)] for y in ys}
                peak = max(ys, key=lambda y: col[y])
                for rng in (range(max(ys), peak - 1, -1), range(min(ys), peak + 1)):
                    prev = 0.0
                    for y in rng:
                        step = min(max(col[y], prev), prev + 16)
                        col[y] = prev = step
                for y in ys:
                    lv[(x, y)] = col[y]
        face = {c for c in n if mt(*c) in FACES}
        # (a drawn cliff cell is a wall from the ground in front of it, south, up to its own level - never deeper:
        # the first one's walls ran down past the shelf in front and left box-shaped pits)
        rings = os.environ.get("R122_RINGS", "1") == "1"
        if rings:
            # (v7: a drop toward the camera, south, has to take a whole row - the drawing lays a point h px up h/16
            # rows south, so 16 px of drop over one row is an upright wall and anything steeper folds back over
            # itself: the black boxes in the 12:59 picture were those folds' undersides. So each row edge is the
            # higher of the two cells meeting there and a cell slopes from its north edge to its south edge; east
            # and west, where nothing folds, a drop stays one lattice step wide)
            # (ground that is not mountain - the door's ledge, the shore - stays at 0 and is never pulled up: next
            # to it a mountain cell comes down to 0 itself, over its row on the north/south and in its last lattice
            # step east/west)
            landc = {c for c in n if lv[c] > 0}
            def edge(c, d):
                return SCALE * max(lv[c], lv[d]) if d in landc else 0.0
            nn = {c: (edge(c, (c[0], c[1] - 1)) if c in landc else 0.0) for c in n}
            ss = {c: (edge(c, (c[0], c[1] + 1)) if c in landc else 0.0) for c in n}
            # never more than 16 px of drop over a row going south (steeper folds): from the south up each column,
            # an edge is at most 16 px over the edge south of it
            for x in range(W):
                for y in range(H - 1, -1, -1):
                    c = (x, y)
                    if c in landc and nn[c] > ss[c] + 16:
                        nn[c] = ss[c] + 16
                        if (x, y - 1) in landc:
                            ss[(x, y - 1)] = nn[c]
        else:
            nn = {c: SCALE * lv[c] for c in n}
            ss = {c: SCALE * (min(lv[c], lv.get((c[0], c[1] + 1), 0)) if c in face else lv[c]) for c in n}
        def at(c, j):
            return nn[c] + (ss[c] - nn[c]) * j / 4.0 if c in nn else 0.0
        cells = {}
        for y in range(H):
            for x in range(W):
                g = []
                for j in range(5):
                    for i in range(5):
                        hs = [at((x, y), j)]
                        if i == 0: hs.append(at((x - 1, y), j))
                        if i == 4: hs.append(at((x + 1, y), j))
                        if j == 0: hs.append(at((x, y - 1), 4))
                        if j == 4: hs.append(at((x, y + 1), 0))
                        if i in (0, 4) and j in (0, 4):
                            hs.append(at((x + (1 if i else -1), y + (1 if j else -1)), 0 if j else 4))
                        if rings:
                            h0 = at((x, y), j)
                            for side, ii in (((x - 1, y), 0), ((x + 1, y), 4)):
                                if i == ii:
                                    h0 = max(h0, at(side, j)) if ((x, y) in landc and side in landc) else min(h0, at(side, j)) if (x, y) in landc else 0.0
                            g.append(int(round(h0)))
                            continue
                        g.append(int(round(min(hs))))
                if any(g):
                    cells[(x, y)] = g
        return cells
    if not os.environ.get("R122_COLUMNS"):
        # v3 (Brennan 11:33: "peaked too high ... Find a better way"): terraces by RING, as a tile-built mountain is
        # read - a cell's level is the fewest mesa edges crossed to reach it from the sea, from any side: north into a
        # front edge (0x7A-0x7D, 0x89, 0x74), east into a west rim (0x73), west into an east rim (0x75), south over a
        # back rim (0x6B-0x6D). Each edge is one TIER, its wall upright where it is drawn (a front edge cell rises a
        # whole tier over its own row); the cliff fill drawn under a front edge (0xA9, 0x91, 0x9F, 0xA7) is rocky
        # ground at the tier below - so a cliff drawn four cells tall is one tier, not four.
        import collections
        FRONT = {0x7A, 0x7B, 0x7C, 0x7D, 0x89, 0x74}
        island = {(x, y) for x in range(W) for y in range(H) if mt(x, y) in FACES | TOPS}
        def delta(a, b, dx, dy):
            ma, mb = mt(*a), mt(*b)
            if dy == -1:   # north
                return 1 if mb in FRONT else -1 if ma in RIMS and mb not in RIMS else 0
            if dy == 1:    # south
                return -1 if ma in FRONT else 1 if mb in RIMS and ma not in RIMS else 0
            if dx == 1:    # east
                return 1 if mb == 0x73 and ma != 0x73 else -1 if ma == 0x75 and mb != 0x75 else 0
            return 1 if mb == 0x75 and ma != 0x75 else -1 if ma == 0x73 and mb != 0x73 else 0
        # each cell takes the level of the first way the sea reaches it (breadth first: the nearest shore decides)
        lvl = {(x, y): 0 for x in range(W) for y in range(H) if (x, y) not in island}
        dq = collections.deque(lvl)
        while dq:
            c = dq.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                d = (c[0] + dx, c[1] + dy)
                if d in island and d not in lvl:
                    lvl[d] = max(0, lvl[c] + (delta(c, d, dx, dy) if c in island else
                                              (1 if (dy == -1 and mt(*d) in FRONT) or (dx == 1 and mt(*d) == 0x73)
                                               or (dx == -1 and mt(*d) == 0x75) or (dy == 1 and mt(*d) in RIMS) else 0)))
                    dq.append(d)
        # a natural mountain, not pillars (11:33): a level never stands more than one over the ground round it
        # (3x3 median, twice: lone spikes and pits go), and never more than one over the level a cell nearer the
        # sea has - so the terraces climb in rings to the peak, a ring a tier
        if not os.environ.get("R122_RAW"):
            for _ in range(2):
                new = {}
                for (x, y) in island:
                    ring = sorted(lvl.get((x + i, y + j), 0) for i in (-1, 0, 1) for j in (-1, 0, 1))
                    new[(x, y)] = ring[4]
                lvl.update(new)
            dist = {c: 0 for c in lvl if c not in island}
            dq = collections.deque(dist)
            while dq:
                c = dq.popleft()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    d = (c[0] + dx, c[1] + dy)
                    if d in island and d not in dist:
                        dist[d] = dist[c] + 1
                        dq.append(d)
            for c in island:
                lvl[c] = min(lvl[c], (dist.get(c, 0) + 1) // 2)
        n, s = {}, {}
        for c, L in lvl.items():
            if c not in island:
                n[c] = s[c] = 0
            elif mt(*c) in FRONT:
                n[c], s[c] = TIER * L, TIER * max(0, L - 1)
            else:
                n[c] = s[c] = TIER * L
    if os.environ.get("R122_SMOOTH"):      # v1 (2026-11-30 11:2x): corners the lowest of their cells - slopes
        corner = {}
        for (x, y) in n:
            for (cx, cy, h) in ((x, y, n[(x, y)]), (x + 1, y, n[(x, y)]), (x, y + 1, s[(x, y)]), (x + 1, y + 1, s[(x, y)])):
                corner[(cx, cy)] = min(corner.get((cx, cy), 1 << 20), h)
        cells = {}
        for y in range(H):
            for x in range(W):
                cor = [corner[(x, y)], corner[(x + 1, y)], corner[(x, y + 1)], corner[(x + 1, y + 1)]]
                g = [int(round((cor[0] * (1 - sx / 4) + cor[1] * sx / 4) * (1 - r / 4) + (cor[2] * (1 - sx / 4) + cor[3] * sx / 4) * r / 4))
                     for r in range(5) for sx in range(5)]
                if any(g):
                    cells[(x, y)] = g
        return cells
    # v2 (Brennan 11:33: "slanted and smoothed out ... not a natural forming mountain"): blocky terraces as the DS
    # games' tile-built mountains - every top flat at its own level right to its edges, every drop upright. A cell's
    # lattice row j runs from its north edge (j 0) to its south edge (j 4); the points on its edges are shared with
    # the next cell, so each takes the HIGHER of the cells meeting there and the drop falls inside the lower cell
    # within one lattice step (4 px): near upright, and no seam left open between cells.
    def row_h(c, j):
        return n[c] + (s[c] - n[c]) * j / 4.0 if c in n else 0
    cells = {}
    for y in range(H):
        for x in range(W):
            g = []
            for j in range(5):
                for i in range(5):
                    hs = [row_h((x, y), j)]
                    if i == 0:
                        hs.append(row_h((x - 1, y), j))
                    if i == 4:
                        hs.append(row_h((x + 1, y), j))
                    if j == 0:
                        hs.append(row_h((x, y - 1), 4))
                        if i == 0: hs.append(row_h((x - 1, y - 1), 4))
                        if i == 4: hs.append(row_h((x + 1, y - 1), 4))
                    if j == 4:
                        hs.append(row_h((x, y + 1), 0))
                        if i == 0: hs.append(row_h((x - 1, y + 1), 0))
                        if i == 4: hs.append(row_h((x + 1, y + 1), 0))
                    g.append(int(round(max(hs))))
            if any(g):
                cells[(x, y)] = g
    return cells


def main():
    relief = vrf.parse(open(sys.argv[1], "rb").read())
    LL = json.load(open(os.path.join(ROOT, "data/layouts/layouts.json")))["layouts"]
    entry = LL[LAYOUT - 1]
    assert entry["id"] == "LAYOUT_ROUTE122"
    t = relief["layouts"].setdefault(LAYOUT, {"w": entry["width"], "h": entry["height"], "flags": 0, "base": 0,
                                             "cells": {}})
    t["flags"] = (t["flags"] | vrf.DRAWN) & ~0x4000   # pack() picks 1- or 2-px units itself; drop a stale 2-px bit
    t["belt"] = 0
    t["cells"] = build(entry)
    top = max(max(g) for g in t["cells"].values())
    print("%s: %d cells lifted, top %d px" % (entry["id"], len(t["cells"]), top))
    open(sys.argv[1], "wb").write(vrf.pack(relief))


if __name__ == "__main__":
    main()
