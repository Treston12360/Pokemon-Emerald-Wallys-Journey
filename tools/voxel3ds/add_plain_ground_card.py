#!/usr/bin/env python3
"""Project QA (Brennan 2026-12-03 13:36, the woods: "Doubles ground in woods and trees need trunks."; on the review
page: "It needs to be ground underneath with the trees having trunks removing the weird shadows.", "Remove second
ground layer. Should only be the ground then trees with trunks."): the General large tree's ground card (32, 0) is its
square of grass with the trunk's stump and its dark shadow ring drawn on it (the 2D tree seen from above). In 3D that
lay flat under every tree - the "weird shadow" - while the crown stood on the bare ground with no trunk.

This card is the same square with only its plain ground, to lay under a tree that stands on a real trunk
(voxel_tree.c EmitTreeTrunk, its bark the stump's own pixels in the card at 32,0):

  (0, 128)  32x32  the card at (32, 0) with every pixel that is not its plain ground (the base 73C5A4 and its light
                   A4D5C5 and dark 18A068 specks, as the texture stores them) - the shadow ring, its rim and the stump
                   - taken from the card half a card round (x+16, y+16, wrapped): its plain corners, specks and all.
                   Nothing drawn: every pixel is the card's own, so the season recolours it as the trees' squares
                   (VoxelWorld_SeasonTexels).

  (32, 128) 16x16  the trunk's bark: the stump's own browns in the card at (32, 0) (texels 44-51, 15-21) laid
                   across, each 1.8 times as light (BARK) - under its crown the trunk takes little sun, and at the
                   stump's own shade it stood black at any hour. No new pixels: the stump's, lightened.

Renderer: voxel_tree.c (kLargeTree's ground with its trunk). WJPC_TREE_TRUNKS_OFF=1: the drawn square, as before.
usage: add_plain_ground_card.py TREES.rgba5551 [--redo]   (rewritten in place; --redo: over its own card)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_tree_cards import tex, unpack  # noqa: E402

SRC = (32, 0)
DST = (0, 128)
PLAIN = {(112, 192, 160), (160, 208, 192), (24, 160, 104)}
BARK_AT, BARK = (32, 128), 1.8


def main():
    path = sys.argv[1]
    redo = '--redo' in sys.argv[2:]
    d = bytearray(open(path, 'rb').read())
    assert len(d) == 256 * 256 * 2, 'trees.rgba5551 must be 256x256'
    if not redo:
        assert all(struct.unpack_from('<H', d, 2 * tex(DST[0] + x, DST[1] + y))[0] & 1 == 0
                   for y in range(32) for x in range(48)), 'the slots at %d,%d are not free' % DST
    src = [[struct.unpack_from('<H', d, 2 * tex(SRC[0] + x, SRC[1] + y))[0] for x in range(32)] for y in range(32)]

    def plain(v):
        return unpack(v) in PLAIN

    n = 0
    for y in range(32):
        for x in range(32):
            v = src[y][x]
            if not plain(v):
                w = src[(y + 16) % 32][(x + 16) % 32]
                v = w if plain(w) else next(src[yy][xx] for yy, xx in ((0, 0), (31, 31)) if plain(src[yy][xx]))
                n += 1
            struct.pack_into('<H', d, 2 * tex(DST[0] + x, DST[1] + y), v)
    # the bark: the stump's rows 15-21, columns 44-51, tiled over 16x16, lightened
    stump = [[src[yy][xx] for xx in range(12, 20)] for yy in range(15, 22)]
    for y in range(16):
        for x in range(16):
            v = stump[y % 7][x % 8]
            c = unpack(v) or (104, 88, 64)
            r, g, b = (min(255, int(round(ch * BARK))) for ch in c)
            struct.pack_into('<H', d, 2 * tex(BARK_AT[0] + x, BARK_AT[1] + y),
                             ((r >> 3) << 11) | ((g >> 3) << 6) | ((b >> 3) << 1) | 1)
    open(path, 'wb').write(d)
    print('plain ground card at %d,%d (%d pixels taken from its plain half); bark at %d,%d' % (DST + (n,) + BARK_AT))


if __name__ == '__main__':
    main()
