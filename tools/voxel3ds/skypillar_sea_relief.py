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
# The rock shelf (Brennan 18:11 "make this rock bigger towards the south"): its drawing was the tip of a rock (17b) in
# the sea, the rock cut off by the map's edge. Its cells are the rock's top now (map.bin: 071), and the rock runs on
# south past the map (FILLS: the same rock top), a level out of the sea from its second row on.
SHELF_ROWS = [SEA] * 5   # (its cells drawn as the rock's top, 071, in the map since 2026-12-01; at the sea, as the
# map's edge row past it - a cell of the map raised over its neighbours stood open at its side, sky in the corner)
# Brennan 18:11 (the island's north-west rim, marked): two pits in the rock down to the sea - (5,5) and (6,9) fell to
# -16 px inside it, dark wedges - laid level with the rock round them.
PITS = {(5, 5): [0, 0, 0, -2, -2], (6, 9): [0, 0, 0, 0, 0]}
# (and two corners of the rock's foot, (7,8) and (9,12), whose middle sank 8 px under the sand beside them - a dark
# wedge in the corner: a ramp now from the rock's height on their west, as the cell there, down to the sand on their
# east; 2026-12-01)
def _ramp(west):
    return [2 * round(west[i // 5] * (1 - (i % 5) / 4) / 2) for i in range(25)]
CORNERS = {(7, 8): _ramp([16, 12, 8, 4, 0]), (9, 12): _ramp([12, 10, 8, 2, 0])}
# Past the south edge (edge fills): the island's path (sand 124, columns 13-17) runs on at sea level - Brennan 18:11
# "continue the pathway off the screen so it looks more natural occurring" - and the shelf (columns 22-26) runs on as
# rock a level up (the General's plain rock top, 071).
SOUTH, HAS_TOP, FLAT = 8, 2, 8
FILLS = [(LAYOUT, SOUTH, HAS_TOP | FLAT, 13, 17, 16, 0x124, 0x124, 0x124, 0x124),
         # (the rock: its first row past the map at the sea, as the map's row; then a level up, a wall round it)
         (LAYOUT, SOUTH, HAS_TOP | FLAT, 22, 26, 16 | 1 << 10, 0x071, 0x071, 0x071, 0x071),
         (LAYOUT, SOUTH, HAS_TOP | FLAT, 22, 26, 32, 0x071, 0x071, 0x071, 0x071)]


def main():
    path = sys.argv[1]
    r = vrf.parse(open(path, "rb").read())
    cells = r["layouts"][LAYOUT]["cells"]
    raised = 0
    for k, pts in cells.items():
        new = [SHELF_ROWS[i // 5] if k in SHELF else SEA if v < SEA else v for i, v in enumerate(pts)]
        if k in PITS:
            new = [PITS[k][i % 5] for i in range(25)]
        if k in CORNERS:
            new = list(CORNERS[k])
        if new != pts:
            cells[k] = new
            raised += 1
    # (the shelf's cells were cut as the rock's tip - a ridge, its ends a wedge: plain rock top now, uncut)
    for x, y in SHELF:
        r["cuts"].pop((LAYOUT, x, y), None)
    r["edges"] = [e for e in r["edges"] if not (e[0] == LAYOUT and e[1] == SOUTH)] + FILLS
    open(path, "wb").write(vrf.pack(r))
    print("layout %d: %d cells changed, south fills %d" % (LAYOUT, raised, len(FILLS)))


if __name__ == "__main__":
    main()
