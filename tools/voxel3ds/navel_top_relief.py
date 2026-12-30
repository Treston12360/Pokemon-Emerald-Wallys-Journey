#!/usr/bin/env python3
"""The heights of Navel Rock's summit (layout 423): navel_top_relief.py RELIEF.bin [OUT.bin]

Its floor (rows 16-21) level 0, the top two levels up. The stairs between them are the model's (blender/props_navel.py): eight steps from
z 15 to z 16.5; the heights here take who walks there along them, from the middle of the floor's first row to the top's last one. The rest
of the map is not drawn from its squares (voxel_mesh_builder.c SpaceCell). The sky round the top stands at the top's height, so that Ho-Oh
flies there."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cave_levels import write  # noqa: E402


def main():
    new = {(x, y): [0] * 25 for x in range(25) for y in range(28)}
    for y in range(0, 14):
        for x in range(7, 18):
            new[(x, y)] = [32] * 25
    for row in (13, 14, 15, 16):                      # (a point at height h stands h further south: row + h on the line of the steps)
        for x in (11, 12, 13):
            if row < 16 or x == 12:
                new[(x, row)] = [int(round(16 * min(2, max(0, (16.5 - row - r / 4) * 4 / 7)))) for r in range(5) for _ in range(5)]
    write(sys.argv[1], 423, new, sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])


if __name__ == '__main__':
    main()
