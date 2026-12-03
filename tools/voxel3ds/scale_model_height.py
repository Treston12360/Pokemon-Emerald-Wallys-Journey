#!/usr/bin/env python3
"""Make one placed model taller: its vertices' heights and its cells' heights times FACTOR, its drawing unchanged.

usage: scale_model_height.py BUILDINGS.bin LAYOUT_ID X Y FACTOR   (in place; the model must be that placement's own)

Project QA 2026-12-03 (Brennan: "Fountain rustboro fix." - his pick "Make it taller: a higher rim and a raised middle
with the water spout"): Rustboro's fountain (layout 4 at 27,38) is the generator's model as its drawing tells it - rim
5 px, water 3, dish 8 - too low to read as 3D from the game's camera. Its heights times 1.8: rim 9 px, water 5.4, dish
14.4, the jet on it taller with it. Its texture is not touched (every face keeps its own part of the drawing).
Made: scale_model_height.py pc_data/voxel/buildings.bin 4 27 38 1.8
"""
import struct
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16, u32  # noqa: E402


def main():
    path, lid, x, y, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5])
    f = parse(path)
    hit = [p for p in f['places'] if (u16(p, 0), u16(p, 4), u16(p, 6)) == (lid, x, y)]
    assert len(hit) == 1, 'placements there: %d' % len(hit)
    mi = u16(f['pms'][u16(hit[0], 2)], 0)
    assert sum(1 for q in f['pms'] if u16(q, 0) == mi) == 1, 'the model is shared'
    m = f['models'][mi]
    first, count, hts = u32(m, 4), u32(m, 8) & 0x7FFFFFFF, u32(m, 12)
    for i in range(first, first + count):
        v = f['verts'][i]
        struct.pack_into('<f', v, 4, struct.unpack_from('<f', v, 4)[0] * k)
    for i in range(hts, hts + m[0] * m[1]):
        f['heights'][i] = min(255, int(round(f['heights'][i] * k)))
    print('model %d: %d vertices, %d cells, x%.2f; %d bytes' % (mi, count, m[0] * m[1], k, write(f, path)))


if __name__ == '__main__':
    main()
