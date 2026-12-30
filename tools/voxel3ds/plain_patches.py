#!/usr/bin/env python3
"""Plain ground under chosen models: plain_patches.py IN OUT LAYOUT X0 Y0 X1 Y1 [--ground MT] [LAYOUT X0 Y0 X1 Y1 ...]

A placement may carry ground patches: a square of ground a cell, cut from its model's picture page, for what the map's
drawing shows round the thing. Where such a patch holds something else - a piece of a drawn tree, or, on Route 111, pieces of
other models' pictures (rock, flowers: the page had been laid out anew) - it lies on the floor under the model. Every
placement whose north-west cell is in the box loses its patches: its squares are then drawn as its ground metatile
(--ground: another one for that box). Project QA Change 14 (Brennan, Route 111: "what is under the steps, should just be
normal ground"; Route 110: "part of a 2D tree still remains here").
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, u16, write  # noqa: E402


def main():
    a = sys.argv[1:]
    src, dst, a = a[0], a[1], a[2:]
    f = parse(src)
    while a:
        lid, x0, y0, x1, y1 = (int(v) for v in a[:5])
        a = a[5:]
        ground = None
        if a and a[0] == '--ground':
            ground, a = int(a[1], 0), a[2:]
        n = 0
        for q in f['places']:
            if u16(q, 0) == lid and x0 <= u16(q, 4) <= x1 and y0 <= u16(q, 6) <= y1 and (u16(q, 10) or ground is not None):
                struct.pack_into('<H', q, 10, 0)
                if ground is not None:
                    struct.pack_into('<H', q, 8, ground)
                n += 1
        print('layout %d, %d,%d-%d,%d: %d placements on plain ground' % (lid, x0, y0, x1, y1, n))
    write(f, dst)


if __name__ == '__main__':
    main()
