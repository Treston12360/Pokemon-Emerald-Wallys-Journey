#!/usr/bin/env python3
"""Raise some building models of one layout in buildings.bin (VXB9), in place: every vertex height (and the models'
per-cell height bytes) times FACTOR, for the models whose placements on LAYOUT stand on any of METATILES.

usage: raise_models.py BUILDINGS.bin LAYOUT_ID FACTOR MT[,MT...] [--dry]

Refuses if a model to raise shares its vertices with a model it is not raising (deduplicated across layouts) - that
would raise the other too. The texture of a raised upright face stretches with it (its v is the drawing's rows).

Session 014PwRDj, 2026-12-12 (Project QA Change 9, Brennan's Slateport boxes "fences not 3D", "fence is not 3D in
slateport"): Slateport's harbour curbs (Emerald 3DS spec "slateport_curb", 3 px high) raised to read as low walls:
  raise_models.py pc_data/voxel/buildings.bin 2 3 0x245,0x24D,0x255,0x25D,0x2FF,0x2FE,0x23C,0x234,0x2CF
Regenerating buildings.bin must redo it (or set the spec's height to 9).
"""
import json
import os
import struct
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def main():
    path, lid, factor = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    mts = {int(v, 0) for v in sys.argv[4].split(',')}
    dry = '--dry' in sys.argv
    b = bytearray(open(path, 'rb').read())
    assert b[:4] == b'VXB9'
    pages, models, pageModels, placements, heightBytes, masks = struct.unpack_from('<6H', b, 4)
    nverts, = struct.unpack_from('<I', b, 16)
    variants, decks, conds, _ = struct.unpack_from('<4H', b, 20)
    off = 28 + 8 * pages
    moff = off
    M = [list(struct.unpack_from('<BBHIII', b, moff + 16 * i)) for i in range(models)]
    off += 16 * models
    PM = [struct.unpack_from('<HHhh', b, off + 8 * i) for i in range(pageModels)]
    off += 8 * pageModels
    PL = [struct.unpack_from('<HHHHHHI', b, off + 16 * i) for i in range(placements)]
    off += 16 * placements
    hoff = off
    off += heightBytes
    off += off & 1
    off += 2 * heightBytes          # footprints
    off += 32 * masks
    off += heightBytes              # quarters
    off += off & 1
    off += 6 * variants + 8 * decks + 6 * conds
    off = (off + 3) & ~3
    voff = off
    assert voff + 24 * nverts <= len(b), 'vertex table runs past the file'
    lay = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'][lid - 1]
    W, H = lay['width'], lay['height']
    blk = open(os.path.join(ROOT, lay['blockdata_filepath']), 'rb').read()
    mt = lambda x, y: struct.unpack_from('<H', blk, 2 * (y * W + x))[0] & 0x3FF
    pick = set()
    for p in PL:
        if p[0] != lid:
            continue
        m = PM[p[1]][0]
        w, h = M[m][0], M[m][1]
        if any(0 <= p[2] + dx < W and 0 <= p[3] + dy < H and mt(p[2] + dx, p[3] + dy) in mts
               for dy in range(h) for dx in range(w)):
            pick.add(m)
    # models sharing vertices with a raised one (the same shape deduplicated - the same curbs on Route 110 and
    # Route 123) are raised with it, so every copy of the shape keeps one height; listed
    changed = True
    while changed:
        changed = False
        ranges = {m: (M[m][3], M[m][3] + (M[m][4] & 0x7FFFFFFF)) for m in pick}
        for i, mm in enumerate(M):
            if i in pick:
                continue
            a0, a1 = mm[3], mm[3] + (mm[4] & 0x7FFFFFFF)
            if any(not (a1 <= b0 or a0 >= b1) for b0, b1 in ranges.values()):
                where = sorted({p[0] for p in PL if PM[p[1]][0] == i})
                print('also model %d (shares its vertices; layouts %s)' % (i, where))
                pick.add(i)
                changed = True
    ranges = {m: (M[m][3], M[m][3] + (M[m][4] & 0x7FFFFFFF)) for m in pick}
    print('models', sorted(pick))
    if dry:
        return
    done = set()
    for m in pick:
        b0, b1 = ranges[m]
        for v in range(b0, b1):
            if v in done:
                continue
            done.add(v)
            o = voff + 24 * v
            y, = struct.unpack_from('<f', b, o + 4)
            struct.pack_into('<f', b, o + 4, y * factor)
        hb = M[m][5]
        for c in range(M[m][0] * M[m][1]):
            h = b[hoff + hb + c]
            if h != 255:
                b[hoff + hb + c] = min(254, int(round(h * factor)))
    open(path, 'wb').write(b)
    print('raised', len(pick), 'models,', len(done), 'vertices')


if __name__ == '__main__':
    main()
