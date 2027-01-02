#!/usr/bin/env python3
"""crop_card.py BUILDINGS.bin LAYOUT X,Y W H [LEFT]: a flat card's picture cut to W columns and H rows, LEFT columns (0) off its left side.

A card (a model of two triangles) shows a rectangle of its page. The pages are packed tight: where the rectangle reaches past the
drawing, a corner of the next picture stands beside the card - the Battle Frontier's flags had a grey block and a green dash
at their foot, and a white and a dark line of a lamp beside the pole (Project QA Change 14). The card gets that much narrower and
shorter, what is left staying where it was. Every
placement of the same model changes with it. X,Y: the cell its placement starts at (list_models.py).
"""
import struct
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, u16  # noqa: E402


def main():
    path, lid, at, W, H = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), float(sys.argv[5])
    left = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
    x, y = map(int, at.split(','))
    f = parse(path)
    p = [q for q in f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)]
    if len(p) != 1:
        sys.exit('%d models start there' % len(p))
    k = u16(f['pms'][u16(p[0], 2)], 0)
    w, h, _, first, n, _ = struct.unpack('<BBHIII', bytes(f['models'][k]))
    n &= 0x7FFFFFFF
    if n != 6:
        sys.exit('model %d is no card: %d triangles' % (k, n // 3))
    v = [list(struct.unpack('<6f', bytes(q))) for q in f['verts'][first:first + n]]
    u0, u1 = min(q[3] for q in v), max(q[3] for q in v)
    v0, v1 = min(q[4] for q in v), max(q[4] for q in v)
    x0, x1 = [next(q[0] for q in v if q[3] == u) for u in (u0, u1)]
    h0, h1 = [next(q[1] for q in v if q[4] == t) for t in (v0, v1)]
    raw = bytearray(f['raw'])
    start = f['vert_end'] - 24 * len(f['verts'])
    for i, q in enumerate(v):
        u = min(max(q[3], u0 + left), u0 + left + W)
        q[0], q[3] = x0 + (x1 - x0) * (u - u0) / (u1 - u0), u
        if q[4] > v0 + H:
            q[1], q[4] = h0 + (h1 - h0) * H / (v1 - v0), v0 + H
        struct.pack_into('<6f', raw, start + 24 * (first + i), *q)
    open(path, 'wb').write(raw)
    print('model %d: %gx%g -> %gx%g pixels, %d placements' % (k, u1 - u0, v1 - v0, min(W, u1 - u0), min(H, v1 - v0),
                                                              sum(u16(f['pms'][u16(q, 2)], 0) == k for q in f['places'])))


if __name__ == '__main__':
    main()
