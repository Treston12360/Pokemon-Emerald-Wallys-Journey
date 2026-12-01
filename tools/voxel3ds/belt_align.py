#!/usr/bin/env python3
"""Line up the woods past a map's edge with the map's own trees (relief.bin edge fills) - Project QA D5.

usage: belt_align.py RELIEF.bin LAYOUT_DIR EDGE [--write] [--replace]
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
(columns) that shift alike. A cell that is not one of the four takes the shift of the cell it pairs with, else none.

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


def fills(index, entry, edge):
    w, h = entry["width"], entry["height"]
    cells = words(entry["blockdata_filepath"])
    block = words(entry["border_filepath"])[:4]
    along = h if edge in "WE" else w
    shifts = []
    for a in range(along):
        if edge in "WE":
            mx, my = (w - 1 if edge == "E" else 0), a
            ax, ay = (w if edge == "E" else -1), a
        else:
            mx, my = a, (h - 1 if edge == "S" else 0)
            ax, ay = a, (h if edge == "S" else -1)
        m = cells[my * w + mx]
        if m not in block:
            shifts.append(None)
            continue
        d = wanted(edge, block.index(m))
        shifts.append(((ax & 1) ^ (d & 1), (ay & 1) ^ (d >> 1)))
    # a cell that is not a tree part: its pair's shift (the other row/column of its tree), else none
    for a, s in enumerate(shifts):
        if s is None:
            pair = a ^ 1
            shifts[a] = shifts[pair] if 0 <= pair < along and shifts[pair] is not None else (0, 0)
    out, a = [], 0
    while a < along:
        b = a
        while b + 1 < along and shifts[b + 1] == shifts[a]:
            b += 1
        sx, sy = shifts[a]
        if (sx, sy) != (0, 0):
            perm = [block[((i & 1) ^ sx) | (((i >> 1) ^ sy) << 1)] for i in range(4)]
            out.append((index, EDGES[edge], 0, a, b, 0) + tuple(perm))
        a = b + 1
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 3 or args[2] not in EDGES:
        sys.exit(__doc__)
    relief_path, name, edge = args
    index, entry = layout_of(name)
    new = fills(index, entry, edge)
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
