#!/usr/bin/env python3
"""Ever Grande's west cliff in rough steps down to the sea: evergrande_west_steps.py RELIEF.bin [COLS]

Project QA Change 13 (Brennan, Change 12 q3, his pick B: Ever Grande's west cliff over Route 128 "in rough steps"):
seen from Route 128 the city's west edge stood as one sheer wall, 5-11 levels from its rock straight down to the sea
(-176 px under the city's base, its south-west sea). The west COLS columns (default 4) of every row whose edge stands
over the sea are laid as flat terraces stepping down toward the edge - from the height of column COLS to the sea - each
step a whole level, a row's steps a level off its neighbours' at random (fixed seed): rough, not a staircase. A cell is
only ever lowered. Layout 9 (LAYOUT_EVER_GRANDE_CITY); records of 27 bytes; heights signed, unit 2.
"""
import os, random, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_relief import parse, ROW

SEA = -176
# each step's cut record, as the city's own west wall cells have (e.g. (0,10)): no variant, the rock (0x071) run on
# under it down to the sea, the rock wall 0x073 on every side (sides 0x04FF) - else a lowered cell floats, no face
# between it and the next step
GROUND, WALL, SIDES = 0x071, 0x073, 0x04FF


def write_cuts(path, recs):
    p = parse(path)
    key = lambda c: (struct.unpack_from('<H', c, 0)[0], c[2], c[3])
    new = {(r[0], r[1], r[2]): struct.pack('<HBBHhHHH', *r) for r in recs}
    cells = [c for c in p['cells'] if key(c) not in new] + list(new.values())
    cells.sort(key=key)
    blob = bytearray(p['head'])
    blob += b'\0' * (ROW * len(p['rows']))
    for i, (l, r, d) in enumerate(p['rows']):
        r = bytearray(r)
        struct.pack_into('<I', r, 8, len(blob))
        blob[8 + ROW * i: 8 + ROW * (i + 1)] = r
        blob += d
    at = len(blob)
    blob += struct.pack('<HH', len(p['variants']), len(cells))
    for v in p['variants']:
        blob += v
    for c in cells:
        blob += c
    if p['edges']:
        head = bytearray(p['edge_head'])
        struct.pack_into('<H', head, 4, len(p['edges']))
        blob += head
        for e in p['edges']:
            blob += e
    blob += struct.pack('<I', at) + b'CUTS'
    open(path, 'wb').write(blob)


def main():
    path = sys.argv[1]
    cols = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    b = bytearray(open(path, 'rb').read())
    n = struct.unpack_from('<H', b, 4)[0]
    for j in range(n):
        lid, cells, w, h, off = struct.unpack_from('<HHHHI', b, 8 + 14 * j)
        if lid == 9:
            break
    unit = 2 if h & 0x4000 else 1
    at = {(b[off + k * 27], b[off + k * 27 + 1]): off + k * 27 + 2 for k in range(cells)}
    sb = lambda v: v - 256 if v >= 128 else v
    rnd = random.Random(128)
    changed = 0
    recs = []
    for y in range(h & 0x3FFF):
        if (cols, y) not in at or (0, y) not in at:
            continue
        inner = min(sb(b[at[(cols, y)] + i]) * unit for i in range(25))
        if inner <= SEA + 16:
            continue
        jit = rnd.choice((-16, 0, 0, 16))
        for x in range(cols):
            o = at.get((x, y))
            if o is None:
                continue
            t = (x + 1) / (cols + 1)
            target = SEA + (inner - SEA) * t + jit
            target = int(target // 16) * 16
            target = max(SEA, min(inner, target))
            low = False
            for i in range(25):
                if sb(b[o + i]) * unit > target:
                    b[o + i] = (target // unit) & 0xFF
                    changed += 1; low = True
            if low:
                recs.append((9, x, y, 0xFFFF, SEA, GROUND, WALL, SIDES))
    open(path, 'wb').write(b)
    write_cuts(path, recs)
    print('lowered', changed, 'points;', len(recs), 'cut records')


if __name__ == '__main__':
    main()
