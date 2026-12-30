#!/usr/bin/env python3
"""Raise a layout's northern rows, blended into the rows south of them, in place (relief.bin VXL4, narrow cells).

usage: raise_relief_rows.py RELIEF.bin LAYOUT_ID DELTA_PX FULL_ROW END_ROW

Every lattice point in a row up to FULL_ROW (map rows, inclusive) is raised DELTA_PX; from there to END_ROW the raise
falls off in a straight line, lattice row by lattice row, to nothing at END_ROW's south edge. Keep that run short (one
row: a slope like the map's own terraces) - over several rows the cliff shapes in the cells were bent (crumbled rock),
and raising a row at a time left steps with no face (dark seams). The cut records of the
raised cells keep their foot under the ground (it is raised by the cell's centre's share).

Project QA Change 13 (Brennan 2026-12-17 15:44: "Mt chimneys north part looks way too low compared to the rest of the
south"; asked which part: "Whole north half"): Mt Chimney (136) rows 0-12 lay mostly under its summit plateau (176 px).
"""
import struct, sys

S = 5


def main():
    path, lid, delta, full, end = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    b = bytearray(open(path, 'rb').read())
    n = struct.unpack_from('<H', b, 4)[0]
    for i in range(n):
        l, count, w, h, off = struct.unpack_from('<HHHHI', b, 8 + 14 * i)
        if l == lid:
            break
    else:
        sys.exit('no layout %d' % lid)
    assert not (w & 0x4000), 'wide cells: not handled'
    unit = 2 if h & 0x4000 else 1
    lo_y, hi_y = 4 * (full + 1), 4 * (end + 1)   # lattice rows: full raise up to lo_y, none from hi_y

    def share(Y):
        if Y <= lo_y:
            return 1.0
        if Y >= hi_y:
            return 0.0
        return (hi_y - Y) / float(hi_y - lo_y)

    centre = {}
    clipped = 0
    for k in range(count):
        o = off + k * 27
        x, y = b[o], b[o + 1]
        if y > end:
            continue
        for r in range(S):
            for c in range(S):
                v = struct.unpack_from('b', b, o + 2 + r * S + c)[0] * unit + delta * share(4 * y + r)
                q = int(round(v / unit))
                if q > 127 or q < -128:
                    clipped += 1
                struct.pack_into('b', b, o + 2 + r * S + c, max(-128, min(127, q)))
        centre[(x, y)] = int(round(delta * share(4 * y + 2)))
    cut_at = struct.unpack_from('<I', b, len(b) - 8)[0]
    nv, nc = struct.unpack_from('<HH', b, cut_at)
    o = cut_at + 4 + 36 * nv
    moved = 0
    for k in range(nc):
        r = o + 14 * k
        l, x, y = struct.unpack_from('<HBB', b, r)
        if l == lid and (x, y) in centre:
            foot = struct.unpack_from('<h', b, r + 6)[0]
            struct.pack_into('<h', b, r + 6, foot + centre[(x, y)])
            moved += 1
    open(path, 'wb').write(b)
    print('raised', len(centre), 'cells;', moved, 'cut records; clipped points', clipped)


if __name__ == '__main__':
    main()
