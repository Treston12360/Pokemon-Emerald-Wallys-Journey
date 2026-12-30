#!/usr/bin/env python3
"""Where the pieces of props_ship.py stand: ship_places.py BUILDINGS.bin > places_ship.json"""
import sys

from find_pieces import LAYOUTS, Old, dump, find, grid


BINS = {0x277: '23D', 0x262: '238', 0x235: '23B', 0x268: '23A', 0x27F: '21D'}     # a bin and the floor under it


def main():
    old, out = Old(sys.argv[1]), []
    for i, l in enumerate(LAYOUTS):
        if not l or l['secondary_tileset'] != 'gTileset_InsideShip':
            continue
        lid, name, g = i + 1, l['name'].replace('_Layout', ''), grid(i + 1)
        for foot in ([0x2A0, 0x2A2], [0x2A1, 0x2A2]):
            for x, y in find(g, [[0x299, 0x29A], foot]):
                west = '23A' if g[y][x - 1] & 0x3FF in (0x201, 0x23F) else '23B'
                out.append({'prop': 'ship_desk', 'map': name, 'at': [[x, y]], 'ground': '238', 'floors': {'0,0': west, '1,0': '23B',
                            '0,1': '23D' if west == '23A' else '238', '1,1': '238'},
                            'drop': [m for m in ([x, y, 1, 2], [x + 1, y, 1, 2], [x, y, 2, 2], [x, y, 1, 3]) if tuple(m) in old.at.get(lid, [])]})
        for mt, floor in BINS.items():
            for x, y in find(g, [[mt]]):
                out.append({'prop': 'ship_bin', 'map': name, 'at': [[x, y]], 'ground': floor, 'floors': {'0,0': floor}, 'drop': old.inside(lid, x, y, 1, 1)})
        for x, y in find(g, [[0x20E], [0x216]]):      # the lower deck's stairs: up along the north wall, out through the east one
            out.append({'prop': 'ship_stairs', 'map': name, 'at': [[x - 1, y + 1]], 'ground': '21D', 'floors': {'0,0': '21D', '1,0': '21D'}})
            out.append({'map': name, 'onto': [[0, 0, 17, 2]], 'paint': [[x, x + 1, '2A9;2B1']]})
            out.append({'map': name, 'onto': [[x, y + 1, 1, 11]], 'without': [[x, y + 1, x + 1, y + 2.1, 0, .1, 1]]})
            out.append({'map': name, 'under': [[x, y + 1, '21D']]})
    dump(out)


if __name__ == '__main__':
    main()
