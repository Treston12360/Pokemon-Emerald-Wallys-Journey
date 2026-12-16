#!/usr/bin/env python3
"""Give a model's flat floor triangles the room's floor tile: paint_patch_floor.py IN OUT LAYOUT X Y FLOOR.png DZ0 DZ1

Project QA Change 13 (Brennan, Change 12 MagmaHideout_2F_1R_00 box 0, "weird rock here"): the Magma Hideout 2F
machines (layout 337, placements (14,16) and (16,16)) stand one cell deep on the drawing's last row; the two rows
behind them are flat triangles of the model 1/64 over the floor, with gaps between them, textured from a part of
their page that is shared with the machines' own side pictures (the floor pixels of the drawing in the side
picture's holes): a pale striped slab behind the machines, the terrain's machine drawing showing in the gaps.

For every placement at (X, Y) (a machine and its variants), every triangle of its model that lies flat (y under
0.05) between DZ0 and DZ1 cells south of the placement's origin:
- its corners are moved out to the cell line they stop short of (within 0.1 past a line, or 0.25 short of the
  next), closing the gaps;
- it is textured from a new strip of 16 texel rows added at the bottom of the model's page, painted with FLOOR.png
  (a 16x16 picture of the room's floor metatile; Magma Hideout: 0x308, tools/voxel3ds/data/magma_floor_308.png)
  repeated - so the floor runs on unbroken behind the machine. (Painting the old texels in place spoiled the
  side pictures that share them.) Coordinates are pulled half a texel in from each triangle's edges.
The page is grown once (the strip is reused if the page already ends in it). A model is shared by every room it
is found again in (the Magma machines: layouts 336, 337, 341, all on the same floor), so the change shows in each;
the tool lists them.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16, u32
from clear_patch_bark import idx
from PIL import Image


def grow_page(f, page, floor):
    """Add 16 rows of floor tile at the bottom of PAGE (or find them already there); their first row."""
    p = f['pages'][page]
    w, h = u16(p, 0), u16(p, 2)
    assert not h & 0x8000, 'page with a glass mask'
    t = bytearray(f['texels'][page])

    def px(x, y):
        r, g, b = floor[x % 16, y % 16]
        return ((r >> 3) << 11) | ((g >> 3) << 6) | ((b >> 3) << 1) | 1
    if h >= 16 and all(struct.unpack_from('<H', t, 2 * idx(w, x, h - 16 + y))[0] == px(x, y)
                       for y in range(16) for x in range(w)):
        return h - 16
    t += bytes(w * 16 * 2)
    for y in range(16):
        for x in range(w):
            struct.pack_into('<H', t, 2 * idx(w, x, h + y), px(x, y))
    struct.pack_into('<H', p, 2, h + 16)
    f['texels'][page] = bytes(t)
    return h


def main():
    src, dst, lid, X, Y, png = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
    z0, z1 = float(sys.argv[7]), float(sys.argv[8])
    floor = Image.open(png).convert('RGB').load()
    f = parse(src)
    hit = [p for p in f['places'] if (u16(p, 0), u16(p, 4), u16(p, 6)) == (lid, X, Y)]
    assert hit, 'no placement there'
    for pmi in sorted({u16(p, 2) for p in hit}):
        pm = f['pms'][pmi]
        mi, page = u16(pm, 0), u16(pm, 2)
        users = [(u16(p, 0), u16(p, 4), u16(p, 6)) for p in f['places'] if u16(f['pms'][u16(p, 2)], 0) == mi]
        print('model %d placed at %s' % (mi, users))
        w = u16(f['pages'][page], 0)
        m = f['models'][mi]
        fi, n = u32(m, 4), u32(m, 8) & 0x7FFFFFFF
        tri = []
        for a in range(fi, fi + n, 3):
            V = [list(struct.unpack('<6f', f['verts'][a + j])) for j in range(3)]
            if max(v[1] for v in V) < 0.05 and all(z0 - 1e-3 <= v[2] <= z1 + 1e-3 for v in V):
                tri.append((a, V))
        if not tri:
            print('model %d: no flat triangles there' % mi)
            continue
        row = grow_page(f, page, floor)
        for a, V in tri:
            for v in V:
                fz = v[2] - int(v[2])
                if 0 < fz <= 0.1:
                    v[2] = float(int(v[2]))
                elif fz >= 0.75:
                    v[2] = float(int(v[2]) + 1)
            cz = int(min(v[2] for v in V) + 1e-6)
            assert max(v[2] for v in V) <= cz + 1 + 1e-6, 'a triangle over more than one cell deep'
            assert max(v[0] for v in V) * 16 <= w, 'wider than the page'
            for v in V:
                v[3], v[4] = v[0] * 16, row + (v[2] - cz) * 16
            us, vs = [v[3] for v in V], [v[4] for v in V]
            for v in V:
                v[3] += 0.5 if v[3] == min(us) else -0.5 if v[3] == max(us) else 0
                v[4] += 0.5 if v[4] == min(vs) else -0.5 if v[4] == max(vs) else 0
            for j in range(3):
                f['verts'][a + j] = bytearray(struct.pack('<6f', *V[j]))
        print('model %d page %d: %d triangles on the floor strip at row %d' % (mi, page, len(tri), row))
    print('%d bytes' % write(f, dst))


if __name__ == '__main__':
    main()
