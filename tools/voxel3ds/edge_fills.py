#!/usr/bin/env python3
"""What stands past every map's edges (relief.bin's EDGE block) as a readable list, and that list back into relief.bin.

usage: edge_fills.py dump  RELIEF.bin [FILE]      write the fills as a list (default: edge_fills.json beside this tool)
       edge_fills.py apply RELIEF.bin [FILE]      put the list's fills into RELIEF.bin, in place of the ones it holds

edge_fills.json is kept with the game: after relief.bin is made anew by the 3DS generator, `apply` brings back every fill
made by hand (add_relief_edge.py, carry_edge.py) in one go. The game takes the first fill of an edge that covers a cell.
Run `dump` after changing fills.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SIDE = {1: 'W', 2: 'E', 4: 'N', 8: 'S'}


def block(b):
    assert b[:4] == b'VXL4' and b[-4:] == b'CUTS'
    tail = len(b) - 8
    i = b.rfind(b'EDGE', 0, tail)
    n = struct.unpack_from('<H', b, i + 4)[0]
    assert i >= 0 and i + 8 + 18 * n == tail
    return i, n, tail


def main():
    what, path = sys.argv[1], sys.argv[2]
    lst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'edge_fills.json')
    names = [l.get('name', '').replace('_Layout', '') if l else '' for l in
             json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']]
    b = bytearray(open(path, 'rb').read())
    i, n, tail = block(b)
    if what == 'dump':
        out = []
        for k in range(n):
            lid, e, fl, f, l, top, m0, m1, m2, m3 = struct.unpack_from('<HBBhhH4H', b, i + 8 + 18 * k)
            out.append('{"map": %s, "edge": "%s", "cells": [%d, %d], "tiles": "%03X %03X %03X %03X", "carried": %d, "flags": %d, "top": %d}'
                       % (json.dumps(names[lid - 1]), SIDE[e & 15], f, l, m0, m1, m2, m3, e >> 4, fl, top))
        open(lst, 'w').write('[\n ' + ',\n '.join(out) + '\n]\n')
        print('%d fills -> %s' % (n, lst))
        return
    recs = b''
    back = {v: k for k, v in SIDE.items()}
    d = json.load(open(lst))
    for q in d:
        recs += struct.pack('<HBBhhH4H', names.index(q['map']) + 1, back[q['edge']] | q['carried'] << 4, q['flags'],
                            q['cells'][0], q['cells'][1], q['top'], *(int(t, 16) for t in q['tiles'].split()))
    b[i + 8:tail] = recs
    struct.pack_into('<H', b, i + 4, len(d))
    open(path, 'wb').write(b)
    print('%d fills -> %s' % (len(d), path))


if __name__ == '__main__':
    main()
