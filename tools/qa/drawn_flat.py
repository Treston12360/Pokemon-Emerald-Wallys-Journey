#!/usr/bin/env python3
"""usage: drawn_flat.py [RELIEF.bin]   (run from the repo root; default pc_data/voxel/relief.bin)

Project QA (Brennan 2026-11-30: "Mt pyre looked to be still 2D not 3D" - Route 122 had no height data at all, so the
mountain drawn on it lay flat on the sea). Finds every Hoenn outdoor map whose drawing has cliffs (the General
tileset's mountain faces: 0x7A-0x7D front edges, 0x89/0x74 inner corners, 0xA9 cliff fill, 0x91/0x9F) but whose 3D
height data (relief.bin) leaves those cells flat: no record for the layout, or every cliff cell's 25 lattice heights
equal. A map is reported when more than MIN (20) cliff cells are flat. Cliffs drawn by other tilesets (each town's
own) are not counted here.
"""
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FACES = {0x7A, 0x7B, 0x7C, 0x7D, 0x89, 0x74, 0x91, 0x9F, 0xA9}
OUTDOOR = {'MAP_TYPE_ROUTE', 'MAP_TYPE_OCEAN_ROUTE', 'MAP_TYPE_TOWN', 'MAP_TYPE_CITY'}
MIN = 20


def relief_cells(path):
    b = open(path, 'rb').read()
    n = struct.unpack_from('<H', b, 4)[0]
    out = {}
    for j in range(n):
        lid, cells, w, h, off = struct.unpack_from('<HHHHI', b, 8 + 14 * j)
        unit = 2 if h & 0x4000 else 1
        out[lid] = {(b[off + k * 27], b[off + k * 27 + 1]): [unit * v for v in struct.unpack_from('25b', b, off + k * 27 + 2)]
                    for k in range(cells)}
    return out


def main():
    rel = relief_cells(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'pc_data/voxel/relief.bin'))
    groups = json.load(open(os.path.join(ROOT, 'data/maps/map_groups.json')))
    layouts = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    lay = {l['id']: (i + 1, l) for i, l in enumerate(layouts) if 'id' in l}
    seen, bad = set(), 0
    for gname in groups['group_order'][:34]:
        for m in groups[gname]:
            mj = json.load(open(os.path.join(ROOT, f'data/maps/{m}/map.json')))
            if mj.get('map_type') not in OUTDOOR or mj['layout'] in seen:
                continue
            seen.add(mj['layout'])
            lid, L = lay[mj['layout']]
            if L['primary_tileset'] != 'gTileset_General':
                continue
            raw = open(os.path.join(ROOT, L['blockdata_filepath']), 'rb').read()
            v = struct.unpack('<%dH' % (len(raw) // 2), raw)
            W = L['width']
            cliffs = [(i % W, i // W) for i, x in enumerate(v) if x & 0x3FF in FACES]
            cells = rel.get(lid)
            flat = [c for c in cliffs if cells is None or c not in cells or len(set(cells[c])) == 1]
            if len(flat) > MIN:
                bad += 1
                print(f'FLAT {m} (layout {lid}): {len(flat)} of {len(cliffs)} drawn cliff cells lie flat'
                      + (' - no height data for this map at all' if cells is None else ''))
    print(f'maps with flat drawn cliffs: {bad}')


if __name__ == '__main__':
    main()
