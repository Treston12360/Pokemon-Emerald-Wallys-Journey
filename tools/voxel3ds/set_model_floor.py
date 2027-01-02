#!/usr/bin/env python3
"""set_model_floor.py BUILDINGS.bin LAYOUT X,Y METATILE : the floor drawn under the models that start at X,Y becomes this metatile (hex).

For a rail or a wall whose generator took the wrong floor (Project QA Change 14, the islands' harbour, 405: its south railing stands over the
sea, not on the dock's green floor: `405 0,12 170`). list_models.py prints the present one ("ground")."""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16  # noqa: E402


def main():
    path, lid, at, mt = sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4], 16)
    x, y = map(int, at.split(','))
    f = parse(path)
    n = 0
    for i, p in enumerate(f['places']):
        if (u16(p, 0), u16(p, 4), u16(p, 6)) != (lid, x, y):
            continue
        q = bytearray(p)
        print('#%d model page %d: floor %03X -> %03X' % (i, u16(p, 2), u16(p, 8), mt))
        struct.pack_into('<H', q, 8, mt)
        f['places'][i] = bytes(q)
        n += 1
    if not n:
        sys.exit('no model starts there')
    write(f, path)


if __name__ == '__main__':
    main()
