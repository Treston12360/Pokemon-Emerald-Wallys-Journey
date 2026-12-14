#!/usr/bin/env python3
"""Project QA Change 11 (Brennan, Change 9 Part 3, Route120_01 #3: "these should be 3D around the region"): Fortree's
big round bush (3x2 cells: 0x281-0x283 over 0x270-0x272, the bush on their upper layer) gets a 48x32 card in
voxel/trees.rgba5551 at (208, 208), stood by voxel_tree.c (EmitFortreeBush) as an upright card leant back as the
trees' crowns are. The bottom row's ground pixels on the upper layer (the cells' own floor drawn round the bush's
foot) are left see-through, so the card is the bush alone.

usage: add_fortree_bush_card.py TREES.rgba5551 (rewritten in place; the slot must be free)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metatile_art import metatile_image  # noqa: E402
from add_mossdeep_tree_cards import tex, pack  # noqa: E402

CX, CY = 208, 208
MTS = [0x281, 0x282, 0x283, 0x270, 0x271, 0x272]


def main():
    path = sys.argv[1]
    d = bytearray(open(path, 'rb').read())
    for i, mt in enumerate(MTS):
        up = metatile_image('general', 'fortree', mt, layers=(1,)).convert('RGBA')
        low = metatile_image('general', 'fortree', mt, layers=(0,)).convert('RGBA')
        for y in range(16):
            for x in range(16):
                px, py = CX + (i % 3) * 16 + x, CY + (i // 3) * 16 + y
                assert struct.unpack_from('<H', d, 2 * tex(px, py))[0] & 1 == 0, 'slot not free'
                c = up.getpixel((x, y))
                # (the floor's own colour on the upper layer, round the bush's foot: see-through)
                if c[3] == 0 or (i >= 3 and c[:3] == low.getpixel((x, y))[:3]):
                    continue
                struct.pack_into('<H', d, 2 * tex(px, py), pack(c))
    open(path, 'wb').write(d)


if __name__ == '__main__':
    main()
