#!/usr/bin/env python3
"""Carry a map's edge on past the map, row by row, just as the map draws it.

usage: carry_edge.py RELIEF.bin LAYOUT EDGE [FIRST LAST] [--period N] [--from N] [--as-drawn] [--dry]
  LAYOUT: a layout's name without _Layout, or its number.  EDGE: W, E, N or S.
  FIRST LAST: the rows (W, E) or columns (N, S) of the edge; default all.
  --period 1: every cell past the edge is the edge cell again (cliffs, a shore); default 2: the last two cells in turn
              (large trees, whose two halves take turns; anything drawn the same in both is carried on alike).
  --from N: copy the cells N in from the edge instead of the outermost (past an end piece that is not to be repeated).

Every row past the edge stands as the map's own edge cell stands - its heights and its drawing (relief.bin's edge fills,
edge byte 0x10, "extrude", add_relief_edge.py) - so a wood goes on as the same wood at the same level, a cliff as the same
cliff, a river as the river. Fills of the edge that lie wholly inside FIRST LAST are taken out first; one that reaches past
them is cut short.

A rock's drawing goes on as the rock does (kSouth, kWest, kEast): south of a map its back rim goes on as its floor and a back
corner as the side it turns into (the last row drawn again and again put a row of rims across the rock, and saw teeth down
its side). Such a square is carried on as the outermost row alone, whatever stands in the row before it. --as-drawn: the
drawing itself, as before.

Project QA Change 14 (Brennan 2026-12-18, the Safari Zone's east side: "floating tree needs to be gone", "shouldnt bee seen
through top of tree": the border's own trees stood two levels apart there with nothing between, because only the woods'
rows had fills and the cliff and the pond between them had none).
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relief_at import layout_number, metatiles, ROOT  # noqa: E402

EDGES = {'W': 1, 'E': 2, 'N': 4, 'S': 8}
# what a rock's last row turns into further south: General's own (grass, rock, sand, water behind it), then Lavaridge's
kSouth = {0x068: 0x070, 0x06B: 0x073, 0x172: 0x17A, 0x175: 0x17A, 0x080: 0x088, 0x06A: 0x072, 0x06D: 0x075, 0x174: 0x17C, 0x176: 0x17C,
          0x082: 0x08A, 0x069: 0x071, 0x06C: 0x071, 0x081: 0x071, 0x0B4: 0x071, 0x0BE: 0x071, 0x0BF: 0x071, 0x173: 0x071, 0x17B: 0x071,
          0x070: 0x070, 0x073: 0x073, 0x17A: 0x17A, 0x072: 0x072, 0x075: 0x075, 0x17C: 0x17C, 0x088: 0x088, 0x08A: 0x08A, 0x071: 0x071}
# ... and to the west and the east: a side whose top meets the edge is that top, one whose foot meets it the ground below, a corner the
# face or the rim it ends (the heights are the edge's own in any case)
kWest = {0x072: 0x071, 0x074: 0x071, 0x075: 0x071, 0x17C: 0x071, 0x0BF: 0x071, 0x07A: 0x079, 0x07D: 0x07C, 0x184: 0x079, 0x17E: 0x079,
         0x06A: 0x069, 0x06D: 0x06C, 0x174: 0x173, 0x176: 0x173, 0x070: 0x001, 0x068: 0x001, 0x078: 0x001, 0x073: 0x071, 0x06B: 0x071,
         0x07B: 0x071, 0x17A: 0x170, 0x172: 0x170, 0x175: 0x170, 0x182: 0x170, 0x17D: 0x170}
kEast = {0x070: 0x071, 0x073: 0x071, 0x089: 0x071, 0x17A: 0x071, 0x0EE: 0x071, 0x0BE: 0x071, 0x078: 0x079, 0x07B: 0x07C, 0x182: 0x079,
         0x17D: 0x079, 0x068: 0x069, 0x06B: 0x06C, 0x172: 0x173, 0x175: 0x173, 0x072: 0x001, 0x06A: 0x001, 0x07A: 0x001, 0x075: 0x071,
         0x06D: 0x071, 0x07D: 0x071, 0x17C: 0x170, 0x174: 0x170, 0x176: 0x170, 0x184: 0x170, 0x17E: 0x170}
kSouthOf = {'gTileset_Lavaridge': {0x26B: 0x270, 0x268: 0x270, 0x26E: 0x270, 0x26D: 0x272, 0x26A: 0x272, 0x26F: 0x272, 0x26C: 0x271, 0x269: 0x271,
                                   0x27D: 0x271, 0x27E: 0x271, 0x27F: 0x271, 0x316: 0x271, 0x271: 0x271, 0x270: 0x270, 0x272: 0x272}}
# the same for Lavaridge's red rock (Mt. Chimney, Jagged Pass): west, east
kWestOf = {'gTileset_Lavaridge': {0x272: 0x271, 0x27B: 0x271, 0x27F: 0x271, 0x27A: 0x274, 0x26A: 0x269, 0x270: 0x271, 0x268: 0x271, 0x278: 0x271,
                                  0x27C: 0x274}}
kEastOf = {'gTileset_Lavaridge': {0x270: 0x271, 0x27C: 0x271, 0x27E: 0x271, 0x278: 0x274, 0x268: 0x269, 0x272: 0x271, 0x26A: 0x271, 0x27A: 0x271,
                                  0x27B: 0x274}}


def main():
    a = sys.argv[1:]

    def opt(name, default):
        if name in a:
            i = a.index(name)
            v = int(a[i + 1])
            del a[i:i + 2]
            return v
        return default
    period, inset = opt('--period', 2), opt('--from', 0)
    dry, drawn = '--dry' in a, '--as-drawn' in a
    a = [v for v in a if v not in ('--dry', '--as-drawn')]
    path, lid, edge = a[0], layout_number(a[1]), a[2].upper()
    w, h, m = metatiles(lid)
    n = h if edge in 'WE' else w
    first, last = (int(a[3]), int(a[4])) if len(a) >= 5 else (0, n - 1)
    size = w if edge in 'WE' else h      # how far the map reaches across the edge

    def cell(along, across):
        return m[along * w + across] if edge in 'WE' else m[across * w + along]

    def past(along, odd):
        """what stands past the edge at an even / odd place: the last cells of that parity carried on"""
        end = inset if edge in 'WN' else size - 1 - inset
        if period == 2 and (end & 1) != odd:
            end += 1 if edge in 'WN' else -1
        return cell(along, end)

    lay = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'][lid - 1]
    on = {}
    if not drawn and lay['primary_tileset'] == 'gTileset_General':
        on = {'S': dict(kSouth), 'W': dict(kWest), 'E': dict(kEast), 'N': {}}[edge]
        on.update({'S': kSouthOf, 'W': kWestOf, 'E': kEastOf, 'N': {}}[edge].get(lay['secondary_tileset'], {}))
    rows = []
    for k in range(n):
        out = cell(k, inset if edge in 'WN' else size - 1 - inset)
        rows.append((on[out], on[out]) if out in on else (past(k, 0), past(k, 1)))
    # runs of rows that repeat every two: one record holds an even and an odd row
    recs, k = [], first
    while k <= last:
        e = k
        by = {k & 1: rows[k]}
        while e + 1 <= last and by.get((e + 1) & 1, rows[e + 1]) == rows[e + 1]:
            e += 1
            by[e & 1] = rows[e]
        even, odd = by.get(0, by.get(1)), by.get(1, by.get(0))
        # index = (x & 1) | (y & 1) << 1
        mts = (even[0], even[1], odd[0], odd[1]) if edge in 'WE' else (even[0], odd[0], even[1], odd[1])
        recs.append((k, e, mts))
        k = e + 1
    b = bytearray(open(path, 'rb').read())
    assert b[-4:] == b'CUTS'
    tail = len(b) - 8
    i = b.rfind(b'EDGE', 0, tail)
    count = struct.unpack_from('<H', b, i + 4)[0]
    assert i + 8 + 18 * count == tail
    keep = []
    for j in range(count):
        r = bytearray(b[i + 8 + 18 * j:i + 26 + 18 * j])
        f, l = struct.unpack_from('<hh', r, 4)
        if struct.unpack_from('<H', r, 0)[0] != lid or (r[2] & 0x0F) != EDGES[edge] or f < 0 or f > last or l < first:
            keep.append(bytes(r))
            continue
        for lo, hi in ((f, first - 1), (last + 1, l)):      # what sticks out past the rows done here stays
            if lo <= hi:
                q = bytearray(r)
                struct.pack_into('<hh', q, 4, lo, hi)
                keep.append(bytes(q))
    for f, l, mts in recs:
        print('%s %d-%d  %s' % (edge, f, l, ' '.join('%03X' % v for v in mts)))
        # (no water flag: carried on as the map draws it, at its own level)
        keep.append(struct.pack('<HBBhhH4H', lid, EDGES[edge] | 0x10, 0, f, l, inset, *mts))

    def reach(e):
        tp = struct.unpack_from('<H', e, 8)[0]
        return 0 if tp & 0x8000 else tp >> 10
    keep.sort(key=lambda e: (reach(e) == 0, struct.unpack_from('<h', e, 4)[0] < 0))
    b[i + 8:tail] = b''.join(keep)
    struct.pack_into('<H', b, i + 4, len(keep))
    if not dry:
        open(path, 'wb').write(b)
    print('%d fills in, %d in the file' % (len(recs), len(keep)))


if __name__ == '__main__':
    main()
