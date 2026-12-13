#!/usr/bin/env python3
"""Project QA Change 9 (Brennan 2026-12-12, Mossdeep red boxes: "tree needs to be 3D", "trees need to be fixed, and
not 3D", "tree not 3D"): Mossdeep's two trees on its sand that were still drawn flat get cards in
voxel/trees.rgba5551, for voxel_tree.c (MossSandTree):

  the big round tree, 3x3 (302-304 / 30A-30C / 312-314): its crown, trunk included, 48x48 at (48, 192) (was (0, 128): the qa branch's plain ground and
      bark cards are there - add_plain_ground_card.py);
      its trunk row's ground (the lower layer, plus the shadow and roots of the upper) 48x16 at (48, 160)
  the beach tree, 2x2 (308-309 / 310-311): crown 32x32 at (96, 128); trunk row's ground 32x16 at (128, 160)

The crown is the metatiles' upper layer; the ground is the lower layer with the upper layer's pixels of the trunk row
that are not leaf colours (colours the crown's upper rows use) - the roots and shadow, not leaves lying flat.
Drawn from this repo's own tileset files (metatile_art.py). The slots are checked free.

usage: add_mossdeep_tree_cards.py TREES.rgba5551 (rewritten in place)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metatile_art import block_image  # noqa: E402

DIM = 256


def tex(x, y, w=DIM):
    m = (x & 1) | ((y & 1) << 1) | ((x & 2) << 1) | ((y & 2) << 2) | ((x & 4) << 2) | ((y & 4) << 3)
    return ((y // 8) * (w // 8) + x // 8) * 64 + m


def pack(c):
    if c is None or c[3] == 0:
        return 0
    r, g, b = c[:3]
    return ((r >> 3) << 11) | ((g >> 3) << 6) | ((b >> 3) << 1) | 1


TREES = [  # rows of metatiles, crown slot, ground slot
    ([[0x302, 0x303, 0x304], [0x30A, 0x30B, 0x30C], [0x312, 0x313, 0x314]], (48, 192), (48, 160)),
    ([[0x308, 0x309], [0x310, 0x311]], (96, 128), (128, 160)),
]


def main():
    path = sys.argv[1]
    d = bytearray(open(path, 'rb').read())
    assert len(d) == DIM * DIM * 2
    for rows, (cx, cy), (gx, gy) in TREES:
        top = block_image('general', 'mossdeep', rows, layers=(1,))
        low = block_image('general', 'mossdeep', rows, layers=(0,))
        w, h = top.size
        for y in range(h):
            for x in range(w):
                assert struct.unpack_from('<H', d, 2 * tex(cx + x, cy + y))[0] & 1 == 0, 'slot not free'
        leaf = {top.getpixel((x, y))[:3] for y in range(h - 16) for x in range(w) if top.getpixel((x, y))[3]}
        for y in range(h):
            for x in range(w):
                struct.pack_into('<H', d, 2 * tex(cx + x, cy + y), pack(top.getpixel((x, y))))
        for y in range(16):
            for x in range(w):
                c = top.getpixel((x, h - 16 + y))
                if c[3] == 0 or c[:3] in leaf:
                    c = low.getpixel((x, h - 16 + y))
                struct.pack_into('<H', d, 2 * tex(gx + x, gy + y), pack(c))
    open(path, 'wb').write(d)


if __name__ == '__main__':
    main()
