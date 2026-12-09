#!/usr/bin/env python3
"""Drop every placement of one page model on one layout from a buildings.bin (VXB9).

usage: drop_placements.py IN.bin OUT.bin LAYOUT_ID PAGE_MODEL [EXPECTED_COUNT]
       drop_placements.py --find IN.bin     list thin, deep models on FireRed layouts (the kind dropped below)

Project ARIA K7 audit (2026-12-09, session 019khs4X): Pokemon Tower 7F (layout 570) had 39 placements of page
model 4659 (model 3961: 2x5 cells, 0.6 wide, 3 cells deep, textured with the floor's zigzag) - green spikes all
over the room in 3D. 6F (layout 569) had the same kind of model once (page model 4649, model 3951: a thin green
sheet standing between two rows of graves). Neither is used anywhere else. With them gone those cells are drawn as
the map draws them, flat (the 3DS reference leaves furniture it has no model for flat on the floor). The data was
generated before the generator read gTileset_BuildingFrlg's attributes (commit 18abc63850); a 7F made by today's
generator has no such model. Done on pc_data/voxel/buildings.bin (2026-11-30's file):
    drop_placements.py buildings.bin tmp.bin 570 4659 39
    drop_placements.py tmp.bin buildings.bin 569 4649 1
Page model numbers belong to that file. If buildings.bin is made again or merged (e.g. Polish's file with K7's
Kanto spliced in), run --find on the new file: the two show as "2x5 cells, x 0.62 ... z 3.06" on
LAYOUT_POKEMON_TOWER_6F / 7F. --find also lists four thin long boxes in the SS Anne 1F corridor (30 vertices,
plain boxes, not this kind); that room looks right in the 2026-12-09 audit picture: they were left alone.

Everything else stays byte for byte; the model, its vertices and its page stay in the file unused (as
splice_buildings.py --replace leaves an old page model). Conditions point at placements by index: they are
renumbered, and the tool stops if one points at a dropped placement. Placement indices in the game are only
read from this file, so nothing else moves.
"""
import json, os, struct, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16, u32

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def find(path):
    f = parse(path)
    L = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    name = {k + 1: e['id'] for k, e in enumerate(L) if e}
    frlg = {k + 1 for k, e in enumerate(L) if e and e.get('layout_version') == 'frlg'}
    count = Counter((u16(p, 0), u16(p, 2)) for p in f['places'] if u16(p, 0) in frlg)
    for (lid, pm), n in sorted(count.items()):
        mi = u16(f['pms'][pm], 0)
        m = f['models'][mi]
        first, cnt = u32(m, 4), u32(m, 8) & 0x7FFFFFFF
        vs = [struct.unpack_from('<3f', f['verts'][k], 0) for k in range(first, first + cnt)]
        if not vs:
            continue
        dx = max(v[0] for v in vs) - min(v[0] for v in vs)
        dy = max(v[1] for v in vs) - min(v[1] for v in vs)
        dz = max(v[2] for v in vs) - min(v[2] for v in vs)
        if dx < 0.8 and dz > 1.5:
            print('%s (layout %d): page model %d placed %d times, %dx%d cells, x %.2f y %.2f z %.2f, %d vertices'
                  % (name[lid], lid, pm, n, m[0], m[1], dx, dy, dz, cnt))


def main():
    if sys.argv[1] == '--find':
        find(sys.argv[2])
        return
    src, out, lid, pm = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    f = parse(src)
    gone = [i for i, p in enumerate(f['places']) if u16(p, 0) == lid and u16(p, 2) == pm]
    if len(sys.argv) > 5:
        assert len(gone) == int(sys.argv[5]), 'placements found: %d' % len(gone)
    assert gone, 'no placement of page model %d on layout %d' % (pm, lid)
    others = [p for p in f['places'] if u16(p, 2) == pm and u16(p, 0) != lid]
    assert not others, 'page model %d is also placed on other layouts' % pm
    gset = set(gone)
    assert not [c for c in f['conds'] if u16(c, 0) in gset], 'conditions on dropped placements'
    for c in f['conds']:
        old = u16(c, 0)
        struct.pack_into('<H', c, 0, old - sum(1 for g in gone if g < old))
    f['places'] = [p for i, p in enumerate(f['places']) if i not in gset]
    n = write(f, out)
    print('dropped %d placements, %d bytes' % (len(gone), n))


if __name__ == '__main__':
    main()
