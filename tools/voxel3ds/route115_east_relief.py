#!/usr/bin/env python3
"""Route 115's east edge in 3D (relief.bin layout 31, edge fills past its east edge, rows 40-79) - Project QA E4.

usage: route115_east_relief.py RELIEF.bin      (writes RELIEF.bin in place; re-run after regenerating relief.bin,
                                                and after a merge that brings in another relief.bin)

Brennan 2026-12-11 (Project QA - Change 1, question 3 "A"): "The mountain carried on past the edge, as high as it is,
with the same full trees, ending at the sea".
Past Route 115's east edge, south of Route 114 (rows 40-79), nothing was built: the map's border is the sea, so the
mountain at the edge (rows 40-50) ended in a wall down to the water and the forest (rows 51-79) was cut, a tree halved
at the seam. Before this, two tries were turned down (docs/qa/REGION_AUDIT_2D3D.md E4): flat steps a level per band of
rows ("all wrong, the trees are cut off, the mountain is over the trees below and it is blocky") and a ramp with a
thinner kind of tree ("Scratch it").
Now each row of the edge goes on east for REACH cells at the edge's own height, then the sea:
- the mountain (rows 40-50) is drawn by the renderer (voxel_mesh_builder.c EmitR115East: the edge cell's east side's
  heights carried on, the map's own tiles) - a fill's top is level, and the mountain there is faces and ledges;
- the forest (rows 51-79): here - the forest floor (0 px) and the map's own trees (General 0x1D4/0x1D5/0x1DC/0x1DD,
  the same as inside the map), the 2x2 block in phase with the map's, so the tree the seam halves is whole and the
  columns run on in line (as Safari Zone Southeast's east edge, safari_se_relief.py);
- past REACH: the sea, the fills' east sides standing down to it.
A fill's top is in pixels over the map's base + 32 (VOXEL_BORDER_COURSES: the belt's floor is two levels under it).
"""
import os
import struct
import sys

LAYOUT = 31                 # LAYOUT_ROUTE115
EAST = 2
HAS_TOP, FLAT = 2, 8
REACH = 0                   # cells past the edge: 0 = all the way (Brennan 2026-12-11, Change 2 question 1 "B":
                            # fill the bay with the same forest, up to the other woods)
COURSES = 32                # px: the belt's floor under the map's base


def top(px, reach=REACH):
    return (px + COURSES) | (reach << 10)


FOOT = (0x2D7, 0x2D6, 0x2D7, 0x2D6)            # row 50, the mountain's foot: x even 2D7, odd 2D6 (as the map)
# the 2x2 block: (x even row even, x odd row even, x even row odd, x odd row odd) - the game's border-block phase
TREES_A = (0x1DD, 0x1DC, 0x1D5, 0x1D4)          # rows 51-67: x 39 is a left half, so x 40 is its right half
TREES_68 = (0x1F2, 0x1F3, 0x1F2, 0x1F3)         # row 68: the map's own bottom halves there (1F2 x even, 1F3 odd)
TREES_B = (0x1DC, 0x1DD, 0x1D4, 0x1D5)          # rows 69-79: x 39 ends a whole tree, x 40 starts the next
FILLS = [
    # (row 50: the foot of the carried-on mountain's face, as the map's row 50 - land, so the belt keeps the tree the
    # seam halves on row 51 whole: a belt tree beside the sea whose other half is a map's cell is left out,
    # voxel_world.c BorderMetatileUncached. Rows 45-49 stay the sea, under the mountain: filled, the belt stood its
    # ground and plants up the face)
    (LAYOUT, EAST, HAS_TOP | FLAT, 50, 50, top(0)) + FOOT,
    (LAYOUT, EAST, HAS_TOP | FLAT, 51, 67, top(0)) + TREES_A,
    (LAYOUT, EAST, HAS_TOP | FLAT, 68, 68, top(0)) + TREES_68,
    (LAYOUT, EAST, HAS_TOP | FLAT, 69, 79, top(0)) + TREES_B,
]

EDGE_BYTES = 18


def main():
    path = sys.argv[1]
    b = bytearray(open(path, "rb").read())
    assert b[:4] == b"VXL4" and b[-4:] == b"CUTS", "not a relief.bin"
    at = struct.unpack_from("<I", b, len(b) - 8)[0]
    variants, cells = struct.unpack_from("<HH", b, at)
    e = at + 4 + 36 * variants + 14 * cells           # the edge block follows the cut cells (voxel_relief.c)
    tail = len(b) - 8
    edges = []
    if b[e:e + 4] == b"EDGE":
        n = struct.unpack_from("<H", b, e + 4)[0]
        for i in range(n):
            edges.append(struct.unpack_from("<HBBhhH4H", b, e + 8 + EDGE_BYTES * i))
        extra = bytes(b[e + 8 + EDGE_BYTES * n:tail])
    else:
        extra = bytes(b[e:tail])
    kept = [x for x in edges if not (x[0] == LAYOUT and x[1] == EAST)]
    edges = kept + [tuple(f) for f in FILLS]
    out = bytes(b[:e]) + b"EDGE" + struct.pack("<HH", len(edges), 0)
    out += b"".join(struct.pack("<HBBhhH4H", *x) for x in edges) + extra + bytes(b[tail:])
    open(path, "wb").write(out)
    print("layout %d east: %d fills (edges %d -> %d)" % (LAYOUT, len(FILLS), len(kept) + 0, len(edges)))


if __name__ == "__main__":
    main()
