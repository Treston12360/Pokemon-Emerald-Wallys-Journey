#!/usr/bin/env python3
"""A cave's rock raised into walls over its floor (the Cave tileset's caves), in place in relief.bin.

Wally's Journey, Brennan 2026-11-24 10:50: "Stairs, ladders, pokeballs in caves should be 3D" - and, asked how (the
caves were flat, their cliffs only painted on the floor): "Raise the cliffs". The way Fiery Path was raised
(fiery_path_relief.py, 2026-11-22), read here off the map's own collision instead of a list of rock tiles:

  floor  every cell the player can stand on (collision 0), and the cells of the floor's own details (the rocks,
         crystals, stalagmites and ladders that stand as models: cave_detail_spec.py)          level 0
  face   a blocked cell with the floor straight south of it: the rock's face, drawn toward the floor - a slope FACE px
         over the cell from the floor to the rock top (voxel_relief.h: a point stands as far south as it is high,
         so that is an upright wall at the floor's edge, its drawing standing on it)
  top    every other blocked cell: flat at the rock's height, filled smoothly between the faces' tops and the belt
         at the map's edge; where it meets the floor west, east or south with no face between it drops to the floor
         in that edge (as Fiery Path's)
The map's west, east and south edges come down to the floor's level at the edge (nothing beyond: a raised edge stood
a tall stretched cut face along them).

Brennan 2026-11-24 12:39 (the test on Victory Road B1F): "Do all caves this way, but fix the dark shadows that show and
keep the textures the same". Done 2026-11-24 for (layout ids):
  Cave tileset: 420 281 401 400 158 162 157 159 160 161 131 389 132 133 134 288 280 413 407 311 147 148 149 150 151
                152 155 156 304 284 168 169 164 328 165 167 166 320 409 408 163 285 286
  Meteor Falls: 126 127 128 431 (125 already had its own relief, kept)   Navel Rock: 422-428
  Seafloor Cavern rooms 6-7 (Pacifidlog tileset): 153 154                 Magma Hideout: 336-341 379 380
  (Fiery Path 293 and Rusturf Tunnel 129 had relief already.)
Floors stand at their elevation's level (Shoal Cave's upper floors a rock's height up per elevation; a face rises a rock's
height over the floor at its foot); a rock top dropping to the floor beside it drops to that floor's height; two rock
cells meet at the same heights along their shared edge (else the renderer stood a stretched dark wall in the step).
And the renderer: a cave's ground is lit as its floor whatever way it faces, and casts no sun shadow (voxel_gl.c
BuildFinish, voxel_lighting.c VoxelLighting_Sample) - so its walls carry the drawing's own colours.
usage: cave_relief.py RELIEF.bin LAYOUT_ID [LAYOUT_ID ...] [--face 16] [--belt 24] [--edge-floor]
(2026-12-03, Project QA: Magma Hideout 336-341 379 380 made with --edge-floor, its stairs in STAIRS_BY_SET, its
doorways part of the face (DOORS_BY_SET); then tools/voxel3ds/flatten_model_floors.py for its machines.)
Needs 3ds_port/scripts (voxel_relief_fixes).
"""
import argparse, json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "3ds_port", "scripts"))
import voxel_relief_fixes as vrf  # noqa: E402

# the floor's details standing as models (cave_detail_spec.py): floor under them
DETAILS = {0x202, 0x203, 0x250, 0x262, 0x266, 0x330, 0x2D5, 0x35A, 0x21F, 0x227, 0x31F, 0x326, 0x348, 0x34D, 0x34E,
           0x217, 0x37F, 0x35B}


# the flights of stairs, by secondary tile set (the Cave tileset's rock and Shoal Cave's ice; Meteor Falls'; Navel
# Rock's, and its sideways flight 0x37B)
STAIRS_BY_SET = {"gTileset_Cave": {0x204, 0x363}, "gTileset_MeteorFalls": {0x202},
                 "gTileset_NavelRock": {0x204, 0x37B},
                 # (Project QA 2026-12-03, Brennan's review "stairs not 3D": Magma Hideout's yellow-edged flights and
                 # 1F's grey General one - rerun for 336-341 379 380)
                 "gTileset_Lavaridge": {0x2AF, 0x0AF, 0x0CF}}
STAIRS = STAIRS_BY_SET["gTileset_Cave"]
# (Project QA 2026-12-03, Brennan's review part 2, Granite Cave B1F: "A" - its sandy slope (0x0E8, rows 9-10) made 3D.
# The floors either side were one level - the slope the only way between them (the north part reached by its ladders
# from B2F) - so the slope is a flight here: the north part a rock's height up, the slope a ramp down to the south.
# voxel_relief.c lays no steps on it (not a stair tile): a slope. Rerun for 133 only.)
STAIRS_BY_LAYOUT = {133: {0x0E8}}

# Project QA 2026-12-03 (Brennan, the fixes page, Magma Hideout: "Fix door it's scrunched down", "Entrance is scrunched
# down"): a doorway drawn in the rock's face, its arch (top) and its opening (bottom, the warp) - both passable, so
# they were floor: the door lay flat in a notch at the floor's height. They are the rock's face now: the opening the
# face standing over the floor in front of it, the arch the rock over it. (--doors-flat: as before)
DOORS_BY_SET = {"gTileset_Lavaridge": {0x256, 0x25E}}
EDGE_DROP = False   # (--edge-drop, main)
FLAT_TOPS = False   # (--flat-tops, main)


def cave_levels(W, H, mt, elev, kind, face_px, stairs_set=None):
    """Brennan 2026-11-24 13:14 (Shoal Cave: "The stairs ... don't look 3D ... there is no pathing to go up or down
    them"): a floor's height from how it is reached, not from its elevation number. Shoal Cave's elevations are not
    in height order (its stairs join floors of the same number, 3 to 3, 4 to 4), so floors stood at heights their
    stairs did not climb between - flat stairs, a cliff where the path went on. Here the floor is cut into the
    regions a player walks without stairs (a bridge belongs to the floor at its ends); every flight of stairs (STAIRS)
    lifts the region at its top a rock's height over the region at its foot; a region beside a bridge's length (the
    floor it crosses) is a rock's height under the bridge. Worked out from the largest region at 0, then the lowest
    set to 0. Returns the floor cells' heights (stairs: None) and, for a flight with rock at its foot, the heights of
    its foot's corners."""
    P = {c for c, k in kind.items() if k == "F"}
    stairs = {c for c in P if mt[c[1] * W + c[0]] in (stairs_set or STAIRS)}
    e = {c: elev[c[1] * W + c[0]] for c in P}
    # a bridge's cells (15) take the elevation at their ends
    seen = set()
    for c in P:
        if e[c] != 15 or c in seen:
            continue
        group, todo = [], [c]
        seen.add(c)
        while todo:
            q = todo.pop()
            group.append(q)
            for n in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                if n in P and e[n] == 15 and n not in seen:
                    seen.add(n)
                    todo.append(n)
        xs, ys = [q[0] for q in group], [q[1] for q in group]
        wide = max(xs) - min(xs) >= max(ys) - min(ys)
        ends = [e[n] for q in group for n in (((q[0] - 1, q[1]), (q[0] + 1, q[1])) if wide else
                                               ((q[0], q[1] - 1), (q[0], q[1] + 1)))
                if n in P and e[n] not in (15,) and n not in stairs]
        ev = max(set(ends), key=ends.count) if ends else 0
        for q in group:
            e[q] = ev
            e[("bridge", q)] = wide
    parent = {c: c for c in P if c not in stairs}

    def find(c):
        while parent[c] != c:
            parent[c] = parent[parent[c]]
            c = parent[c]
        return c
    for c in parent:
        for n in ((c[0] + 1, c[1]), (c[0], c[1] + 1)):
            if n in parent and (e[c] == e[n] or e[c] == 0 or e[n] == 0):
                parent[find(c)] = find(n)
    regions = {}
    for c in parent:
        regions.setdefault(find(c), []).append(c)
    # constraints: (region a, region b, h(a) - h(b))
    edges = []
    runs = []
    for c in stairs:
        if (c[0], c[1] - 1) in stairs:
            continue
        run = [c]
        while (run[-1][0], run[-1][1] + 1) in stairs:
            run.append((run[-1][0], run[-1][1] + 1))
        north, south = (c[0], c[1] - 1), (run[-1][0], run[-1][1] + 1)
        runs.append((run, north, south))
        # (a rock's height for each cell of the flight: Artisan Cave's three-cell flight climbs three - its drawn
        # face is three cells tall)
        if north in parent and south in parent:
            edges.append((find(north), find(south), face_px * len(run)))
    n_stair_edges = len(edges)
    for c in parent:
        if ("bridge", c) not in e:
            continue
        side = ((c[0], c[1] - 1), (c[0], c[1] + 1)) if e[("bridge", c)] else ((c[0] - 1, c[1]), (c[0] + 1, c[1]))
        for n in side:
            if n in parent and ("bridge", n) not in e and find(n) != find(c):
                edges.append((find(c), find(n), face_px))
    # the stairs first (they are how the player goes up and down); a bridge's "over the floor it crosses" only for
    # the floors no stairs placed (Shoal Cave's sand under its long bridge is where its stairs climb from: level)
    h = {}
    for group in (edges[:n_stair_edges], edges):
        adj = {}
        for a, b, d in group:
            adj.setdefault(a, []).append((b, -d))
            adj.setdefault(b, []).append((a, d))
        for r in sorted(regions, key=lambda r: (r not in h, -len(regions[r]))):
            if r in h and group is edges:
                todo = [r]
            elif r in h:
                continue
            else:
                if group is not edges and r not in adj:
                    continue
                h[r] = 0
                todo = [r]
            while todo:
                q = todo.pop()
                for n, d in adj.get(q, ()):
                    # (d: h(n) - h(q))
                    if n not in h:
                        h[n] = h[q] + d
                        todo.append(n)
    for r in regions:
        h.setdefault(r, 0)
    for a, b, d in edges[:n_stair_edges]:
        if h[a] - h[b] != d:
            print("   (stairs between floors %s and %s: %d px, not %d)" % (a, b, h[a] - h[b], d))
    low = min(h.values()) if h else 0
    base = {}
    for r, cells in regions.items():
        for c in cells:
            base[c] = h[r] - low
    for c in stairs:
        base[c] = None
    # a flight with no floor at its foot: its foot a rock's height under its top
    stair_south = {}
    for run, north, south in runs:
        if north in base and base[north] is not None and south not in parent:
            for cx in (south[0], south[0] + 1):
                stair_south[(cx, south[1])] = max(0, base[north] - face_px * len(run))
    return base, stair_south


def build(entry, face_px, belt_px, edge_floor=False, doors_flat=False):
    W, H = entry["width"], entry["height"]
    raw = open(os.path.join(ROOT, entry["blockdata_filepath"]), "rb").read()
    v = struct.unpack("<%dH" % (len(raw) // 2), raw)
    mt = [x & 0x3FF for x in v]
    blocked = [(x >> 10) & 3 != 0 for x in v]
    elev = [(x >> 12) & 0xF for x in v]
    cave_set = entry["secondary_tileset"] == "gTileset_Cave"   # (DETAILS are its metatiles)
    kind, base = {}, {}
    # the floor's levels, from the map's own elevations: the lowest floor (3 in most caves; water is 1) at 0, each
    # elevation above it a rock's height higher (Shoal Cave's upper floors, 4 and 5); a bridge (15) at one rock's
    # height over the floor it spans; stairs (0, joining two levels) climb between them (None: worked out below)
    lows = [e for i, e in enumerate(elev) if not blocked[i] and 3 <= e <= 14]
    low = min(lows) if lows else 3

    def level(e):
        if e == 15:
            return face_px
        return max(0, e - low) * face_px if e >= 3 else 0
    for y in range(H):
        for x in range(W):
            i = y * W + x
            kind[(x, y)] = "F" if (not blocked[i] or (mt[i] in DETAILS and cave_set)) else "T"
            if not doors_flat and mt[i] in DOORS_BY_SET.get(entry["secondary_tileset"], ()):
                kind[(x, y)] = "T"
            if kind[(x, y)] == "F":
                base[(x, y)] = None if (elev[i] == 0 and not blocked[i]) else level(elev[i])
    if entry["secondary_tileset"] in STAIRS_BY_SET:
        base, stair_south = cave_levels(W, H, mt, elev, kind, face_px, STAIRS_BY_SET[entry["secondary_tileset"]]
                                        | STAIRS_BY_LAYOUT.get(vrf.layout_index(entry["id"]), set()))
    else:
        stair_south = {}
    for (x, y), k in list(kind.items()):
        if k == "T" and kind.get((x, y + 1)) == "F":
            kind[(x, y)] = "A"
    top_floor = max([b for b in base.values() if b is not None] + [0])
    belt_px = max(belt_px, top_floor + 8)

    def touching(i, j):
        return [(x, y) for x in (i - 1, i) for y in (j - 1, j) if (x, y) in kind]

    top, floor_c, fh = {}, set(), {}
    face_top, side_edge = set(), []
    # (Project QA 2026-12-03, Brennan on the fixes page, Magma Hideout 2F room 3: "Fix the right side." - with
    # --edge-floor the west and east edges stood a rock over the floor nearest them, and where that floor was a low
    # one the rock tops fell into a pit along the edge, the terraces round the room's upper floors cut off. Those
    # edges now go on at the height of the nearest rock face along their row (the terrace they meet); --edge-drop:
    # as before)
    edge_drop = EDGE_DROP

    def near_floor(i, j):
        """the height of the floor nearest lattice point (i, j) (its known floor cells), 0 if none"""
        best, bd = 0, None
        for (x, y), b in base.items():
            if b is None:
                continue
            d = (x + 0.5 - i) ** 2 + (y + 0.5 - j) ** 2
            if bd is None or d < bd:
                best, bd = b, d
        return best
    for i in range(W + 1):
        for j in range(H + 1):
            t = touching(i, j)
            if any(kind[c] == "F" for c in t):
                floor_c.add((i, j))
                known = [base[c] for c in t if kind[c] == "F" and base[c] is not None]
                if known:
                    fh[(i, j)] = max(known)
            faces = [c for c in t if kind[c] == "A"]
            if faces:
                # a face rises a rock's height over the floor at its foot
                top[(i, j)] = face_px + max((base.get((c[0], c[1] + 1)) or 0) for c in faces)
                face_top.add((i, j))
            elif FLAT_TOPS and j == 0:
                pass   # (--flat-tops: the north edge lies at the rock's own height too - the belt's stood spikes)
            elif j == 0 or (not edge_floor and (i in (0, W) or j == H)):
                top[(i, j)] = belt_px
            elif i in (0, W) and not edge_drop:
                side_edge.append((i, j))
            elif i in (0, W) or j == H:
                # (--edge-floor: the west, east and south edges a rock's height over the floor nearest them, not at
                # the belt's height - the belt is the highest floor's plus 8, and in a tall cave (Magma Hideout's
                # floors climb up to 9 rocks by their stairs) every rock toward those edges rose with it: towering
                # rocks in front of the floors, spikes at the corners, a stretched skirt along the south edge)
                top[(i, j)] = face_px + near_floor(i, j)
    for (i, j) in side_edge:
        step = 1 if i == 0 else -1
        k = i + step
        while 0 <= k <= W and (k, j) not in face_top:
            k += step
        top[(i, j)] = top[(k, j)] if 0 <= k <= W else face_px + near_floor(i, j)
    free = [(i, j) for i in range(W + 1) for j in range(H + 1) if (i, j) not in top]
    val = dict(top)
    for c in free:
        val[c] = belt_px
    if FLAT_TOPS and face_top:
        # (Project QA Change 11, Brennan 2026-12-14, Meteor Falls 1F 2R: "all of this looks sloped in it should not
        # be", "all caved in needs to not be"; B1F 1R: "caved in should not be"): the rock's top between its faces
        # was smoothed from each face's top to the belt's height and to the other faces' - every top a slope, the
        # rock leaning in over the floor. With --flat-tops a top lies flat at the height of the face nearest it (a
        # tie: the higher), a level step where two faces' tops differ.
        dist = {c: 0 for c in face_top}
        for c in face_top:
            val[c] = top[c]
        frontier = sorted(face_top)
        free_set = set(free)
        while frontier:
            nxt = {}
            for (i, j) in frontier:
                for n in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
                    if n in free_set and n not in dist:
                        nxt[n] = max(nxt.get(n, -1 << 30), val[(i, j)])
            for n, v in nxt.items():
                dist[n] = 1
                val[n] = v
            frontier = list(nxt)
        for c in free:
            if c not in dist:
                val[c] = belt_px
    else:
        for _ in range(300):
            for (i, j) in free:
                nb = [val[n] for n in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if n in val]
                val[(i, j)] = sum(nb) / len(nb)

    # a flight of stairs with no floor at its foot (Shoal Cave's, down into the rock): its foot a rock's height down
    for c, h in stair_south.items():
        fh[c] = h
    # the stairs' corners: between the floor's and the bridge's, smoothly
    stair = [c for c in floor_c if c not in fh]
    for c in stair:
        fh[c] = 0.0
    for _ in range(300):
        for (i, j) in stair:
            nb = [fh[n] for n in ((i, j - 1), (i, j + 1)) if n in fh]
            fh[(i, j)] = sum(nb) / len(nb) if nb else 0.0

    def floor_h(c):
        return fh.get(c, 0)

    def lattice(cor):
        return [(cor[0] * (1 - s / 4.0) + cor[1] * s / 4.0) * (1 - r / 4.0)
                + (cor[2] * (1 - s / 4.0) + cor[3] * s / 4.0) * r / 4.0 for r in range(5) for s in range(5)]

    def is_floor(c):
        return kind.get(c) == "F"

    def floor_at(x, y, s, r):
        """the floor's height at point (s, r) of cell (x, y)'s edge, from the floor cell(s) beside it"""
        hs = []
        for (nx, ny, ns, nr) in ((x - 1, y, s + 4, r), (x + 1, y, s - 4, r), (x, y - 1, s, r + 4), (x, y + 1, s, r - 4),
                                 (x - 1, y - 1, s + 4, r + 4), (x + 1, y - 1, s - 4, r + 4),
                                 (x - 1, y + 1, s + 4, r - 4), (x + 1, y + 1, s - 4, r - 4)):
            if is_floor((nx, ny)) and 0 <= ns <= 4 and 0 <= nr <= 4:
                cor = [floor_h(c) for c in ((nx, ny), (nx + 1, ny), (nx, ny + 1), (nx + 1, ny + 1))]
                hs.append(lattice(cor)[nr * 5 + ns])
        return min(hs) if hs else 0

    cells = {}
    for (x, y), k in kind.items():
        corners = ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
        if k == "F":
            g = lattice([floor_h(c) for c in corners])
        elif k == "A":
            g = lattice([floor_h(c) if c in floor_c else val[c] for c in corners])
        else:
            side = is_floor((x - 1, y)) or is_floor((x + 1, y))
            if side:
                g = lattice([floor_h(c) if (c in floor_c and c[0] != x + (0 if is_floor((x + 1, y)) else 1)) else val[c]
                             for c in corners])
            else:
                g = lattice([val[c] for c in corners])
            for r in range(5):
                for s in range(5):
                    down = ((s == 0 and is_floor((x - 1, y))) or (s == 4 and is_floor((x + 1, y)))
                            or (r == 4 and is_floor((x, y + 1)))
                            or (s in (0, 4) and r in (0, 4) and any(
                                kind.get((cx, cy)) == "F" and cy >= y
                                for cx in (x + s // 4 - 1, x + s // 4) for cy in (y + r // 4 - 1, y + r // 4))))
                    if down:
                        g[r * 5 + s] = min(g[r * 5 + s], floor_at(x, y, s, r))
            if FLAT_TOPS:
                # (Change 11: a rock cell with the floor west or east of it, or on a diagonal, sloped from its top
                # down to the floor right across the cell - the rock leaning in. Its inner points stand at its top,
                # the drop in the cell's last quarter, toward the floor)
                for r in range(5):
                    m = max(g[r * 5:(r + 1) * 5])
                    for s in range(1, 4):
                        g[r * 5 + s] = m
            for (dx, dy) in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                n = (x + dx, y + dy)
                if kind.get(n) != "A":
                    continue
                fc = lattice([floor_h(c) if c in floor_c else val[c]
                              for c in (n, (n[0] + 1, n[1]), (n[0], n[1] + 1), (n[0] + 1, n[1] + 1))])
                for kk in range(5):
                    r, s = {(-1, 0): (kk, 0), (1, 0): (kk, 4), (0, -1): (0, kk), (0, 1): (4, kk)}[(dx, dy)]
                    rn, sn = {(-1, 0): (kk, 4), (1, 0): (kk, 0), (0, -1): (4, kk), (0, 1): (0, kk)}[(dx, dy)]
                    g[r * 5 + s] = fc[rn * 5 + sn]
        # the map's west, east and south edges: down to the floor's level at the edge itself - there is nothing
        # beyond (a cave's black), and a raised edge stood a tall cut face of the rock's drawing, stretched, along
        # them (the north edge rises behind, never seen). (--flat-tops, Change 11: the edges keep the rock's height -
        # dropped, the flat rock ended at each edge in a slope down to the floor: the spikes at the north corners,
        # a pale slanted plane down the west and east sides)
        if k != "F":
            for r in range(5):
                for s in range(5):
                    if (not FLAT_TOPS and ((x == 0 and s == 0) or (x == W - 1 and s == 4))) or (y == H - 1 and r == 4):
                        g[r * 5 + s] = near_floor(x + s / 4.0, y + r / 4.0) if edge_floor else 0
        cells[(x, y)] = [int(round(h)) for h in g]
    # two rock cells side by side meet at the same heights along their shared edge (the lower of the two): where
    # they did not (a top sloping down to the floor beside it, next to a face or a top that did not) the renderer
    # stood a wall in the step between them, its drawing stretched dark - the "dark shadows" at the rock's corners
    low = {}
    for (x, y), k in kind.items():
        if k == "F":
            continue
        g = cells[(x, y)]
        for r in range(5):
            for s in range(5):
                key = (4 * x + s, 4 * y + r)
                low[key] = min(low.get(key, 1 << 30), g[r * 5 + s])
    for (x, y), k in kind.items():
        if k == "F":
            continue
        g = cells[(x, y)]
        for r in (0, 4):
            for s in range(5):
                g[r * 5 + s] = low[(4 * x + s, 4 * y + r)]
        for s in (0, 4):
            for r in range(5):
                g[r * 5 + s] = low[(4 * x + s, 4 * y + r)]
    return cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("relief")
    ap.add_argument("layouts", type=int, nargs="+")
    ap.add_argument("--face", type=int, default=16)
    ap.add_argument("--belt", type=int, default=24)
    ap.add_argument("--edge-floor", action="store_true",
                    help="west/east/south edges at the floor nearest them, not the belt / 0 (tall caves: Magma Hideout)")
    ap.add_argument("--doors-flat", action="store_true", help="doorways in the rock's face as floor (before 12-03)")
    ap.add_argument("--edge-drop", action="store_true",
                    help="with --edge-floor, west/east edges a rock over the nearest floor (before 12-03)")
    ap.add_argument("--flat-tops", action="store_true",
                    help="the rock's tops flat at the nearest face's top, not smoothed (Change 11, Meteor Falls)")
    a = ap.parse_args()
    global EDGE_DROP, FLAT_TOPS
    EDGE_DROP = a.edge_drop
    FLAT_TOPS = a.flat_tops
    LL = json.load(open(os.path.join(ROOT, "data/layouts/layouts.json")))["layouts"]
    relief = vrf.parse(open(a.relief, "rb").read())
    for lid in a.layouts:
        entry = LL[lid - 1]
        cells = build(entry, a.face, a.belt, a.edge_floor, a.doors_flat)
        index = vrf.layout_index(entry["id"])
        assert index == lid, (index, lid)
        t = relief["layouts"].setdefault(index, {"w": entry["width"], "h": entry["height"], "flags": 0, "base": 0,
                                                "cells": {}})
        t["flags"] |= vrf.DRAWN
        t["belt"] = a.belt // 16
        t["cells"] = {c: g for c, g in cells.items() if any(g)}
        print("%s: %d cells lifted" % (entry["id"], len(t["cells"])))
    open(a.relief, "wb").write(vrf.pack(relief))


if __name__ == "__main__":
    main()
