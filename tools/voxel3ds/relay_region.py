#!/usr/bin/env python3
"""Lay a piece of an outdoor cliff again from its drawing, to fit what stands round it.

usage: relay_region.py RELIEF.bin LAYOUT x0,y0,x1,y1 [--out FILE] [--as X,Y,MT ...] [--pin X,Y,PX ...] [--show]

cliff_levels.py's rules (a drawn cliff is one level) for the squares of the region alone; the squares outside keep the heights they have
and hold its edges. For the spots where the generated heights went wrong among right ones: a block standing out of a slope, a face
turned round. The region's cut records are dropped (they were for the old heights) unless --cuts is given.
--as X,Y,MT: read that square as if tile MT (hex) were drawn there. --pin X,Y,PX: that square flat at PX pixels.
First used at Ever Grande City, left of the waterfall (Project QA Change 14)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cliff_levels as cl  # noqa: E402
import drop_relief_cuts  # noqa: E402
from cave_levels import write  # noqa: E402
from relief_at import layout_number  # noqa: E402
from splice_relief import parse  # noqa: E402


def main():
    a = sys.argv[1:]

    def many(name, base):
        out = []
        while name in a:
            i = a.index(name)
            q = a[i + 1].split(',')
            out.append((int(q[0]), int(q[1]), int(q[2], base)))
            del a[i:i + 2]
        return out
    read_as, pin = many('--as', 16), many('--pin', 10)
    out = None
    if '--out' in a:
        i = a.index('--out')
        out = a[i + 1]
        del a[i:i + 2]
    show, cuts = '--show' in a, '--cuts' in a
    path, lid, box = [v for v in a if not v.startswith('--')][:3]
    lid, (x0, y0, x1, y1) = layout_number(lid), (int(v) for v in box.split(','))
    out = out or path
    falls = {0x0B3, 0x0B9, 0x0BB, 0x0BC}
    cl.C.FRONT |= falls
    cl.C.FACE |= falls
    s = cl.Cliffs(lid, path)
    for x, y, mt in read_as:
        s.m[y * s.w + x] = mt
    s.up = list(range(s.w * s.h * 4))
    s.build()
    s.ground = []
    held = {}
    for y in range(max(0, y0 - 4), min(s.h, y1 + 5)):
        for x in range(max(0, x0 - 4), min(s.w, x1 + 5)):
            if x0 <= x <= x1 and y0 <= y <= y1:
                continue
            g = s.old.get((x, y), [0] * 25)
            for k, q in ((0, 0), (1, 4), (2, 20), (3, 24)):
                held.setdefault(s.find(s.v(x, y, k)), []).append(g[q] / 16.0)
    fixed = {f: sum(v) / len(v) for f, v in held.items()}
    for x, y, px in pin:
        for k in range(4):
            fixed[s.find(s.v(x, y, k))] = px / 16.0
    # (the rest of the map says nothing here)
    rows = s.rows
    near = {s.find(s.v(x, y, k)) for y in range(max(0, y0 - 1), min(s.h, y1 + 2)) for x in range(max(0, x0 - 1), min(s.w, x1 + 2)) for k in range(4)}
    s.rows = lambda: ((p, q, d, w) for p, q, d, w in rows() if s.find(p) in near and s.find(q) in near)
    s.X = s.solve(fixed)
    new = {(x, y): s.lattice(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    if show:
        for y in range(y0, y1 + 1):
            print('%3d ' % y + ' '.join('%9s' % ('%d' % g[12] if min(g) == max(g) else '%d/%d' % (g[0], g[24])) for g in (new[x, y] for x in range(x0, x1 + 1))))
    write(path, lid, new, out)
    if not cuts:
        old = ['%d,%d' % (c[2], c[3]) for c in parse(out)['cells'] if c[0] | c[1] << 8 == lid and x0 <= c[2] <= x1 and y0 <= c[3] <= y1]
        if old:
            sys.argv = ['drop_relief_cuts.py', out, str(lid)] + old
            drop_relief_cuts.main()
    print('%d squares -> %s' % (len(new), out))


if __name__ == '__main__':
    main()
