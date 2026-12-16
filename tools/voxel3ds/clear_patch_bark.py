#!/usr/bin/env python3
"""Clear the non-ground texels of one cell's ground patch of a building placement: clear_patch_bark.py IN OUT LAYOUT X Y [I J]

Project QA Change 13 (Brennan, Change 12 Route111_18 box 2, "Weird brown square."): Route 111's log fence corner
(layout 392, the placement at 20,137) carried in its ground patch for cell (0,0) a piece of the corner log's bark - a
dark square lying flat on the grass beside the 3D logs. A ground patch is the map's own paint under a model; every
texel of it that is not the grass (green over red, green at least blue) is made clear, so the terrain under it shows.
Cell (I, J) of the placement, default (0, 0). Only that cell's patch triangles' texel rectangle is touched.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16, u32


def idx(w, x, y):
    return ((y // 8) * (w // 8) + x // 8) * 64 + ((x & 1) | ((y & 1) << 1) | ((x & 2) << 1) | ((y & 2) << 2)
                                                  | ((x & 4) << 2) | ((y & 4) << 3))


def main():
    src, dst, lid, X, Y = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    ci, cj = (int(sys.argv[6]), int(sys.argv[7])) if len(sys.argv) > 7 else (0, 0)
    f = parse(src)
    hit = [p for p in f['places'] if (u16(p, 0), u16(p, 4), u16(p, 6)) == (lid, X, Y)]
    assert len(hit) == 1, 'placements there: %d' % len(hit)
    p = hit[0]
    n, fi = u16(p, 10), u32(p, 12)
    page = u16(f['pms'][u16(p, 2)], 2)
    w = u16(f['pages'][page], 0)
    V = [struct.unpack('<6f', f['verts'][i]) for i in range(fi, fi + n)]
    q = [v for k in range(0, len(V), 3)
         if all(ci <= V[k + j][0] <= ci + 1 and cj <= V[k + j][2] <= cj + 1 for j in range(3)) for v in V[k:k + 3]]
    assert q, 'no patch in that cell'
    u0, u1 = int(min(v[3] for v in q)), int(max(v[3] for v in q))
    v0, v1 = int(min(v[4] for v in q)), int(max(v[4] for v in q))
    t = bytearray(f['texels'][page])
    k = 0
    for y in range(v0, v1):
        for x in range(u0, u1):
            i = idx(w, x, y)
            c = struct.unpack_from('<H', t, 2 * i)[0]
            r, g, b = (c >> 11) & 31, (c >> 6) & 31, (c >> 1) & 31
            if c & 1 and not (g > r + 2 and g >= b):
                struct.pack_into('<H', t, 2 * i, c & 0xFFFE)
                k += 1
    f['texels'][page] = bytes(t)
    print('page %d texels %d..%d x %d..%d: %d cleared, %d bytes' % (page, u0, u1, v0, v1, k, write(f, dst)))


if __name__ == '__main__':
    main()
