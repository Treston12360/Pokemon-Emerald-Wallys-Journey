#!/usr/bin/env python3
"""Add deck records to pc_data/voxel/buildings.bin (VXB9): cells where the 3D view lifts whoever stands there.

usage: add_decks.py BUILDINGS.bin LAYOUT_ID Y X0 X1 TOP [BOTTOM] [ELEVATION]
  one record per cell x0..x1 of row y; TOP/BOTTOM in sixteenths of a tile (the lift at the cell's north and south
  edge, voxel_building.c VoxelBuildings_DeckAt); ELEVATION 0 = whoever stands there.

Wally's Journey (Project Prism, 2026-12-04). NOT RUN: pc_data/voxel/ is claimed by Project ARIA (docs/WORK_CLAIMS.md) -
this is a proposal for Treston: python3 tools/prism/add_decks.py pc_data/voxel/buildings.bin 108 7 22 25 12
(LAYOUT_MOSSDEEP_CITY_GYM = 108; the podium model at (22,7) is 4x2 cells, 12 px high). Brennan's red box on the day-10 review - Tate and Liza "look like they're
behind the podium. They need to be on top of it in the pink area." They stand on row 7 of the Mossdeep Gym, which the
game draws as part of the podium (model 12 px high over rows 7-8); the 3D view drew them at floor level behind it.
The records go in sorted (layout, y, x); everything after them moves by 8 bytes a record: the pages' texel offsets
and the ANIM table's offset move with it. Cells already holding a deck are left as they are.
"""
import struct, sys


def main():
    path, layout, y, x0, x1, top = sys.argv[1], *map(int, sys.argv[2:7])
    bottom = int(sys.argv[7]) if len(sys.argv) > 7 else top
    elev = int(sys.argv[8]) if len(sys.argv) > 8 else 0
    b = bytearray(open(path, 'rb').read())
    assert b[:4] == b'VXB9'
    pages, models, pms, places, hb, masks = struct.unpack_from('<6H', b, 4)
    variants, decks, conds = struct.unpack_from('<3H', b, 20)
    o = 28 + 8 * pages + 16 * models + 8 * pms + 16 * places
    o += hb + (hb & 1) + 2 * hb + 32 * masks + hb + (hb & 1) + 6 * variants
    deck_at = o
    rows = [bytes(b[deck_at + 8 * i: deck_at + 8 * i + 8]) for i in range(decks)]
    key = lambda r: (struct.unpack_from('<H', r, 0)[0], r[3], r[2])
    have = {key(r) for r in rows}
    new = [struct.pack('<H6B', layout, x, y, top, bottom, elev, 0) for x in range(x0, x1 + 1)]
    new = [r for r in new if key(r) not in have]
    if not new:
        print('nothing to add')
        return
    rows = sorted(rows + new, key=key)
    add = 8 * len(new)
    assert add % 4 == 0, 'an odd number of records would move the vertices\' padding: add them in pairs'
    out = b[:deck_at] + b''.join(rows) + b[deck_at + 8 * decks:]
    struct.pack_into('<H', out, 22, decks + len(new))
    po = 28
    for i in range(pages):
        off = struct.unpack_from('<I', out, po + 8 * i + 4)[0]
        struct.pack_into('<I', out, po + 8 * i + 4, off + add)
    if out[-4:] == b'ANIM':
        at = struct.unpack_from('<I', out, len(out) - 8)[0]
        struct.pack_into('<I', out, len(out) - 8, at + add)
    open(path, 'wb').write(out)
    print('added', len(new), 'decks; now', decks + len(new))


if __name__ == '__main__':
    main()
