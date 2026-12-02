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
# The rock on the bottom row (x 22-26: 175/17b/174, the north edge of a rock the 2D map cuts off - its corners curved
# by the generator's cuts): Brennan 2026-11-30 18:11 "make this rock bigger towards the south so it looks natural", and
# 2026-12-01 18:50 "the bottom right Rock needs to keep its curved on the edges and straighten out to look like one big
# rock naturally forming". It keeps its own drawing, height (0 px, a level over the sea) and curved corners, and runs on
# south past the map at that one level (FILLS) - a flat-topped rock, as the sea leaves one (a wave-cut platform: a
# flat top, cliffs round it, its corners worn round), its far end rounded (the middle columns reach furthest).
# Brennan 18:11 (the island's north-west rim, marked): two pits in the rock down to the sea - (5,5) and (6,9) fell to
# -16 px inside it, dark wedges - laid level with the rock round them.
PITS = {(5, 5): [0, 0, 0, -2, -2], (6, 9): [0, 0, 0, 0, 0]}
# (and two corners of the rock's foot, (7,8) and (9,12), whose middle sank 8 px under the ground beside them - a dark
# wedge in the corner, and then a pinhole of sky at a seam (Brennan 2026-12-01 18:50, close-up): each is laid as a
# smooth surface spanning the edges of the cells round it (north, south, west, east), so its seams meet theirs
def _coons(top, bottom, west, east):
    out = []
    for j in range(5):
        for i in range(5):
            u, v = i / 4, j / 4
            h = ((1 - v) * top[i] + v * bottom[i] + (1 - u) * west[j] + u * east[j]
                 - ((1 - u) * (1 - v) * top[0] + u * (1 - v) * top[4] + (1 - u) * v * bottom[0] + u * v * bottom[4]))
            out.append(2 * round(h / 2))
    return out
CORNERS = {(7, 8): _coons([16, 16, 16, 16, 0], [0, 4, 8, 4, 0], [16, 12, 8, 4, 0], [0, 0, 0, 0, 0]),
           (9, 12): _coons([12, 6, 0, 0, 0], [0, 0, 0, 0, 0], [12, 10, 8, 2, 0], [0, 0, 0, 0, 0]),
           # (the cell south of (7,8): its west side 2 px under the level cell (6,9) beside it - the pinhole's seam)
           (7, 9): [0, 4, 8, 4, 0] * 5,
           # (the bottom row's rock: its two end cells level with it - their curves are the generator's cuts; sloped
           # to the sea as well, a corner of sky opened between them and the rock running on south of them)
           (22, 22): [0] * 25, (26, 22): [0] * 25}
# Past the south edge (edge fills): the island's path (sand 124, columns 13-17) runs on at sea level - Brennan 18:11
# "continue the pathway off the screen so it looks more natural occurring" - with its dirt edges as the map draws them
# on its last rows (192 on its west, column 12; 190 on its east, column 18) - Brennan 2026-12-01 18:5x "continue the
# dirt edged as it is above it, continue it down to the end of the walkway".
SOUTH, HAS_TOP, FLAT = 8, 2, 8
FILLS = [(LAYOUT, SOUTH, HAS_TOP | FLAT, 12, 12, 16) + (0x192,) * 4,
         (LAYOUT, SOUTH, HAS_TOP | FLAT, 13, 17, 16) + (0x124,) * 4,
         (LAYOUT, SOUTH, HAS_TOP | FLAT, 18, 18, 16) + (0x190,) * 4]
# its two curved corners (the generator's cut variants of 175 / 174, bit set = cut away, bit 0 the west pixel, row 0 the
# top - shared with other maps, so Sky Pillar takes copies): their curves ended 3-4 px short of the cell's side, and
# sky showed through that notch where the rock runs on south past the map; the copies' curves close to the side by the
# last row
CURVES = {(22, 22): [65535, 32767, 8191, 4095, 2047, 2047, 1023, 511, 255, 127, 63, 15, 7, 3, 1, 0],
          (26, 22): [65535, 65534, 65532, 65528, 65520, 65504, 65408, 65280, 65024, 64512, 64512, 61440, 57344,
                     49152, 32768, 0]}
# the rock: level 0 (top 32), columns 22-26, rows out by column - its south end rounded
ROCK_REACH = {22: 7, 23: 9, 24: 10, 25: 9, 26: 7}
FILLS += [(LAYOUT, SOUTH, HAS_TOP | FLAT, x, x, 32 | n << 10) + (0x071,) * 4 for x, n in sorted(ROCK_REACH.items())]

def main():
    path = sys.argv[1]
    r = vrf.parse(open(path, "rb").read())
    cells = r["layouts"][LAYOUT]["cells"]
    raised = 0
    for k, pts in cells.items():
        new = [SEA if v < SEA else v for v in pts]
        if k in PITS:
            new = [PITS[k][i % 5] for i in range(25)]
        if k in CORNERS:
            new = list(CORNERS[k])
        if new != pts:
            cells[k] = new
            raised += 1
    for (x, y), rows in CURVES.items():
        lay, mt, _ = r["variants"][r["cuts"][(LAYOUT, x, y)][0]]
        mine = [i for i, v in enumerate(r["variants"]) if v[0] == LAYOUT and v[1] == mt]
        if mine:
            r["variants"][mine[0]] = (LAYOUT, mt, rows)
            k = mine[0]
        else:
            r["variants"].append((LAYOUT, mt, rows))
            k = len(r["variants"]) - 1
        r["cuts"][(LAYOUT, x, y)][0] = k
    r["edges"] = [e for e in r["edges"] if not (e[0] == LAYOUT and e[1] == SOUTH)] + FILLS
    open(path, "wb").write(vrf.pack(r))
    print("layout %d: %d cells changed, south fills %d" % (LAYOUT, raised, len(FILLS)))


if __name__ == "__main__":
    main()
