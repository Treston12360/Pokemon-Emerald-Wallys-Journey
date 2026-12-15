#!/usr/bin/env python3
"""Project QA Change 13 (Brennan, Change 12 red boxes on Route 119's wide bush: "needs to be 3D, looks to flat"):
Fortree's 4-wide bush (4x2 cells: 0x2D7, 0x2DF, 0x2DF, 0x2E7 over 0x270, 0x271, 0x271, 0x272 - the bush on their
upper layer, the trunks of the trees behind it on their lower layer) gets a 64x32 card in voxel/trees.rgba5551 at
(128, 96), stood by voxel_tree.c as a mound of its drawing (EmitBushMound), as the 3x2 bush's card at (208, 208)
(add_fortree_bush_card.py). The bottom row's floor pixels on the upper layer are left see-through, so the card is
the bush alone.

usage: add_fortree_wide_bush_card.py TREES.rgba5551 (rewritten in place; the slot must be free)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metatile_art import metatile_image  # noqa: E402
from add_mossdeep_tree_cards import tex, pack  # noqa: E402

CX, CY = 128, 96
MTS = [0x2D7, 0x2DF, 0x2DF, 0x2E7, 0x270, 0x271, 0x271, 0x272]


def main():
    path = sys.argv[1]
    d = bytearray(open(path, 'rb').read())
    for i, mt in enumerate(MTS):
        up = metatile_image('general', 'fortree', mt, layers=(1,)).convert('RGBA')
        low = metatile_image('general', 'fortree', mt, layers=(0,)).convert('RGBA')
        for y in range(16):
            for x in range(16):
                px, py = CX + (i % 4) * 16 + x, CY + (i // 4) * 16 + y
                assert struct.unpack_from('<H', d, 2 * tex(px, py))[0] & 1 == 0, 'slot not free'
                c = up.getpixel((x, y))
                if c[3] == 0 or (i >= 4 and c[:3] == low.getpixel((x, y))[:3]):
                    continue
                struct.pack_into('<H', d, 2 * tex(px, py), pack(c))
    open(path, 'wb').write(d)


if __name__ == '__main__':
    main()
