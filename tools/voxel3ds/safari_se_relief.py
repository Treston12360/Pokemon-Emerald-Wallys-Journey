#!/usr/bin/env python3
"""Safari Zone Southeast in 3D (relief.bin layout 395) - Project QA audit row C6.

usage: safari_se_relief.py RELIEF.bin GENERATED.bin     (writes RELIEF.bin in place)

drawn_flat.py found Safari Zone Southeast's 45 drawn cliff cells lying flat: relief.bin had no record for the map at
all, though Emerald 3DS's generator solves it (group safari_zone_north, passes its checks). This takes the map's
record from a relief.bin made by the generator for it:

    cd 3ds_port && python3 scripts/gen_voxel_relief.py --layouts LAYOUT_SAFARI_ZONE_SOUTHEAST --output GENERATED.bin

(about 4 min) and splices layout 395 in (splice_relief.py), then adds one edge fill: past the east edge, rows 17-39
stand at -64 px, level with the map's low south half. Without it the border woods east of the map followed the edge
cell beside them, and row 17's cliff (0 down to -64 px) ran on into the woods as a sloped strip painted with the
border block, a gap under it (seen from the game's own camera, south-east corner). With it the woods there step down
with a wall, as the cliff inside the map does. Re-run after regenerating relief.bin.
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
EAST, HAS_TOP = 2, 2
FILLS = [(LAYOUT, EAST, HAS_TOP, 17, 39, -64) + BORDER]


def main():
    relief, generated = sys.argv[1], sys.argv[2]
    subprocess.check_call([sys.executable, os.path.join(HERE, "splice_relief.py"), relief, generated, relief, str(LAYOUT)])
    r = vrf.parse(open(relief, "rb").read())
    r["edges"] = [e for e in r["edges"] if e[0] != LAYOUT] + FILLS
    open(relief, "wb").write(vrf.pack(r))
    print("layout %d: %d cells, edge fills %s" % (LAYOUT, len(r["layouts"][LAYOUT]["cells"]), FILLS))


if __name__ == "__main__":
    main()
