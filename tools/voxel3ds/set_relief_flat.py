#!/usr/bin/env python3
"""Lay rectangles of one layout's relief cells flat at a height (px), in place.

usage: set_relief_flat.py RELIEF.bin LAYOUT_ID X0,Y0,X1,Y1:PX [X0,Y0,X1,Y1:PX ...] [--dry]
Only cells the relief records are changed (a cell it doesn't record is flat at 0 already); each rectangle inclusive.
Project QA 2026-12-03 (Brennan's Hoenn 3D review part 3, Magma Hideout 3F room 2: "looks like everything is leaning
towards the middle this needs fixed, check the heights in here"; the piece left of the right-hand machine "needs
fixed"): the room's machines stood at mixed heights and on sloping cells.
"""
import struct
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from flatten_model_floors import cells_of


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    dry = '--dry' in sys.argv
    path, lid = args[0], int(args[1])
    b = bytearray(open(path, 'rb').read())
    cells, unit, wide = cells_of(b, lid)
    for spec in args[2:]:
        rect, px = spec.split(':')
        x0, y0, x1, y1 = (int(v) for v in rect.split(','))
        px = int(px)
        assert px % unit == 0, 'height %d not a multiple of the layout unit %d' % (px, unit)
        changed, missing = 0, 0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                c = cells.get((x, y))
                if c is None:
                    missing += px != 0
                    continue
                if c[1] != [px] * 25:
                    changed += 1
                    if not dry:
                        struct.pack_into('<25h' if wide else '<25b', b, c[0] + 2, *([px // unit] * 25))
        print('layout %d %d,%d-%d,%d at %d px: %d cells changed%s' % (lid, x0, y0, x1, y1, px, changed,
              ', %d not in the relief (NOT set)' % missing if missing else ''))
    if not dry:
        open(path, 'wb').write(b)


if __name__ == '__main__':
    main()
