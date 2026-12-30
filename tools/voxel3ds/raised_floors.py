#!/usr/bin/env python3
"""The raised tatami floors of the houses stand 6 px over the entrance: raised_floors.py RELIEF.bin [LAYOUT ...]

Project QA Change 14 (Brennan, Dewford's first house: "needs to be fixed and 3D", "whole flooring needs to be 3D"). Eight rooms
have it (General / GenericBuilding tiles): a floor of mats that ends in a wooden edge (metatiles 0x318, 0x320) over the bare floor at
the door. In the drawing the edge's face is 6 px high. Here every square of the mats gets a height of 6 px in relief.bin and the
edge's own row comes down to the floor - so the furniture on the mats, whoever stands on them and the light all follow, as on a
hill outdoors. A layout without heights gets a record of its own. Run again it changes nothing.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relief_at import metatiles  # noqa: E402
from splice_relief import parse, ROW  # noqa: E402

ROOMS = (64, 67, 74, 102, 119, 122, 244, 299)
EDGE = (0x318, 0x320)
HIGH = 6


def store(p, path):
    """as splice_relief.py writes"""
    head = bytearray(p['head'])
    struct.pack_into('<H', head, 4, len(p['rows']))
    blob = head + b'\0' * (ROW * len(p['rows']))
    for i, (l, r, d) in enumerate(p['rows']):
        r = bytearray(r)
        struct.pack_into('<I', r, 8, len(blob))
        blob[8 + ROW * i:8 + ROW * (i + 1)] = r
        blob += d
    at = len(blob)
    blob += struct.pack('<HH', len(p['variants']), len(p['cells']))
    for v in p['variants'] + p['cells']:
        blob += v
    if p['edges']:
        h = bytearray(p['edge_head'])
        struct.pack_into('<H', h, 4, len(p['edges']))
        blob += h + b''.join(p['edges'])
    blob += struct.pack('<I', at) + b'CUTS'
    open(path, 'wb').write(blob)


def main():
    path, rooms = sys.argv[1], [int(v) for v in sys.argv[2:]] or ROOMS
    p = parse(path)
    assert p['side'] == 5
    rows = {l: (l, r, d) for l, r, d in p['rows']}
    for lid in rooms:
        w, h, m = metatiles(lid)
        edge = [y for y in range(h) if all(m[y * w + x] in EDGE for x in range(w))]
        assert len(edge) == 1, 'layout %d: no single wooden edge' % lid
        cells = b''
        for y in range(2, edge[0] + 1):
            for x in range(w):
                v = [HIGH] * 25 if y < edge[0] else [HIGH] * 5 + [4] * 5 + [0] * 15
                cells += bytes([x, y]) + struct.pack('<25b', *v)
        n = w * (edge[0] - 1)
        rows[lid] = (lid, struct.pack('<HHHHIh', lid, n, w, h, 0, 0), cells)
        print('layout %d: %d squares, the edge in row %d' % (lid, n, edge[0]))
    p['rows'] = [rows[k] for k in sorted(rows)]
    store(p, path)


if __name__ == '__main__':
    main()
