#!/usr/bin/env python3
"""Print the ground heights a map stands with (relief.bin), as a grid or one cell whole.

usage: relief_at.py LAYOUT x0 y0 x1 y1        each cell: its middle height in px (16 = one level), '..' none;
                                              a cell that is not flat as north-west/south-east corner heights
       relief_at.py LAYOUT x y                one cell: its 5 x 5 lattice, north to south
       LAYOUT: a map's layout name without _Layout, or its number (data/layouts/layouts.json counted from 1)
       --file RELIEF.bin (default pc_data/voxel/relief.bin), --mt adds each cell's metatile
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def layout_number(name):
    if name.isdigit():
        return int(name)
    ls = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    for i, l in enumerate(ls):
        if l and l.get('name', '').replace('_Layout', '').lower() == name.lower():
            return i + 1
    sys.exit('no layout ' + name)


def cells(path, lid):
    """{(x, y): [25 heights px]} of a layout"""
    b = open(path, 'rb').read()
    n = struct.unpack_from('<H', b, 4)[0]
    for i in range(n):
        lidr, count, w, hh, off = struct.unpack_from('<HHHHI', b, 8 + 14 * i)
        if lidr != lid:
            continue
        unit = 2 if hh & 0x4000 else 1
        wide = bool(w & 0x4000)
        stride = 52 if wide else 27
        out = {}
        for k in range(count):
            o = off + k * stride
            out[(b[o], b[o + 1])] = [v * unit for v in struct.unpack_from('<25h' if wide else '<25b', b, o + 2)]
        return out
    return {}


def metatiles(lid):
    ls = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    L = ls[lid - 1]
    d = open(os.path.join(ROOT, L['blockdata_filepath']), 'rb').read()
    return L['width'], L['height'], [v & 0x3FF for v in struct.unpack('<%dH' % (len(d) // 2), d)]


def main():
    a = sys.argv[1:]
    path = os.path.join(ROOT, 'pc_data/voxel/relief.bin')
    if '--file' in a:
        i = a.index('--file')
        path = a[i + 1]
        del a[i:i + 2]
    mt = '--mt' in a
    a = [v for v in a if v != '--mt']
    lid = layout_number(a[0])
    c = cells(path, lid)
    w, h, m = metatiles(lid)
    v = [int(k) for k in a[1:]]
    if len(v) == 2:
        g = c.get((v[0], v[1]))
        print('layout', lid, 'cell', v[0], v[1], 'metatile %03X' % m[v[1] * w + v[0]], '' if g else 'no relief (flat at 0)')
        for r in range(5 if g else 0):
            print('   ' + ' '.join('%4d' % k for k in g[5 * r:5 * r + 5]))
        return
    x0, y0, x1, y1 = v
    print('      ' + ''.join('%8d' % x for x in range(x0, x1 + 1)))
    for y in range(y0, y1 + 1):
        row = []
        for x in range(x0, x1 + 1):
            g = c.get((x, y))
            t = '..' if g is None else str(g[12]) if len(set(g)) == 1 else '%d/%d' % (g[0], g[24])
            if mt and 0 <= x < w and 0 <= y < h:
                t += ':%03X' % m[y * w + x]
            row.append('%8s' % t)
        print('%4d  ' % y + ''.join(row))


if __name__ == '__main__':
    main()
