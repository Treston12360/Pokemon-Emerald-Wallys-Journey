#!/usr/bin/env python3
"""The water round the Battle Palace's floor (layout 344): palace_pool_relief.py RELIEF.bin [OUT.bin]

Brennan on the battle room: "all of this area should be 3D". The water lies 8 px under the floor; its banks are the drawing's
own: 4 px of brown stone and 4 px of dark blue, upright where they face the camera (a point stands as far south as it is high),
sloped at the sides. A square's drawing says on which of its sides the land is."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from cave_levels import write  # noqa: E402

LID, DEEP = 344, 8
# where the land is: n, e, w sides; ne, nw: only that corner
LAND = {0x189: 'n', 0x181: 'n e', 0x180: 'n w', 0x190: 'w', 0x226: 'w', 0x192: 'e', 0x19A: 'ne', 0x198: 'nw', 0x170: ''}


def lattice(sides):
    out = []
    for r in range(5):
        for c in range(5):
            d = [2]                                    # (how far from the land, in quarters of a square: 2 and more is water)
            for s in sides.split():
                d.append({'n': r, 'w': c, 'e': 4 - c, 'ne': max(r, 4 - c), 'nw': max(r, c)}[s])
            out.append(-DEEP * min(d) // 2)
    return out


def main():
    m = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'][LID - 1]
    b = open(os.path.join(ROOT, m['blockdata_filepath']), 'rb').read()
    ids = [v & 0x3FF for v in struct.unpack('<%dH' % (len(b) // 2), b)]
    new = {}
    for i, mt in enumerate(ids[:m['width'] * m['height']]):
        x, y = i % m['width'], i // m['width']
        if y > 2 and mt in LAND:
            new[(x, y)] = lattice(LAND[mt])
    write(sys.argv[1], LID, new, sys.argv[2] if len(sys.argv) > 2 else sys.argv[1])
    print(len(new), 'squares of water')


if __name__ == '__main__':
    main()
