#!/usr/bin/env python3
"""Drop every placement of one model from one layout in buildings.bin: drop_placements.py IN OUT LAYOUT_ID MODEL [X Y]
(with X Y: only the placement at that cell)

Project QA Change 13 (Brennan 2026-12-14, Pacifidlog, his pick "New build" for Change 12 q8): the Change 12 hut model
(4286) taken off Pacifidlog (layout 16), its five huts now built in code (voxel_mesh_builder.c EmitPacifidlogHut):
    drop_placements.py pc_data/voxel/buildings.bin pc_data/voxel/buildings.bin 16 4286
The rest keep their order (sorted by layout); conditions are renumbered as gen_curbs.py does.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16


def main():
    src, dst, layout, model = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    at = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else None
    f = parse(src)
    drop = set()
    for i, p in enumerate(f['places']):
        lay, pm, px, py = struct.unpack_from('<4H', p, 0)
        if lay == layout and u16(f['pms'][pm], 0) == model and (at is None or (px, py) == at):
            drop.add(i)
    if not drop:
        sys.exit('no placement of model %d in layout %d' % (model, layout))
    newidx, kept = {}, []
    for i, p in enumerate(f['places']):
        if i not in drop:
            newidx[i] = len(kept); kept.append(p)
    conds = []
    for c in f['conds']:
        i = u16(c, 0)
        if i in drop:
            continue
        c = bytearray(c); struct.pack_into('<H', c, 0, newidx[i]); conds.append(c)
    f['places'], f['conds'] = kept, conds
    print('dropped', len(drop), write(f, dst), 'bytes ->', dst)


if __name__ == '__main__':
    main()
