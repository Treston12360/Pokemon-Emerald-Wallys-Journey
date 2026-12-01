#!/usr/bin/env python3
"""Line up the woods past a map's edge with the map's own trees (relief.bin edge fills) - Project QA D5.

usage: belt_align.py RELIEF.bin LAYOUT_DIR EDGE [--write] [--replace]
       belt_align.py RELIEF.bin --scan        (every outdoor map's every edge: where the woods are out of line)
       belt_align.py RELIEF.bin --fix-all     (--scan, then the fills for every edge it lists, written; run it after
                                               regenerating relief.bin - after safari_se_relief.py)
  LAYOUT_DIR  the layout's folder name under data/layouts (e.g. SafariZone_Southeast)
  EDGE        W, E, N or S
  --write     put the fills into RELIEF.bin (else only print them)
  --replace   drop the layout's existing fills on that edge first (else refuse when it has some)

Brennan 2026-12-01 07:03 (Safari Zone Southeast's east edge): "Make the trees on the left of the seam continue to the
right looking like they're all in a line naturally forming from left to right"; 08:37: "That looks much much better.
Keep how you fixed that incase there are others like this." This is that fix, for any map edge.

The woods past a map (the belt) are the map's border block - a 2x2 tree, [nw, ne, sw, se] - repeated, phased from the
map's corner (voxel_relief.c VoxelRelief_EdgeFillAt: index (lx & 1) | (ly & 1) << 1). Where the map's own trees end on
half a tree at its edge, or a row off the border's phase, the belt's trees stand out of line with the map's (and the
cut halves are drawn as small trees). For each cell along the edge whose metatile is one of the border block's four,
the fill past it is the same block shifted so that the belt's first cell is the other half of the map's tree (or the
next tree, beside a whole one): an edge fill record (no height of its own: the belt stands as it did) per run of rows
(columns) that shift alike. A cell that is not a tree part takes the shift of the cell it pairs with, else none.

Find the edges with tools/qa/beltline.py (a run with WJPC_TREE_DUMP=1); then run this, put the map in a test run, and
check beltline.py again. The game side - a tree the map's edge cuts drawn whole, belt trees casting - is in
voxel_tree.c / voxel_lighting.c and needs nothing per map. A map whose woods past the edge also need a height (Safari
Zone Southeast's low half) gets its own script with the heights: tools/voxel3ds/safari_se_relief.py.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

EDGES = {"W": 1, "E": 2, "N": 4, "S": 8}
# The large tree the woods past the maps are drawn with (voxel_tree.c VoxelTree_Part: the General's 1D4/1D5/1DC/1DD,
# parts 0 nw, 1 ne, 2 sw, 3 se) - the only 2x2 tree the region sweep's tree log found in them (2026-12-01; the
# tilesets' own woods, Fortree's and the like, are rows of trunks laid cell by cell and the small trees one cell).
LARGE = {0x1D4: 0, 0x1D5: 1, 0x1DC: 2, 0x1DD: 3}
# A map cell's part of a large tree: the General's whole table (voxel_tree.c VoxelTree_Part, primary metatiles) -
# the tree's halves over other ground (a wood's edge 1D6/1D7/1E4-1E7, under a small tree's canopy 1EC/1ED, staggered
# woods 1F2/1F3, in front of a fence 1FC/1FD) and the secret base's tree.
MAP_PART = {0x1D4: 0, 0x1D6: 0, 0x1D5: 1, 0x1D7: 1, 0x1DC: 2, 0x1DE: 2, 0x1E4: 2, 0x1E6: 2,
            0x1DD: 3, 0x1DF: 3, 0x1E5: 3, 0x1E7: 3, 0x1EC: 2, 0x1ED: 3, 0x1F3: 2, 0x1F2: 3, 0x1FC: 0, 0x1FD: 1,
            0x01E: 0, 0x01F: 1, 0x026: 2, 0x036: 2, 0x027: 3, 0x037: 3}


def layout_of(name):
    layouts = json.load(open(os.path.join(ROOT, "data", "layouts", "layouts.json")))["layouts"]
    for i, e in enumerate(layouts):
        if e and os.path.basename(os.path.dirname(e.get("blockdata_filepath", ""))) == name:
            return i + 1, e
    sys.exit("no layout %s" % name)


def words(path):
    raw = open(os.path.join(ROOT, path), "rb").read()
    return [v & 0x3FF for v in struct.unpack("<%dH" % (len(raw) // 2), raw)]


def wanted(edge, role):
    """The role (0 nw, 1 ne, 2 sw, 3 se) the belt's first cell takes beside a map cell of `role`."""
    col, row = role & 1, role >> 1
    if edge == "E":
        return (role | 1) if col == 0 else (role & 2)
    if edge == "W":
        return (role & 2) if col == 1 else (role | 1)
    if edge == "S":
        return (role | 2) if row == 0 else (role & 1)
    return (role & 1) if row == 1 else (role | 2)          # N


def fills(index, entry, edge, name=None):
    w, h = entry["width"], entry["height"]
    cells = words(entry["blockdata_filepath"])
    block = words(entry["border_filepath"])[:4]
    if sorted(LARGE.get(m, -1) for m in block) != [0, 1, 2, 3]:
        return []           # the border is not the large tree: nothing to line up
    of_part = {LARGE[m]: m for m in block}
    along = h if edge in "WE" else w
    # per cell along the edge: the shift (sx, sy) that puts the map tree's other half (or the next tree) past it
    want = []
    for a in range(along):
        if edge in "WE":
            mx, my = (w - 1 if edge == "E" else 0), a
            ax, ay = (w if edge == "E" else -1), a
        else:
            mx, my = a, (h - 1 if edge == "S" else 0)
            ax, ay = a, (h if edge == "S" else -1)
        m = cells[my * w + mx]
        if m not in MAP_PART:
            want.append(None)
            continue
        d = wanted(edge, MAP_PART[m])
        want.append(((ax & 1) ^ (d & 1), (ay & 1) ^ (d >> 1)))   # (the part at index i: i ^ (sx | sy << 1))
    # The woods' trees are two cells along the edge: the shift across it changes only between whole trees, never
    # inside one. A stretch ends at a connected map (no woods past it) or at a cell without a tree.
    across, phase = (0, 1) if edge in "WE" else (1, 0)
    covered = connected(name, entry, edge) if name else set()
    stretches, cur, gap = [], [], 0
    for a in range(along):
        if a in covered:
            if cur:
                stretches.append(cur)
            cur, gap = [], 0
            continue
        if want[a] is None:
            gap += 1
            if gap >= 1 and any(want[k] is not None for k in cur):
                stretches.append(cur)
                cur, gap = [], 0
        else:
            gap = 0
        cur.append(a)
    if cur:
        stretches.append(cur)
    shifts = [None] * along
    for run in stretches:
        # The phase ALONG the edge stays the border's own (0): changing it anywhere leaves a seam of half trees running
        # out through the woods - the 2x2 trees can't meet across it (tried 2026-12-01: Route 121's north, Petalburg's
        # south, Rustboro's east each got a line of cut trees). Only the shift ACROSS the edge changes, between rows
        # of trees (Safari SE's east edge: rows of woods offset like bricks, Brennan "much much better"). A tree whose
        # map half asks for the other phase along the edge is left as it is.
        ph = 0
        for k in run:
            if want[k] is None or want[k][phase] != ph or shifts[k] is not None:
                continue
            p0 = k - ((k - ph) & 1)          # the first cell of the whole tree k is in
            for q in (p0, p0 + 1):
                if 0 <= q < along and q not in covered and (shifts[q] is None):
                    t = [0, 0]
                    t[phase], t[across] = ph, want[k][across]
                    shifts[q] = tuple(t)
    # the cells with no tree of their own between stretches: the phase of the woods before them (else after), so the
    # woods past them stay whole trees - a phase change, where one is needed, falls at a stretch's first tree
    last = None
    for a in range(along):
        if a in covered:
            last = None
        elif shifts[a] is not None:
            last = shifts[a]
        elif last is not None:
            shifts[a] = last
    nxt = None
    for a in range(along - 1, -1, -1):
        if a in covered:
            nxt = None
        elif shifts[a] is not None:
            nxt = shifts[a]
        elif nxt is not None:
            shifts[a] = nxt
    out, a = [], 0
    while a < along:
        b = a
        while b + 1 < along and shifts[b + 1] == shifts[a]:
            b += 1
        if shifts[a] is None:
            a = b + 1
            continue
        sx, sy = shifts[a]
        perm = tuple(of_part[((i & 1) ^ sx) | (((i >> 1) ^ sy) << 1)] for i in range(4))
        if perm != tuple(block):
            out.append((index, EDGES[edge], 0, a, b, 0) + perm)
        a = b + 1
    return out


def connected(name, entry, edge):
    """Rows (columns) of the edge a connected map covers: no woods past them."""
    m = json.load(open(os.path.join(ROOT, "data", "maps", name, "map.json")))
    layouts = {e["id"]: e for e in json.load(open(os.path.join(ROOT, "data", "layouts", "layouts.json")))["layouts"] if e}
    want = {"E": "right", "W": "left", "N": "up", "S": "down"}[edge]
    covered = set()
    for c in m.get("connections") or []:
        if c["direction"] != want:
            continue
        other = json.load(open(os.path.join(ROOT, "data", "maps", map_dir(c["map"]), "map.json")))
        o = layouts[other["layout"]]
        span = o["height"] if edge in "WE" else o["width"]
        covered.update(range(c["offset"], c["offset"] + span))
    return covered


_DIRS = None


def map_dir(map_id):
    global _DIRS
    if _DIRS is None:
        _DIRS = {}
        for d in os.listdir(os.path.join(ROOT, "data", "maps")):
            f = os.path.join(ROOT, "data", "maps", d, "map.json")
            if os.path.exists(f):
                _DIRS[json.load(open(f))["id"]] = d
    return _DIRS[map_id]


def scan(relief_path):
    """Every outdoor map's edges whose woods (the large tree border) stand out of line with its trees, as the game
    lays them now (its border block, or the edge fills already in relief.bin)."""
    r = vrf.parse(open(relief_path, "rb").read())
    layouts = json.load(open(os.path.join(ROOT, "data", "layouts", "layouts.json")))["layouts"]
    index_of = {e["id"]: i + 1 for i, e in enumerate(layouts) if e}
    seen, found, left = set(), [], []
    for d in sorted(os.listdir(os.path.join(ROOT, "data", "maps"))):
        f = os.path.join(ROOT, "data", "maps", d, "map.json")
        if not os.path.exists(f):
            continue
        m = json.load(open(f))
        if m.get("map_type") not in ("MAP_TYPE_ROUTE", "MAP_TYPE_OCEAN_ROUTE", "MAP_TYPE_TOWN", "MAP_TYPE_CITY"):
            continue
        index = index_of[m["layout"]]
        entry = layouts[index - 1]
        if index in seen:
            continue
        seen.add(index)
        block = words(entry["border_filepath"])[:4]
        if sorted(LARGE.get(b, -1) for b in block) != [0, 1, 2, 3]:
            continue
        of_part = {LARGE[b]: b for b in block}
        cells = words(entry["blockdata_filepath"])
        w, h = entry["width"], entry["height"]
        for edge in "WENS":
            covered = connected(d, entry, edge)
            bad, stuck = [], []
            for a in range(h if edge in "WE" else w):
                if a in covered:
                    continue
                if edge in "WE":
                    mx, my, ax, ay = (w - 1 if edge == "E" else 0), a, (w if edge == "E" else -1), a
                else:
                    mx, my, ax, ay = a, (h - 1 if edge == "S" else 0), a, (h if edge == "S" else -1)
                mt = cells[my * w + mx]
                if mt not in MAP_PART:
                    continue
                want = of_part[wanted(edge, MAP_PART[mt])]
                i = (ax & 1) | ((ay & 1) << 1)
                got = block[i]
                for e in r["edges"]:
                    if e[0] == index and e[1] == EDGES[edge] and (e[3] < 0 or e[3] <= a <= e[4]):
                        got = e[6 + i]
                        break
                if got not in LARGE:
                    continue        # a fill of something else here on purpose (Rustboro's sea): not woods
                if got != want:
                    # (fixable only when the phase along the edge is already the border's: see fills)
                    d_ = wanted(edge, MAP_PART[mt])
                    along_ok = ((ay & 1) ^ (d_ >> 1)) == 0 if edge in "WE" else ((ax & 1) ^ (d_ & 1)) == 0
                    # (and a row off only matters where the map's tree is cut by the edge - its other half past it;
                    # a whole tree beside woods a row off is only rows offset like bricks)
                    part = MAP_PART[mt]
                    cut = {"E": part & 1 == 0, "W": part & 1 == 1, "S": part >> 1 == 0, "N": part >> 1 == 1}[edge]
                    if along_ok:
                        bad.append(a)
                    elif cut:
                        stuck.append(a)
            if bad:
                found.append((d, index, edge, bad))
            if stuck:
                left.append((d, index, edge, stuck))
    for d, index, edge, bad in found:
        print("%-34s layout %3d edge %s: %2d cells out of line (rows/columns %s)" % (d, index, edge, len(bad), runs(bad)))
    print("edges out of line (fixable): %d" % len(found))
    for d, index, edge, bad in left:
        print("  (left: %-26s edge %s: %2d cells trees cut by the edge, the woods past them a row/column off along it - no fill meets them, %s)"
              % (d, edge, len(bad), runs(bad)))
    return found


def runs(v):
    out, a = [], 0
    while a < len(v):
        b = a
        while b + 1 < len(v) and v[b + 1] == v[b] + 1:
            b += 1
        out.append("%d-%d" % (v[a], v[b]) if b > a else "%d" % v[a])
        a = b + 1
    return ",".join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if ("--scan" in sys.argv or "--fix-all" in sys.argv) and len(args) == 1:
        found = scan(args[0])
        if "--fix-all" in sys.argv:
            r = vrf.parse(open(args[0], "rb").read())
            for d, index, edge, bad in found:
                entry = json.load(open(os.path.join(ROOT, "data", "layouts", "layouts.json")))["layouts"][index - 1]
                if any(e[0] == index and e[1] == EDGES[edge] for e in r["edges"]):
                    print("%s edge %s: has fills of its own - left for a hand look" % (d, edge))
                    continue
                r["edges"] += fills(index, entry, edge, d)
            open(args[0], "wb").write(vrf.pack(r))
            print("after:")
            scan(args[0])
        return
    if len(args) != 3 or args[2] not in EDGES:
        sys.exit(__doc__)
    relief_path, name, edge = args
    index, entry = layout_of(name)
    new = fills(index, entry, edge, name)
    for f in new:
        print("fill layout %d edge %s rows/columns %d-%d block %s" % (f[0], edge, f[3], f[4], [hex(m) for m in f[6:]]))
    if not new:
        print("layout %d edge %s: the woods already line up (no fill needed)" % (index, edge))
    if "--write" not in sys.argv:
        return
    r = vrf.parse(open(relief_path, "rb").read())
    old = [e for e in r["edges"] if e[0] == index and e[1] == EDGES[edge]]
    if old and "--replace" not in sys.argv:
        sys.exit("layout %d edge %s already has fills %s: --replace to drop them (keep any heights by hand)" % (index, edge, old))
    r["edges"] = [e for e in r["edges"] if e not in old] + new
    open(relief_path, "wb").write(vrf.pack(r))
    print("written to %s" % relief_path)


if __name__ == "__main__":
    main()
