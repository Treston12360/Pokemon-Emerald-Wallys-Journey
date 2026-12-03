#!/usr/bin/env python3
"""Lay the ground under a cave's models (buildings.bin placements) flat, at the floor in front of them.

usage: flatten_model_floors.py RELIEF.bin BUILDINGS.bin LAYOUT_ID [LAYOUT_ID...] [--dry] [--at=LID:X,Y:PX ...]
  --at: that model's floor at PX instead (a machine standing at a step between two floors: the lower one)

Project QA 2026-12-03 (Brennan's Hoenn 3D review, Magma Hideout: "buildings are wrong, not bult right and falling
apart", "building is done incorrectly, falling apart"; on the fixes page "Buildings need fixed", "Buildings are still
messed up"): cave_relief.py made each room's floors at the heights its stairs climb and ramps between them, and the
team's machines stood across those ramps - the model at one height, the ground under it sloping through it, the
ground's drawing of the machine peeking out round it (a flat frame beside each one). Every cell of a model's
footprint takes the height of the floor right in front of it (the cells south of its bottom row: their north edge,
the median), so the machine stands on that floor and the ground under it is hidden. In place.
"""
import struct
import sys


def cells_of(b, lid):
    n = struct.unpack_from('<H', b, 4)[0]
    for i in range(n):
        lidr, count, w, hh, off = struct.unpack_from('<HHHHI', b, 8 + 14 * i)
        if lidr != lid:
            continue
        unit = 2 if hh & 0x4000 else 1
        wide = bool(w & 0x4000)
        stride = 52 if wide else 27
        out = {}
        for k in range(count):
            o = off + k * stride
            fmt = '<25h' if wide else '<25b'
            out[(b[o], b[o + 1])] = (o, [unit * v for v in struct.unpack_from(fmt, b, o + 2)])
        return out, unit, wide
    return {}, 1, False


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    at = {}
    for a in sys.argv[1:]:
        if a.startswith('--at='):
            l, xy, px = a[5:].split(':')
            at[(int(l),) + tuple(int(v) for v in xy.split(','))] = int(px)
    rpath, bpath, lids = args[0], args[1], [int(v) for v in args[2:]]
    b = bytearray(open(rpath, 'rb').read())
    sys.path.insert(0, __file__.rsplit('/', 1)[0])
    from splice_buildings import parse, u16
    f = parse(bpath)
    for lid in lids:
        cells, unit, wide = cells_of(b, lid)
        for p in [p for p in f['places'] if u16(p, 0) == lid]:
            m = f['models'][u16(f['pms'][u16(p, 2)], 0)]
            x0, y0, w, h = u16(p, 4), u16(p, 6), m[0], m[1]
            front = []
            for x in range(x0, x0 + w):
                c = cells.get((x, y0 + h))
                front += c[1][:5] if c else [0] * 5
            front.sort()
            target = at.get((lid, x0, y0), front[len(front) // 2])
            target -= target % unit
            changed, missing = 0, 0
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    c = cells.get((x, y))
                    if c is None:
                        missing += target != 0
                        continue
                    if c[1] != [target] * 25:
                        changed += 1
                        if not dry:
                            struct.pack_into('<25h' if wide else '<25b', b, c[0] + 2, *([target // unit] * 25))
            print('layout %d model at %d,%d (%dx%d): floor %d px, %d cells laid flat%s'
                  % (lid, x0, y0, w, h, target, changed, ', %d cells not in the relief (left)' % missing if missing else ''))
    if not dry:
        open(rpath, 'wb').write(b)


if __name__ == '__main__':
    main()
