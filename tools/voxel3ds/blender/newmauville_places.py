#!/usr/bin/env python3
"""Where New Mauville's pieces stand (props_newmauville.py): newmauville_places.py BUILDINGS.bin > places_newmauville.json
(BUILDINGS.bin: the one from before, for the old models that go)"""
import sys

from find_pieces import Old, black_cells, dump, find, grid

LID, MAP, BLACK = 185, 'NewMauville_Inside', 0x208
WALL = '237;227'
# prop: (what is drawn there, the floor under its squares by row, does it stand before a wall)
PIECES = [
    ('nm_crate', [[0x2C0]], ['210'], False), ('nm_crate', [[0x2C2]], ['27D'], False),
    ('nm_crate_open', [[0x2C1]], ['210'], False), ('nm_crate_open', [[0x2C3]], ['27D'], False),
    ('nm_case', [[0x258]], ['210'], False),
    ('nm_crate_wall', [[0x2B2], [0x2BA]], [None, '22F'], True), ('nm_crate_wall', [[0x2B2], [0x2C4]], [None, '22F'], True),
    ('nm_crate_wall_open', [[0x2B3], [0x2BB]], [None, '22F'], True),
    ('nm_table', [[0x2B4], [0x2BC]], [None, '22F'], True), ('nm_table', [[0x2B4], [0x2BD]], [None, '22F'], True),
    ('nm_table_long', [[0x2B0, 0x2B1], [0x2B8, 0x2B9]], [None, '22F'], True),
    ('nm_console_grey', [[0x2D6], [0x2DE]], [None, '22F'], True), ('nm_console_grey', [[0x2D6], [0x2EE]], [None, '22F'], True),
    ('nm_console_orange', [[0x2D7], [0x2DF]], [None, '22F'], True), ('nm_console_orange', [[0x2D7], [0x2EF]], [None, '22F'], True),
    ('nm_generator', [[0x2D4, 0x2D5], [0x2DC, 0x2DD], [0x2E4, 0x2E5]], [None, '22F', '210'], True),
    ('nm_reactor', [[0x2D0, 0x2D1, 0x2D2, 0x2D3], [0x2D8, None, None, None], [0x2E0, None, None, None], [0x2E8, None, None, None]],
     [None, '210', '210', '210'], True),
]
NO_WALL = {(5, 22), (17, 25), (1, 13), (2, 13), (24, 20), (25, 20)}      # the old wall is missing there: nm_wall
WINDOW = {(24, 20)}                            # ... with a window


def main():
    old, g = Old(sys.argv[1]), grid(LID)
    out, hang, gone = [], [], []
    for x, y in sorted(NO_WALL):
        out.append({'prop': 'nm_wall_window' if (x, y) in WINDOW else 'nm_wall', 'map': MAP, 'at': [[x, y - 1]], 'ground': '210',
                    'note': 'Brennan: "wall is laying down here"'})
    for name, spec, floor, wall in PIECES:
        w, h = len(spec[0]), len(spec)
        at = find(g, spec)
        for x, y in at:
            e = {'prop': name, 'map': MAP, 'at': [[x, y]], 'ground': next(f for f in reversed(floor) if f),
                 'floors': {'%d,%d' % (i, j): f for j, f in enumerate(floor) if f for i in range(w)}}
            d = [q for q in old.inside(LID, x, y, w, h) if q not in gone]
            if d:
                e['drop'] = d
                gone += d
            out.append(e)
            if wall and not any((x + i, y) in NO_WALL for i in range(w)):
                hang.append((x, w, y))
    next(e for e in out if e['prop'] == 'nm_case').setdefault('drop', []).append([2, 19, 1, 2])
    # models of two consoles or more side by side: taken away with the first of them
    for x, y, w, h in ((12, 1, 3, 2), (36, 1, 2, 2), (24, 14, 2, 2), (24, 20, 2, 2)):
        e = next(e for e in out if e['at'][0] == [x, y])
        e.setdefault('drop', []).append([x, y, w, h])
    # the plain wall behind them, where the old one has them painted on it
    for x, w, y in hang:
        q = [q for q in old.at[LID] if q[1] == y - 1 and q[3] == 2 and q[0] <= x and q[0] + q[2] >= x + w and q[2] > w - 1]
        q = [v for v in q if [*v] not in gone and [*v] not in [[12, 1, 3, 2], [36, 1, 2, 2]]]
        if not q:
            print('no wall behind', x, y, file=sys.stderr)
            continue
        q = max(q, key=lambda v: v[2])
        out.append({'map': MAP, 'onto': [list(q)], 'hang': [[x, x + w, y + 1, 0, 1.5, WALL]]})
    for x, y, c in ((10, 0, 'blue'), (21, 2, 'green'), (10, 16, 'blue'), (28, 22, 'green'), (10, 24, 'green'), (37, 33, 'green'), (23, 34, 'blue')):
        out.append({'prop': 'nm_wall_east', 'map': MAP, 'at': [[x, y]], 'ground': '210', 'drop': [[x, y, old.model[LID, x, y, 1, 2, False]]]})
        out.append({'prop': 'nm_wall_west', 'map': MAP, 'onto': [[x, y, 1, 2, old.model[LID, x, y, 1, 2, True]]],
                    'without': [[x - .1, y + 1.4, x + .6, y + 2.1, -.2, 1.6]]})
        out.append({'prop': 'nm_barrier_' + c, 'map': MAP, 'onto': [[x, y, 1, 4]], 'without': [[x - .1, y - .1, x + 1.1, y + 4.1, -.2, 1.6, 1]]})
    # behind the walls south of a room the old ones have a black strip on the floor: the floor goes on to the wall's foot
    under = {}
    for x, y, w in ((25, 8, 15), (12, 11, 7), (30, 27, 6), (12, 29, 14), (14, 39, 7), (27, 39, 9)):
        out.append({'map': MAP, 'onto': [[x, y, w, 2]], 'without': [[x - .1, y + .1, x + w + .1, y + 2, 0, .02, 1]],
                    'note': 'Brennan: "black bar" (Change 12)'})
        for i in range(x, x + w):
            for j in (y, y + 1):
                under[i, j] = '27D' if g[y][i] == 0x279 else '210'
    # the walls at the map's south edge go a pixel under the floor, drawn with the floor's own first row: nothing covers it out there
    for x, y, w in ((14, 39, 7), (27, 39, 9)):
        out.append({'map': MAP, 'onto': [[x, y, w, 2]], 'hang': [[x - .75, x + w + .75, y + 2, -.0625, 0, '%03X' % BLACK]]})
    # the black outside: the old walls have the room's floor under them, which looked out beside their own black (white lines and spots)
    under.update({c: '%03X' % BLACK for c in black_cells(LID, 0x210)})
    out.append({'map': MAP, 'under': [[x, y, mt] for (x, y), mt in sorted(under.items())],
                'note': 'Brennan: "looks for the white lines in other spots in this area, there are more"'})
    dump(out)


if __name__ == '__main__':
    main()
