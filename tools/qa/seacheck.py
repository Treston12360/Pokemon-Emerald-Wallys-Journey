#!/usr/bin/env python3
"""usage: seacheck.py [RELIEF.bin]      (default pc_data/voxel/relief.bin)

Project QA (2026-12-01, Sky Pillar's island - audit row E1): a map whose border is sea, with its own sea along its
edges at more than one level. The sea past the edges is one level all round, so where the map's sea along an edge
stands lower, the step's side shows as a dark wall running along the map's edge (Sky Pillar: -16 px on the west,
-32 px on the east and south - a black line down the east side). The gap test does not see it (a wall, not sky).

For every layout with relief heights whose border block is the sea (its four metatiles the General's ocean, 0x170,
and the map has it), it takes each edge cell of that metatile and the height of the cell's outer side, and
lists the layouts whose edge sea is not one level (the levels and the edges at each). Fix: bring the sea to one level
(tools/voxel3ds/skypillar_sea_relief.py is the example).
"""
import json
import os
import struct
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402


# Sea metatiles a border can be: the General tileset's ocean (0x170) - every Hoenn sea border (Sky Pillar, Mt Pyre,
# the sea routes) is it.
SEA = {0x170}


def words(path):
    raw = open(os.path.join(ROOT, path), "rb").read()
    return [v & 0x3FF for v in struct.unpack("<%dH" % (len(raw) // 2), raw)]


def outer(pts, side):
    """The heights of a cell's 5x5 lattice on one side (W, E, N, S)."""
    if side == "W":
        return [pts[r * 5] for r in range(5)]
    if side == "E":
        return [pts[r * 5 + 4] for r in range(5)]
    if side == "N":
        return pts[0:5]
    return pts[20:25]


TOLERANCE = 4                       # px: a 2-4 px rounding step shows no wall


def connected_sides(layout_id):
    sides = set()
    for d in os.listdir(os.path.join(ROOT, "data", "maps")):
        f = os.path.join(ROOT, "data", "maps", d, "map.json")
        if not os.path.exists(f):
            continue
        m = json.load(open(f))
        if m.get("layout") == layout_id:
            for c in m.get("connections") or []:
                sides.add({"left": "W", "right": "E", "up": "N", "down": "S"}.get(c["direction"], ""))
    return sides


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "pc_data", "voxel", "relief.bin")
    r = vrf.parse(open(path, "rb").read())
    layouts = json.load(open(os.path.join(ROOT, "data", "layouts", "layouts.json")))["layouts"]
    found = 0
    for index, rec in sorted(r["layouts"].items()):
        e = layouts[index - 1] if index - 1 < len(layouts) else None
        if not e or not e.get("border_filepath"):
            continue
        block = words(e["border_filepath"])[:4]
        if len(set(block)) != 1:
            continue
        sea = block[0]
        if sea not in SEA:
            continue                    # (a cave's or a desert's one-tile border: not sea)
        cells = words(e["blockdata_filepath"])
        w, h = e["width"], e["height"]
        if sea not in cells:
            continue
        levels = defaultdict(set)
        joined = connected_sides(e["id"])
        for side in "WENS":
            if side in joined:
                continue                # (a connected map lies past it, not the sea's belt)
            span = h if side in "WE" else w
            for a in range(span):
                x, y = {"W": (0, a), "E": (w - 1, a), "N": (a, 0), "S": (a, h - 1)}[side]
                if cells[y * w + x] != sea or (x, y) not in rec["cells"]:
                    continue
                for v in outer(rec["cells"][(x, y)], side):
                    levels[v].add(side)
        if levels and max(levels) - min(levels) > TOLERANCE:
            found += 1
            print("%-32s layout %3d: edge sea at %s" % (os.path.basename(os.path.dirname(e["blockdata_filepath"])), index,
                  ", ".join("%d px (%s)" % (v, "".join(sorted(s, key="WENS".index))) for v, s in sorted(levels.items()))))
    print("maps whose edge sea is not one level: %d" % found)


if __name__ == "__main__":
    main()
