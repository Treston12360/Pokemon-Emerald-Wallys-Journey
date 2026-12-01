#!/usr/bin/env python3
"""Safari Zone Southeast in 3D (relief.bin layout 395) - Project QA audit row C6.

usage: safari_se_relief.py RELIEF.bin GENERATED.bin     (writes RELIEF.bin in place)

drawn_flat.py found Safari Zone Southeast's 45 drawn cliff cells lying flat: relief.bin had no record for the map at
all, though Emerald 3DS's generator solves it (group safari_zone_north, passes its checks). This takes the map's
record from a relief.bin made by the generator for it:

    cd 3ds_port && python3 scripts/gen_voxel_relief.py --layouts LAYOUT_SAFARI_ZONE_SOUTHEAST --output GENERATED.bin

(about 4 min) and splices layout 395 in (splice_relief.py), then adds edge fills past the east edge (FILLS below):
the woods there continue the map's own tree columns, and from row 16 stand level with the map's low south half (the
relief's -32 px). Before them the border woods followed the edge cell beside them, row 17's cliff ran on into the woods
as a sloped strip with a gap under it, and the woods stood a cell out of line with the map's trees (QA audit C6, D5).
Re-run after regenerating relief.bin.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

LAYOUT = 395                       # LAYOUT_SAFARI_ZONE_SOUTHEAST
BORDER = (0x1D4, 0x1D5, 0x1DC, 0x1DD)   # data/layouts/SafariZone_Southeast/border.bin
SHIFTED = (0x1D5, 0x1D4, 0x1DD, 0x1DC)  # the same block one cell over: x 40 the right half of the tree x 39 starts
EAST, HAS_TOP, FLAT = 2, 2, 8
# The map's trees end on x 39 in two phases: a left half (rows 0-3, 18-23, 26-37: the woods past the edge take the
# border block one cell over, SHIFTED, so x 40 is that tree's right half) or a whole tree (rows 7-15, 38-39, and where
# the map has no tree at x 39 - rows 16-17 under the cliff, 24-25 by the path: the border's own block, whole trees).
# Brennan 2026-12-01 07:03: "Make the trees on the left of the seam continue to the right ... all in a line".
# Rows 16-39 also stand level with the map's low south half: a flat fill's top 0 is the belt's floor
# (VOXEL_BORDER_COURSES under the base = the map's -32 px there), as far south as the map's edge cell, so the rows line up.
LOW = HAS_TOP | FLAT
FILLS = [(LAYOUT, EAST, 0, 0, 3, 0) + SHIFTED,
         (LAYOUT, EAST, LOW, 16, 17, 0) + BORDER,
         (LAYOUT, EAST, LOW, 18, 23, 0) + SHIFTED,
         (LAYOUT, EAST, LOW, 24, 25, 0) + BORDER,
         (LAYOUT, EAST, LOW, 26, 37, 0) + SHIFTED,
         (LAYOUT, EAST, LOW, 38, 39, 0) + BORDER]


def main():
    relief, generated = sys.argv[1], sys.argv[2]
    subprocess.check_call([sys.executable, os.path.join(HERE, "splice_relief.py"), relief, generated, relief, str(LAYOUT)])
    r = vrf.parse(open(relief, "rb").read())
    r["edges"] = [e for e in r["edges"] if not (e[0] == LAYOUT and e[1] == EAST)] + FILLS   # (its other edges: belt_align.py)
    open(relief, "wb").write(vrf.pack(r))
    print("layout %d: %d cells, edge fills %s" % (LAYOUT, len(r["layouts"][LAYOUT]["cells"]), FILLS))


if __name__ == "__main__":
    main()
