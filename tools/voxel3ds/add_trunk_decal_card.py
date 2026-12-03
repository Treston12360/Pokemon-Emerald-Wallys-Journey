#!/usr/bin/env python3
"""Project QA (Brennan 2026-12-03 09:05, the floor under the woods: "Ground is good. But all trees need trunks."):
the woods' trees past the maps (the belt) lay no ground square of their own since 2026-11-22 (voxel_tree.c
sBeltNoGround - their squares stood at many levels over the wood's floor), so their trunks and the shadow ring round
them, drawn on that square, were gone: crowns sitting on the bare floor, while the trees inside a map show theirs.

This card is that square without its ground, to lay over the wood's floor:

  (224, 0)  32x32  the General large tree's ground card (32, 0) - its trunk, roots and the shadow ring round them -
                   with the plain ground's own colours made transparent: the base 73C5A4 and its two kinds of specks
                   (light A4D5C5, dark 18A068 as the texture stores them), and the shadow's soft rim (its three
                   ground shades 40B888, 40B080, 309068 - on the wood's shaded floor the rim stood out as a light
                   ring round every tree, and where the wood climbs it showed through the crowns in front: Route
                   103's north). Kept: the shadow's core and the trunk and roots. Nothing drawn: every kept pixel is
                   the card's own, so the season recolours it as the map trees' squares (VoxelWorld_SeasonTexels).

Renderer: voxel_tree.c EmitCell (kTrunkDecal). WJPC_BELT_TRUNKS_OFF=1: none, as before.
usage: add_trunk_decal_card.py TREES.rgba5551 [--redo]   (rewritten in place; --redo: over its own card)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_tree_cards import tex, unpack  # noqa: E402

SRC = (32, 0)
DST = (224, 0)
# the plain ground's colours in the card, as the texture stores them (5 bits a channel)
GROUND = {(112, 192, 160), (160, 208, 192), (24, 160, 104),
          (64, 184, 136), (64, 176, 128), (48, 144, 104)}  # (the shadow's soft rim)


def main():
    path = sys.argv[1]
    redo = '--redo' in sys.argv[2:]
    d = bytearray(open(path, 'rb').read())
    assert len(d) == 256 * 256 * 2, 'trees.rgba5551 must be 256x256'
    if not redo:
        assert all(struct.unpack_from('<H', d, 2 * tex(DST[0] + x, DST[1] + y))[0] & 1 == 0
                   for y in range(32) for x in range(32)), 'slot 224,0 not free (--redo to write over its own card)'
    kept = 0
    for y in range(32):
        for x in range(32):
            v = struct.unpack_from('<H', d, 2 * tex(SRC[0] + x, SRC[1] + y))[0]
            c = unpack(v)
            out = 0 if c is None or c in GROUND else v
            kept += out != 0
            struct.pack_into('<H', d, 2 * tex(DST[0] + x, DST[1] + y), out)
    open(path, 'wb').write(d)
    print('trunk decal at %d,%d: %d of 1024 texels kept' % (DST[0], DST[1], kept))


if __name__ == '__main__':
    main()
