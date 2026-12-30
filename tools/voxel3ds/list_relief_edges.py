#!/usr/bin/env python3
"""List the edge fills of a layout (what the land past its edges is made of), in the order the game looks them up.

usage: list_relief_edges.py RELIEF.bin LAYOUT_ID      (layout numbers from 1; see add_relief_edge.py)
"""
import struct
import sys

b = open(sys.argv[1], 'rb').read()
lid = int(sys.argv[2])
i = b.rfind(b'EDGE', 0, len(b) - 8)
n = struct.unpack_from('<H', b, i + 4)[0]
for k in range(n):
    l, e, fl, f, la, tp, *mt = struct.unpack_from('<HBBhhH4H', b, i + 8 + 18 * k)
    if l != lid:
        continue
    top = tp - 0x10000 if tp & 0x8000 else tp & 0x3FF
    print('#%d %s %s metatiles %s%s%s%s%s%s%s%s' % (
        k, {1: 'W', 2: 'E', 4: 'N', 8: 'S'}.get(e & 15, '?'), 'all' if f < 0 else '%d-%d' % (f, la),
        ','.join('%03X' % m for m in (mt if len(set(mt)) > 1 else mt[:1])), ' water' if fl >> 4 else '',
        ' top %d px' % top if fl & 2 else '', ' flat' if fl & 8 else '', ' sparse' if fl & 4 else '',
        ' scatter' if fl & 1 else '', ' extrude' + (' falls' if e & 64 else ' by-slope' if e & 32 else '') + (' inset %d' % top if top and not fl & 2 else '') if e & 16 else '',
        ' reach %d' % (tp >> 10) if not tp & 0x8000 and tp >> 10 else ''))
