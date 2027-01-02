#!/usr/bin/env python3
"""clear_texels.py BUILDINGS.bin LAYOUT X,Y U0,V0,U1,V1 [--colour RRGGBB[,RRGGBB]] : a rectangle of a model's own picture made clear.

U and V as list_models.py prints them for the model whose placement starts at X,Y (U1 and V1 not included). For a line of the drawing left
on a strip of floor (Project QA Change 14, Dewford's hall and Lilycove's fan club: the grey line beside a wall, "weird line", "fix this line"): with those
texels clear the map's own floor shows, which lies right under it. --colour: only texels of these colours. Refused when a face of another
model reads the same texels.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16  # noqa: E402


def spread(x, y, w):
    return ((y // 8) * (w // 8) + x // 8) * 64 + ((x & 1) | ((y & 1) << 1) | ((x & 2) << 1) | ((y & 2) << 2) | ((x & 4) << 2) | ((y & 4) << 3))


def main():
    a = sys.argv[1:]
    only = None
    if '--colour' in a:
        i = a.index('--colour')
        only = set()
        for c in a[i + 1].split(','):
            r, g, b = (int(c[k:k + 2], 16) for k in (0, 2, 4))
            only.add((r >> 3) << 11 | (g >> 3) << 6 | (b >> 3) << 1 | 1)
        del a[i:i + 2]
    path, lid = a[0], int(a[1])
    x, y = map(int, a[2].split(','))
    u0, v0, u1, v1 = map(int, a[3].split(','))
    f = parse(path)
    mine = {u16(p, 2) for p in f['places'] if (u16(p, 0), u16(p, 4), u16(p, 6)) == (lid, x, y)}
    if len(mine) != 1:
        sys.exit('%d models start there' % len(mine))
    pm = f['pms'][mine.pop()]
    k, page = u16(pm, 0), u16(pm, 2)
    ox, oy = struct.unpack_from('<hh', pm, 4)
    X0, Y0, X1, Y1 = ox + u0, oy + v0, ox + u1, oy + v1
    for q in f['pms']:
        if u16(q, 2) != page or u16(q, 0) == k:
            continue
        px, py = struct.unpack_from('<hh', q, 4)
        first, n = struct.unpack('<BBHIII', bytes(f['models'][u16(q, 0)]))[3:5]
        n &= 0x7FFFFFFF
        for t in range(first, first + n, 3):
            uv = [struct.unpack_from('<2f', f['verts'][t + j], 12) for j in range(3)]
            a0, a1 = min(c[0] for c in uv) + px, max(c[0] for c in uv) + px
            b0, b1 = min(c[1] for c in uv) + py, max(c[1] for c in uv) + py
            if a0 < X1 - 1e-3 and a1 > X0 + 1e-3 and b0 < Y1 - 1e-3 and b1 > Y0 + 1e-3:
                sys.exit('model %d reads the same texels (%.1f..%.1f, %.1f..%.1f)' % (u16(q, 0), a0, a1, b0, b1))
    w = u16(f['pages'][page], 0)
    tex = bytearray(f['texels'][page])
    done = 0
    for j in range(Y0, Y1):
        for i in range(X0, X1):
            at = 2 * spread(i, j, w)
            c = struct.unpack_from('<H', tex, at)[0]
            if c & 1 and (only is None or c in only):
                struct.pack_into('<H', tex, at, 0)
                done += 1
    f['texels'][page] = bytes(tex)
    write(f, path)
    print('model %d, page %d: %d texels clear' % (k, page, done))


if __name__ == '__main__':
    main()
