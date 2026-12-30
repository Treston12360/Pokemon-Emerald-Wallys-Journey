#!/usr/bin/env python3
"""Change the ground that runs on under ledges (the `ground` of relief.bin's cut records), in place.

usage: set_relief_cut_ground.py RELIEF.bin LAYOUT|all FROM TO [FROM TO ...]     (metatile ids, hex or decimal)
       set_relief_cut_ground.py RELIEF.bin LAYOUT X,Y TO                       (one cell's)
       set_relief_cut_ground.py RELIEF.bin --no-trees                          (every map of the General tile set: a tree's
                                                                                picture as that ground becomes its plain ground)

2026-12-29 (Project QA Change 14, Brennan on Route 112: "shouldnt be here", and "there shouldnt be any 2D trees in 3D
toggled on"): where a ledge's edge has a tree north of it, the 3DS generator carried the tree's own tile on under the
ledge's rim - a flat strip of trunks, crowns or shadow rings lying in front of the 3D trees. 16 maps had some.
"""
import json
import os
import struct
import sys

CUT_VARIANT, CUT_CELL = 36, 14
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# General: small trees' trunks and crowns, tall trees' parts over grass -> grass; crown tips over water -> water
TREES = {0x016: 0x001, 0x017: 0x001, 0x0C6: 0x001, 0x0C7: 0x001, 0x00E: 0x001, 0x1CE: 0x001, 0x1F6: 0x170, 0x1F7: 0x170}
TREES.update({m: 0x001 for m in list(range(0x1D4, 0x1D8)) + list(range(0x1DC, 0x1E0)) + list(range(0x1E4, 0x1E8)) + [0x1EC, 0x1ED, 0x1F2, 0x1F3]})


def main():
    path, a = sys.argv[1], sys.argv[2:]
    b = bytearray(open(path, 'rb').read())
    assert b[:4] == b'VXL4' and b[-4:] == b'CUTS'
    at = struct.unpack_from('<I', b, len(b) - 8)[0]
    nv, nc = struct.unpack_from('<HH', b, at)
    c0 = at + 4 + CUT_VARIANT * nv
    ls = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    general = {i + 1 for i, l in enumerate(ls) if l and l.get('primary_tileset') == 'gTileset_General'}
    cell = None
    if a[0] == '--no-trees':
        which, table = general, TREES
    elif ',' in a[1]:
        which, cell = {int(a[0])}, tuple(int(v) for v in a[1].split(','))
        table = None
    else:
        which = general if a[0] == 'all' else {int(a[0])}
        v = [int(k, 0) for k in a[1:]]
        table = dict(zip(v[::2], v[1::2]))
    done = {}
    for i in range(nc):
        o = c0 + CUT_CELL * i
        lid, x, y = struct.unpack_from('<HBB', b, o)
        g = struct.unpack_from('<H', b, o + 8)[0]
        if lid not in which or (cell and (x, y) != cell) or (table is not None and g not in table):
            continue
        struct.pack_into('<H', b, o + 8, int(a[2], 0) if cell else table[g])
        done[lid] = done.get(lid, 0) + 1
    open(path, 'wb').write(b)
    print('grounds changed:', {'%d %s' % (k, ls[k - 1]['name'].replace('_Layout', '')): v for k, v in sorted(done.items())})


if __name__ == '__main__':
    main()
