#!/usr/bin/env python3
"""The Trick House's eight puzzles (layouts 247-254): writes places_trick.json from the drawing and the models of BUILDINGS.bin (the file
glb_to_game.py is run on).  usage: trick_places.py BUILDINGS.bin

Puzzle 1's low walls are one model (props_halls.py trick_walls), with the plain floor where a wall's top was drawn on it. In all of them:
the side walls lose their own pieces of floor - laid a hair over the room's, the floor under them looked out along the seam as a green or
orange line across the door mat; every pot stands on the floor drawn round it (the last puzzle's stood on wood in the middle of the mats);
the door at the end stands upright in its frame, paper while it is shut, the stairs down once a script opens it."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from find_pieces import grid  # noqa: E402
from props_halls import trick_floors  # noqa: E402
from splice_buildings import parse, u16  # noqa: E402

UNDER = {0x214: '208', 0x215: '210', 0x26C: '26B', 0x213: '208'}    # a pot, a book: the floor it is drawn on


def main():
    f = parse(sys.argv[1])
    out = []
    for n in range(1, 9):
        lid, name = 246 + n, 'Route110_TrickHousePuzzle%d' % n
        g = grid(lid)
        side, low = [], []
        for p in f['places']:
            if u16(p, 0) != lid:
                continue
            k = u16(f['pms'][u16(p, 2)], 0)
            m = f['models'][k]
            x, y, w, h = u16(p, 4), u16(p, 6), m[0], m[1]
            first, n3 = struct.unpack_from('<II', m, 4)
            top = max(struct.unpack_from('<f', f['verts'][i], 4)[0] for i in range(first, first + (n3 & 0x7FFFFFFF)))
            if y >= 2:
                (side if x in (0, 14) and top > 1.5 else low).append([x, y, w, h, k])  # (the room's walls are 2 squares high)
        for x, y, w, h, k in side:
            out.append({'map': name, 'onto': [[x, y, w, h, k]], 'without': [[x, y, x + 1.01, y + h + .1, -.1, .1, 1]]})
        if n == 1:
            out.append({'prop': 'trick_walls', 'map': name, 'at': [[0, 0]], 'ground': 'FFFF', 'floors': trick_floors(), 'drop': [q[:4] for q in low]})
        else:
            stands = {(x + i, y + j) for x, y, w, h, _ in low for i in range(w) for j in range(h)}
            cells = {(x, y + j): 'map' for x, y, w, h, _ in side for j in range(h) if (x, y + j) not in stands}
            cells.update({(x, y): UNDER[m] for y, r in enumerate(g) for x, m in enumerate(r) if m in UNDER and (x, y) in stands})
            out.append({'map': name, 'under': [[x, y, m] for (x, y), m in sorted(cells.items())]})
        for prop, x in (('trick_side_west', 0), ('trick_side_east', 14)):       # where the side wall is open: closed again
            gaps = [y for y in range(2, 22) if not any(q[0] == x and q[1] <= y < q[1] + q[3] for q in side)]
            if gaps:
                out.append({'prop': prop, 'map': name, 'at': [[x, y] for y in gaps], 'ground': 'FFFF'})
        tops = [[x, y] for y, r in enumerate(g) for x, m in enumerate(r) if m == 0x218]
        if tops:
            out.append({'prop': 'trick_top', 'map': name, 'at': tops, 'ground': '208'})
        if n == 3:                                                              # its sliding doors, which the switches open and shut
            whole = lambda x, y: next(q for q in low if q[0] == x and q[1] <= y < q[1] + q[3])
            for color, H, V, OPEN, OUT, IN in (('red', 0x238, 0x248, 0x250, 0x23A, 0x24A), ('blue', 0x23B, 0x24B, 0x253, 0x23D, 0x24D)):
                shut = '240' if color == 'red' else '243'
                at = [[x, y] for y, r in enumerate(g) for x, m in enumerate(r) if m in (H, V)]
                out.append({'prop': 'slide_%s_shut' % color, 'map': name, 'at': [[x, y - 1] for x, y in at], 'ground': 'FFFF',
                            'floors': {'%d,%d' % (i, j): '208' for i in (0, 1) for j in (1, 2)}, 'when': [0, 2, shut]})
                out.append({'prop': 'slide_%s_open' % color, 'map': name, 'at': at, 'ground': '208', 'when': [0, 1, '%X' % OPEN]})
                at = [[x, y] for y, r in enumerate(g) for x, m in enumerate(r) if m in (OUT, IN)]
                for x, y in at:                                                 # the chest it comes out of: whole, its front was only drawn
                    old = whole(x, y - 1)
                    out.append({'same': [3, 18, 1, 2] if old[3] == 1 else [3, 2, 1, 3], 'map': name, 'at': [old[:2]], 'drop': [old[:4]]})
                out.append({'prop': 'slide_%s_in' % color, 'map': name, 'at': at, 'ground': '208', 'when': [0, 0, '%X' % IN]})
                out.append({'prop': 'slide_%s_across' % color, 'map': name, 'at': [[x, y + 1] for x, y in at], 'ground': '255',
                            'when': [0, 0, '242' if color == 'red' else '245']})
        out.append({'prop': 'trick_door_frame', 'map': name, 'at': [[12, 0]], 'ground': '208'})
        out.append({'prop': 'trick_door_shut', 'map': name, 'at': [[13, 0]], 'ground': '208', 'when': [0, 1, '277']})
        out.append({'prop': 'trick_door_open', 'map': name, 'at': [[13, 1]], 'ground': '208', 'when': [0, 0, '20B']})
    with open(os.path.join(HERE, 'places_trick.json'), 'w') as o:
        o.write('[\n' + ',\n'.join(' ' + json.dumps(e) for e in out) + '\n]\n')
    print(len(out), 'entries')


if __name__ == '__main__':
    main()
