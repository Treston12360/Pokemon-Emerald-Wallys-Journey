"""Find a room's drawn pieces and the old models that stand for them: used by the *_places.py scripts.

old = Old(BUILDINGS.bin); old.inside(layout, x, y, w, h) -> [[x, y, w, h], ...] of the models that lie wholly in those cells;
old.model[layout, x, y, w, h, at times only] -> its number
rows = grid(LAYOUT); find(rows, [[0x2C0]]) -> [(x, y), ...] of every place where these metatiles stand like this (None: any)
black_cells(LAYOUT, floor) -> the cells drawn with the black outside the rooms and nothing of the floor `floor` (a metatile)"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from metatile_art import ROOT, metatile_image  # noqa: E402
from splice_buildings import parse, u16  # noqa: E402

LAYOUTS = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']


def grid(lid):
    l = LAYOUTS[lid - 1]
    d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
    w, h = l['width'], l['height']
    m = [v & 0x3FF for v in struct.unpack('<%dH' % (w * h), d[:2 * w * h])]
    return [m[y * w:y * w + w] for y in range(h)]


def find(rows, spec):
    out = []
    for y in range(len(rows) - len(spec) + 1):
        for x in range(len(rows[0]) - len(spec[0]) + 1):
            if all(c is None or rows[y + j][x + i] == c for j, r in enumerate(spec) for i, c in enumerate(r)):
                out.append((x, y))
    return out


def black_cells(lid, floor):
    import collections

    from wjkit import folder
    l = LAYOUTS[lid - 1]
    sets = folder(l['primary_tileset']), folder(l['secondary_tileset'])
    art = lambda t: [q for q in metatile_image(sets[0], sets[1], t).convert('RGBA').getdata()]
    plain = collections.Counter(art(floor)).most_common(1)[0][0]
    out, known = [], {}
    for y, r in enumerate(grid(lid)):
        for x, t in enumerate(r):
            if t not in known:
                a = art(t)
                known[t] = (0, 0, 0, 255) in a and a.count(plain) < 8
            if known[t]:
                out.append((x, y))
    return out


class Old:
    def __init__(self, path):
        f = parse(path)
        self.at, self.model = {}, {}
        for i, p in enumerate(f['places']):
            k = u16(f['pms'][u16(p, 2)], 0)
            m = f['models'][k]
            self.at.setdefault(u16(p, 0), []).append((u16(p, 4), u16(p, 6), m[0], m[1]))
            cond = any(u16(c, 0) == i for c in f['conds'])
            self.model[u16(p, 0), u16(p, 4), u16(p, 6), m[0], m[1], cond] = k      # (cond: stands there only at times)

    def inside(self, lid, x, y, w, h):
        return [list(q) for q in sorted({q for q in self.at.get(lid, []) if q[0] >= x and q[1] >= y and q[0] + q[2] <= x + w and q[1] + q[3] <= y + h})]


def dump(entries):
    print('[\n ' + ',\n '.join(json.dumps(e) for e in entries) + '\n]')
