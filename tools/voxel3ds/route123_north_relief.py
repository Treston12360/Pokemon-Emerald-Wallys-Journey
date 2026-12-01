#!/usr/bin/env python3
"""The woods north of Route 123 level with it (relief.bin layout 39 edge fill) - Project QA D6.

usage: route123_north_relief.py RELIEF.bin     (writes RELIEF.bin in place; re-run after regenerating relief.bin)

Brennan 2026-12-01 14:52 (Route 123 seen from x 69, the woods north of the map's east half circled): "One fix to the
north the trees are raised higher than the rest. This needs to be horizontal and level like the others."
North of Route 123 from x 68 to the Route 122 connection (x 100) the woods past the edge climbed the belt's field - a
level every two rows (BELT_FIELD_RATE) up to about five levels by row -12, the rise behind a map
(voxel_mesh_builder.c BeltFieldUncached, pulled up towards Route 122's mountain) - while the woods west of x 68 lie flat.
A flat edge fill on the north edge, columns 60-99, at the map's own level (top 32 px = VOXEL_BORDER_COURSES: level 0)
makes the field there FlatFillPoint's plateau (level for FLAT_FILL_ROWS = 24 rows, then rounded off) and stands the
trees on it (VoxelMesh_BorderLevel): the woods one level forest, as west of them. Metatiles: the border's own block
(General c6/c7, laid cell by cell - belt_align.py has nothing to line up there).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

LAYOUT = 39                          # LAYOUT_ROUTE123
NORTH, HAS_TOP, FLAT = 4, 2, 8
BORDER = (0xC6, 0xC7, 0xC7, 0xC6)    # data/layouts/Route123/border.bin
FILLS = [(LAYOUT, NORTH, HAS_TOP | FLAT, 60, 99, 32) + BORDER]


def main():
    path = sys.argv[1]
    r = vrf.parse(open(path, "rb").read())
    r["edges"] = [e for e in r["edges"] if not (e[0] == LAYOUT and e[1] == NORTH)] + FILLS
    open(path, "wb").write(vrf.pack(r))
    print("layout %d north edge fills %s" % (LAYOUT, FILLS))


if __name__ == "__main__":
    main()
