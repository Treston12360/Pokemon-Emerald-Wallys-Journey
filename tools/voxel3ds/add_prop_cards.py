#!/usr/bin/env python3
"""Project QA Change 9 (Brennan 2026-12-12): props drawn flat on the ground get cards in voxel/trees.rgba5551 (their
metatile's upper layer, 16x16), stood by voxel_tree.c as mounds of their own drawing (EmitRockMound, kPropMounds):

  (0, 192)   Slateport 0x243 - the round bushes by the Pokemon Center ("these need to be 3D")
  (16, 192)  Lilycove 0x2A2  - the white urn on the beach ("needs to be 3D")
  (32, 192)  Lilycove 0x240  - the white float with the yellow ball by it, on the water
  (96, 240)  Ever Grande 0x23B - its round bushes (0x220, 0x23F the same drawing; "these bushes are not 3D")
  (144, 240) Mossdeep 0x300   - the white rock by the cliff ("rock not 3D")
  (160, 240) Battle Frontier east 0x202 - its round bushes (0x203 the same drawing; Change 11)
  (112, 240) Ever Grande 0x233 - its hedge ("these hedge bushes are not 3D"); (128, 240) 0x234 the other half

The Lilycove two keep their own colours (voxel_gl.c: not recoloured for the season, kPropKeepColour).

usage: add_prop_cards.py TREES.rgba5551 (rewritten in place; slots must be free)
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from metatile_art import metatile_image  # noqa: E402
from add_mossdeep_tree_cards import tex, pack  # noqa: E402

CARDS = [('slateport', 0x243, 0, 192), ('lilycove', 0x2A2, 16, 192), ('lilycove', 0x240, 32, 192),
         ('ever_grande', 0x23B, 96, 240), ('ever_grande', 0x233, 112, 240), ('ever_grande', 0x234, 128, 240),
         ('mossdeep', 0x300, 144, 240),
         # (Change 11: the Battle Frontier's round bushes, east side 0x202/0x203 - "these bushes need to be 3D")
         ('battle_frontier_outside_east', 0x202, 160, 240)]

def main():
    path = sys.argv[1]
    d = bytearray(open(path, 'rb').read())
    for sec, mt, cx, cy in CARDS[int(sys.argv[2]) if len(sys.argv) > 2 else 0:]:
        im = metatile_image('general', sec, mt, layers=(1,))
        for y in range(16):
            for x in range(16):
                assert struct.unpack_from('<H', d, 2 * tex(cx + x, cy + y))[0] & 1 == 0, 'slot not free'
                struct.pack_into('<H', d, 2 * tex(cx + x, cy + y), pack(im.getpixel((x, y))))
    open(path, 'wb').write(d)

if __name__ == '__main__':
    main()
