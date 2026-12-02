#!/usr/bin/env python3
"""More sea rocks round Sky Pillar's island, spread out (buildings.bin placements of the sea rock model).

usage: skypillar_rocks.py BUILDINGS.bin     (writes BUILDINGS.bin in place; re-run after regenerating buildings.bin)

Brennan 2026-11-30 18:11 ("west side Rocks scatter more of those rocks around the island to make it look more
natural") and 2026-12-01 18:50 (marked picture, arrows from the rocks on the island's west out to its north-west,
north, north-east, east and east-south-east: "spread out more of the rocks where the arrows point").
The map's own seven rocks stay as they are (map.bin unchanged, so nothing changes where a player can surf). The new
rocks are the same 3D sea rock the generator stands on the map's seven (its page model, found from them), placed
where the arrows point: in the map's sea to the north-west, north and north-east, and past the map's east edge
(east, east-south-east), where the belt's sea is. A placement is the model's top-left cell, layout cells; only
x, y >= 0 can be stored (west and north of the map cannot take one).
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import splice_buildings as sb  # noqa: E402

LAYOUT = 321                 # LAYOUT_SKY_PILLAR_OUTSIDE
ORIGINAL = {(0, 16), (2, 13), (4, 19), (5, 21), (6, 17), (20, 21), (26, 17)}   # the generator's (map.bin's rocks)
NEW = [(0, 1),               # north-west (the map's corner)
       (6, 0),               # north
       (25, 0),              # north-east
       (30, 5), (33, 10),    # east, past the map
       (30, 15), (33, 19)]   # east-south-east, past the map


def u16(b, o):
    return struct.unpack_from('<H', b, o)[0]


def main():
    path = sys.argv[1]
    f = sb.parse(path)
    places = f['places']
    own = [i for i, p in enumerate(places) if u16(p, 0) == LAYOUT]
    rock_pm = None
    for i in own:
        if (u16(places[i], 4), u16(places[i], 6)) in ORIGINAL:
            rock_pm = u16(places[i], 2)
    assert rock_pm is not None, 'no sea rock placement on layout %d' % LAYOUT
    # drop earlier runs' rocks (a sea rock of ours not among the map's own), keeping indices of conditions right
    drop = sorted((i for i in own if u16(places[i], 2) == rock_pm
                   and (u16(places[i], 4), u16(places[i], 6)) not in ORIGINAL), reverse=True)
    for i in drop:
        del places[i]
        for c in f['conds']:
            if u16(c, 0) > i:
                struct.pack_into('<H', c, 0, u16(c, 0) - 1)
    at = max(i for i, p in enumerate(places) if u16(p, 0) == LAYOUT) + 1
    for k, (x, y) in enumerate(NEW):
        row = bytearray(16)
        struct.pack_into('<6HI', row, 0, LAYOUT, rock_pm, x, y, 0xFFFF, 0, 0)
        places.insert(at + k, row)
    for c in f['conds']:
        if u16(c, 0) >= at:
            struct.pack_into('<H', c, 0, u16(c, 0) + len(NEW))
    sb.write(f, path)
    print('layout %d: %d sea rocks added (%d of an earlier run dropped)' % (LAYOUT, len(NEW), len(drop)))


if __name__ == '__main__':
    main()
