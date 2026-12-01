#!/usr/bin/env python3
"""Sky Pillar's island (outside): one sea level all round (relief.bin layout 321) - Project QA E1.

usage: skypillar_sea_relief.py RELIEF.bin     (writes RELIEF.bin in place; re-run after regenerating relief.bin)

Found by the Options camera-angle pass (2026-12-01) and seen at the game's own angle too: a black line ran down the east
side of the island's map and along its south edge, and a slab of rock floated at the south-east corner. The map's sea
stood at -16 px on its west but -32 px (rows 21-22 west: -48) on its east and south, while the sea past the edges is one
level all round - where they met, the step's side showed as a dark wall. The rock strip on the bottom row (x 22-26,
metatiles 175/17b/174: the top of a rock shore the 2D map cuts off) stood up to 0 px out of the -32 px sea with
nothing round it.
Now: every point of the map under -16 px comes up to -16 px (the sea level its west already had - no land cell
stands below it), and the bottom row's rock strip lies at that level, a flat rock shelf in the water.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

LAYOUT = 321                 # LAYOUT_SKY_PILLAR_OUTSIDE
SEA = -16                    # px: the map's own sea on its west
SHELF = [(x, 22) for x in range(22, 27)]


def main():
    path = sys.argv[1]
    r = vrf.parse(open(path, "rb").read())
    cells = r["layouts"][LAYOUT]["cells"]
    raised = 0
    for k, pts in cells.items():
        new = [SEA if (k in SHELF or v < SEA) else v for v in pts]
        if new != pts:
            cells[k] = new
            raised += 1
    open(path, "wb").write(vrf.pack(r))
    print("layout %d: %d cells brought to the sea level %d px" % (LAYOUT, raised, SEA))


if __name__ == "__main__":
    main()
