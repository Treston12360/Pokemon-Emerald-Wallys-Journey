#!/usr/bin/env python3
"""Fill relief slits - a cell's edge row/column of lattice points sunk far under both the cell's own next points in and
the neighbour cell's points across that edge (a trench no wider than a lattice step: nothing walks there, and through it
the camera saw the black under the map). Such points are raised to the lower of the two.

usage: fill_relief_slits.py RELIEF.bin OUT.bin [LAYOUT_ID ...] [--min PX] [--dry]
  no LAYOUT_ID: every layout; --min: how far under both (px, default 24)

Project QA Change 13 (Brennan, Change 12 boxes "black box" / "black boxes" in Artisan Cave, Meteor Falls, Granite
Cave, Victory Road, Seafloor Cavern...): e.g. Artisan Cave B1F (layout 400) cell (19,22): its west column ran 16 -> 0 px
between its own 64 px and the 64 px of (18,22) - a black wedge in the cliff.
Format (VXL4): src/platform/voxel3d/voxel_relief.c; records of 27 bytes (x, y, 25 heights) - layouts with depths
(52-byte records) are skipped.
"""
import struct, sys

S = 5


def sb(v):
    return v - 256 if v >= 128 else v   # (heights are signed bytes)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    src, dst = args[0], args[1]
    only = {int(a) for a in args[2:]}
    mn = 24
    if '--min' in sys.argv:
        mn = int(sys.argv[sys.argv.index('--min') + 1]); only.discard(mn)
    dry = '--dry' in sys.argv
    b = bytearray(open(src, 'rb').read())
    n = struct.unpack_from('<H', b, 4)[0]
    total = 0
    for j in range(n):
        lid, cells, w, h, off = struct.unpack_from('<HHHHI', b, 8 + 14 * j)
        if (only and lid not in only) or (w & 0x4000):
            continue
        unit = 2 if h & 0x4000 else 1
        at = {(b[off + k * 27], b[off + k * 27 + 1]): off + k * 27 + 2 for k in range(cells)}
        fixes = []
        for (x, y), o in at.items():
            v = [sb(b[o + i]) * unit for i in range(25)]
            # (edge, neighbour cell, index of the edge point, index of the next point in, index across)
            for side in range(4):
                if side == 0:   nb = (x - 1, y); pts = [(r * S + 0, r * S + 1, r * S + 4) for r in range(S)]
                elif side == 1: nb = (x + 1, y); pts = [(r * S + 4, r * S + 3, r * S + 0) for r in range(S)]
                elif side == 2: nb = (x, y - 1); pts = [(0 * S + c, 1 * S + c, 4 * S + c) for c in range(S)]
                else:           nb = (x, y + 1); pts = [(4 * S + c, 3 * S + c, 0 * S + c) for c in range(S)]
                if nb not in at:
                    continue
                on = at[nb]
                for e, i_in, i_across in pts:
                    other = sb(b[on + i_across]) * unit
                    if v[e] + mn <= v[i_in] and v[e] + mn <= other:
                        fixes.append((x, y, e, v[e], min(v[i_in], other)))
        for x, y, e, old, new in fixes:
            o = at[(x, y)]
            if not dry:
                b[o + e] = (new // unit) & 0xFF
        if fixes:
            cellsfixed = sorted({(x, y) for x, y, *_ in fixes})
            print('layout', lid, len(fixes), 'points in', len(cellsfixed), 'cells', cellsfixed[:12], '...' if len(cellsfixed) > 12 else '')
            total += len(fixes)
    print('total points', total)
    if not dry:
        open(dst, 'wb').write(b)


if __name__ == '__main__':
    main()
