#!/usr/bin/env python3
"""Where the pieces of props_facility.py stand: facility_places.py BUILDINGS.bin > places_facility.json
(BUILDINGS.bin: the one from before, for the old models that go)"""
import collections
import re
import sys

from find_pieces import LAYOUTS, Old, dump, find, grid
from props_facility import RUNS

MAPS = {143: 'AquaHideout_1F', 144: 'AquaHideout_B1F', 145: 'AquaHideout_B2F'}
SHADE, FLOOR = {0x229, 0x203, 0x3E6}, {0x228, 0x202, 0x3E5, 0x259, 0x3ED}
# prop: what is drawn, where its own first square is, what lies under its rows: 'w' wall, 's' the row at the wall's foot, 'f' floor
CABINET = [('fac_console', 0x230, 0x238), ('fac_copier', 0x231, 0x239), ('fac_drawers', 0x232, 0x23A)]
PIECES = [(n, [[a], [b]], (0, 0), 'ws') for n, a, b in CABINET] + [
    ('fac_machine_wall', [[0x253, 0x254], [0x25B, 0x25C], [0x263, 0x264], [0x26B, 0x26C]], (0, 1), 'wsf'),
    ('fac_machine', [[None, 0x283], [0x288, 0x289], [0x290, 0x291]], (0, 0), 'fff'),
    ('fac_boiler', [[0x22B, 0x22C, 0x22D, 0x22E], [0x233, 0x234, 0x235, 0x236]], (0, 0), 'wwffsf'),
    ('fac_dome', [[None], [0x3E8]], (0, 0), 'cc'), ('fac_dome', [[0x3E0], [0x3E1]], (0, 0), 'dc'),
    ('fac_case', [[0x3E3], [0x3EA]], (0, 0), 'wr'),
    ('fac_goldtable', [[0x3F3, 0x3F4], [0x3C3, 0x3C5]], (0, 0), 'abb'),
    ('fac_armchair', [[0x3F5], [0x3FD]], (0, 0), 'abb'),
    ('fac_ship', [[0x20E, 0x20F], [0x216, 0x217]], (0, 0), 'ws'),
    ('fac_desk', [[0x241, 0x242], [0x249, 0x24A]], (0, 0), 'cc'),
    ('fac_crates_3', [[0x3D8, 0x3D9], [0x3DA, 0x3DB], [0x3DA, 0x3DB], [0x3DC, 0x3DD]], (0, 0), 'wsff'),
    ('fac_crates_2', [[0x3D8, 0x3D9], [0x3DA, 0x3DB], [0x3DC, 0x3DD]], (0, 0), 'wsf'),
]
CARPET = {'a': '3E6', 'b': '3E5', 'c': '202', 'd': '203'}
WALLS = {0x20A, 0x209, 0x210, 0x211, 0x220}
SIZE = {'fac_machine_wall': (2, 3), 'fac_machine': (2, 3), 'fac_boiler': (4, 6), 'fac_goldtable': (2, 3), 'fac_armchair': (1, 3), 'fac_ship': (2, 2), 'fac_desk': (2, 2),
        'fac_crates_3': (2, 4), 'fac_crates_2': (2, 3)}
# what is painted on the walls behind them
ON_WALL = {0x25B, 0x25C, 0x230, 0x231, 0x232, 0x21F, 0x3D8, 0x3D9, 0x3E3, 0x20E, 0x20F, 0x233, 0x234, 0x235, 0x236}
RAIL_W, RAIL_E = {0x260}, {0x2A4, 0x2A6, 0x262}


def hx(v):
    return '%03X' % v


def floor_near(g, x, y, kind, w=1):
    """the plain floor beside a piece in its row, as far as the room goes: with the wall's shade (kind 's') or without"""
    want = SHADE if kind == 's' else FLOOR
    for way, cx in ((1, x + w), (-1, x - 1)):
        while 0 <= cx < len(g[0]) and g[y][cx] not in WALLS:
            if g[y][cx] in want:
                return hx(g[y][cx])
            cx += way
    return '229' if kind == 's' else '228'


def one_map(old, lid, name):
    g, out, used = grid(lid), [], set()
    models = sorted(set(old.at[lid]))
    walls = [q for q in models if q[2] >= 5 and q[3] in (2, 3) and any(g[q[1] + q[3] - 2][x] in (0x219, 0x2E0) for x in range(q[0], q[0] + q[2]))]
    # the walls plain again behind what stands before them
    for x, y, w, h in walls:
        top, face = y + h - 2, y + h - 1
        plain = collections.Counter(v for v in g[top][x:x + w] if v in (0x219, 0x2E0)).most_common(1)[0][0]
        jobs = [[c, c + 1, '-;' * (h - 2) + hx(plain) + ';221'] for c in range(x, x + w) if g[face][c] in ON_WALL]
        if jobs:
            out.append({'map': name, 'onto': [[x, y, w, h]], 'paint': jobs})
    # the pieces
    taken = set()
    for prop, spec, (dx, dy), under in PIECES:
        w, h = SIZE.get(prop, (1, 2))
        for x, y in find(g, spec):
            if prop == 'fac_crates_2' and (x, y) in taken:
                continue
            taken.add((x, y))
            x, y = x + dx, y + dy
            wall = under[0] == 'w' and any(q[0] <= x < q[0] + q[2] and y < q[1] + q[3] and y >= q[1] for q in walls)
            fl = {}
            for j, k in enumerate(under):
                if k == 'w' and wall:
                    continue
                for i in range(w):
                    if y + j >= len(g):
                        continue
                    own = g[y + j][x + i]
                    if k in CARPET:
                        f = CARPET[k]
                    elif own in SHADE | FLOOR | {0x2A1, 0x22A, 0x2A9}:
                        f = hx(own)
                    elif k == 'r':                     # the red carpet goes on under the glass cases
                        f = hx(g[y + j + 1][x + i])
                    elif k == 's' and (wall or prop == 'fac_boiler'):
                        f = floor_near(g, x, y + j, 's', w)
                    else:
                        f = floor_near(g, x, y + j, 'f', w)
                    fl['%d,%d' % (i, j)] = f
            e = {'prop': prop, 'map': name, 'at': [[x, y]], 'ground': list(fl.values())[-1], 'floors': fl}
            used |= {(x + i, y + j) for i in range(w) for j in range(h)}
            if prop == 'fac_machine_wall':
                used |= {(x + i, y - 1) for i in range(w)}
            if prop == 'fac_boiler':
                used |= {(x + i, y + j) for i in range(4) for j in range(6)}
            out.append(e)
    if lid == 143:                                     # boards before the wall: their far half was painted on it
        out.append({'prop': 'fac_planks_32', 'map': name, 'at': [[25, 1]], 'ground': '229', 'floors': {'0,1': '229', '0,2': '228'},
                    'note': 'Brennan: "piece on wall needs removed"'})
        used |= {(25, 1), (25, 2), (25, 3)}
    # solid low walls for the railings that run north-south
    for kind, side in ((RAIL_W, 'w'), (RAIL_E, 'e')):
        for x in range(len(g[0])):
            y = 0
            while y < len(g):
                n = 0
                while y + n < len(g) and g[y + n][x] in kind:
                    n += 1
                if n:
                    assert 'fac_low_%s%d' % (side, n) in RUNS, (lid, x, y, n)
                    out.append({'prop': 'fac_low_%s%d' % (side, n), 'map': name, 'at': [[x, y]], 'ground': '229' if side == 'w' else '228',
                                'note': 'Brennan: "railing north to south should be a solid wall"'})
                    used |= {(x, y + j) for j in range(n)}
                    if (x, y + n - 1, 1, 2) in models:                      # (one old piece also has the end's square)
                        used.add((x, y + n))
                y += n + 1
    # the old models in their squares go
    gone = [q for q in models if q not in walls and all((q[0] + i, q[1] + j) in used for i in range(q[2]) for j in range(q[3]))]
    first = next(e for e in out if 'at' in e)
    first['drop'] = [list(q) for q in gone]
    left = [q for q in models if q not in gone and q not in walls and any((q[0] + i, q[1] + j) in used for i in range(q[2]) for j in range(q[3]))]
    print(name, 'stay though in their squares:', left, file=sys.stderr)
    # the walls that run north-south, on to their end posts
    for x, y, w, h in models:
        if (w, h) == (1, 4) and g[y + 1][x] == 0x210 and any(q[0] == x and q[1] + q[3] in (y + 1, y + 2) and q[2] == 1 for q in models):
            out.append({'prop': 'fac_wall_fill', 'map': name, 'at': [[x, y]], 'push': [0, 0, 11], 'ground': '228',
                        'note': 'Brennan: "fill this in"'})
    if lid == 145:
        out.append({'map': name, 'onto': [[24, 21, 9, 3]], 'without': [[23.9, 20.9, 33.1, 21.9, 0, .05, 1]]})
        out.append({'map': name, 'onto': [[24, 21, 9, 3]], 'hang': [[25, 34.5, 24, -.0625, 0, '201']]})
        out.append({'prop': 'fac_rail_corner', 'map': name, 'at': [[23, 23]], 'ground': '228'})
        out.append({'prop': 'fac_post', 'map': name, 'at': [[24, 21]], 'ground': '228', 'floors': {'0,0': '2A1'},
                    'note': 'Brennan: "top of the pillar is on the ground and the wall needs to be filled in"'})
    if lid == 144:                                     # outside the eastern pools' room: floor beside its north-west corner, under its south wall
        black = hx(g[5][36])
        out.append({'map': name, 'under': [[40, 0, black], [40, 1, black]]})
        out.append({'map': name, 'onto': [[41, 18, 9, 3]], 'hang': [[40.5, 50.5, 21, -.0625, 0, black]]})
    # the carpet under the stools, bins and the tables with plans (the old ones have the room's floor there)
    cells = [[x, y, '202'] for y, r in enumerate(g) for x, t in enumerate(r) if (x, y) not in used and t in
             (0x21D, 0x205, 0x20C, 0x20D, 0x214, 0x215, 0x3F0, 0x3F1, 0x3F8, 0x3F9)]
    if cells:
        out.append({'map': name, 'under': cells})
    return out


def main():
    old = Old(sys.argv[1])
    out = []
    for lid, name in MAPS.items():
        out += one_map(old, lid, name)
    dump(out)


if __name__ == '__main__':
    main()
