#!/usr/bin/env python3
"""Every face drawn for one cell of a map: cell_faces.py RUN/shots/NAME x,y [x,y ...] [--mesh 0|1|2|3|trees|models]

Counts the cell's faces in the run's dumped meshes (WJPC_DUMP_TERRAIN_ALL=dump), by mesh and height: is its ground there, at which level,
is anything under or over it. A cell's face: its middle over the cell, seen at the row it is drawn on (z - h). See whatis.py for a pixel."""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import whatis  # noqa: E402


def main():
    a = sys.argv[1:]
    mesh = None
    if '--mesh' in a:
        i = a.index('--mesh')
        mesh = a[i + 1]
        del a[i:i + 2]
    s = whatis.Shot(a[0][:-4] if a[0].endswith('.png') else a[0])
    ox, oz = next(iter(s.origin.values()))
    for c in a[1:]:
        x, y = map(int, c.split(','))
        print('cell', x, y)
        for key, kind, P, t in s.src:
            if mesh and kind != mesh:
                continue
            m = P.mean(1)
            on = (m[:, 0] > x + ox) & (m[:, 0] < x + 1 + ox) & (m[:, 2] - m[:, 1] > y + oz) & (m[:, 2] - m[:, 1] < y + 1 + oz)
            n = Counter((round(float(p[:, 1].min()), 2), round(float(p[:, 1].max()), 2)) for p in P[on])
            for (lo, hi), k in sorted(n.items()):
                print('   %-7s h %5.2f .. %5.2f: %d' % (kind, lo, hi, k))


if __name__ == '__main__':
    main()
