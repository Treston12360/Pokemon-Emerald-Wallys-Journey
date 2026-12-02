#!/usr/bin/env python3
"""The mountain east of Route 115 and south of Route 114 stepping down to the sea (relief.bin edge fills).

usage: route115_east_relief.py RELIEF.bin     (writes RELIEF.bin in place; re-run after regenerating relief.bin)

Brennan 2026-11-30 18:11 (the treefloor sweep's picture of Route 115 at 25,46 - two red boxes at its east edge, "was
this fixed?"): past Route 115's east edge, south of Route 114, the belt had no edge fill. Route 115's border is the
sea, so the cells nearer Route 115 were sea at -1 (BorderWaterLevel) and the cells nearer Route 114 the belt's field,
dragged down to the sea beside them: Route 114's south edge (its mountain, level 6) stood one sheer wall of seven
levels down to the water, its woods' first row of trees on the top edge, the first of them cut in half where the
sea began.

Route 115's own mountain steps down to its forest over rows 40-50 (its east column: level 6 to row 43, 5 at 44-45,
4 at 46-47, 3 at 48, 2 at 49, 1 at 50, 0 from 51). The fills carry those same steps east, row for row, on both maps'
sides of the belt (Route 115's east edge by row; Route 114's south edge by rows out, row 40 being its first row out),
so the two meet with no seam: the mountain ground 0x241 with scattered trees (flags as Route 114's west fills), flat
terraces stepping down south to the sea from row 51 (Route 115's beach, Brennan 2026-11-30 08:11, unchanged).

World levels: Route 115's base 0, Route 114's 2 levels under it (its row 79 at 128 px stands level 6 by Route 115's
96 px), so a level L is top (L + 2) * 16 on Route 115 and (L + 4) * 16 on Route 114 (VOXEL_BORDER_COURSES 2).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

R114, R115 = 30, 31                  # LAYOUT_ROUTE114, LAYOUT_ROUTE115 (relief.bin ids)
EAST, SOUTH = 2, 8
FLAGS = 15                           # scatter | has top | sparse | flat (Route 114's west fills)
GROUND = (0x241,) * 4
# Route 115 rows 40-50 (Route 114 above row 40): the level of each row, as its east column steps down.
LEVEL = {40: 6, 41: 6, 42: 6, 43: 6, 44: 5, 45: 5, 46: 4, 47: 4, 48: 3, 49: 2, 50: 1}


def fills():
    out = []
    # Route 115's east edge, a record per row band
    for y, lv in sorted(LEVEL.items()):
        out.append((R115, EAST, FLAGS, y, y, (lv + 2) * 16) + GROUND)
    # Route 114's south edge: rows out 1-11 (Route 115 rows 40-50), a record per reach (the first that reaches wins);
    # its columns 25-39 stand a level lower at its edge (level 5) - never over it
    for first, last, cap in ((0, 24, 6), (25, 39, 5)):
        for y, lv in sorted(LEVEL.items()):
            reach = y - 39
            out.append((R114, SOUTH, FLAGS, first, last, (min(lv, cap) + 4) * 16 | reach << 10) + GROUND)
    return out


def main():
    path = sys.argv[1]
    r = vrf.parse(open(path, "rb").read())
    r["edges"] = [e for e in r["edges"] if not ((e[0] == R115 and e[1] == EAST) or (e[0] == R114 and e[1] == SOUTH))]
    new = fills()
    r["edges"] += new
    open(path, "wb").write(vrf.pack(r))
    print("Route 115 east / Route 114 south: %d fills" % len(new))


if __name__ == "__main__":
    main()
