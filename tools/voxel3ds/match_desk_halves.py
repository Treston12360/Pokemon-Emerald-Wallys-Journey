#!/usr/bin/env python3
"""Make the Abandoned Ship hidden floor desks' west halves meet their east halves: match_desk_halves.py BUILDINGS.bin

Project QA Change 13 (Brennan, Change 12 AbandonedShip_HiddenFloorRooms_00 #1 / _01 #0 #1: "split in two, one whole
desk"): each desk is two models (layout 310: west half 4884/4885/4886 at x 22/40, east half 4877 at x 23/41). The
generator stood the west half 0.625 high, its front at z 1.94 and its top read from drawing rows 1-20, front 20-31;
the east half 0.75 high, front at z 2.0, top rows 0-20, front 20-33 - a step and a seam across the top.
Run after scale_model_height.py BUILDINGS.bin 310 X Y 1.2 for (22,2), (40,2), (40,10) (height 0.75). This moves the
west halves' top and front south to the east half's (z 0.75..1.94 -> 0.75..2.0; the floor decals, y 0..0.05, stay)
and reads their top and front from the same rows as the east half's (top 0..20, front 20..33, back 0..13).
(Tried and dropped: the east half mirrored for the west - its drawing carries the chair's back, two desks again.)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write

MODELS = (4884, 4885, 4886)


def main():
    path = sys.argv[1]
    f = parse(path)
    n = 0
    for m in MODELS:
        fv, vc = struct.unpack_from('<II', f['models'][m], 4)
        vc &= 0x7FFFFFFF
        tris = [[list(struct.unpack('<6f', f['verts'][fv + i + k])) for k in range(3)] for i in range(0, vc, 3)]
        for t in tris:
            ys = [v[1] for v in t]; zs = [v[2] for v in t]; xs = [v[0] for v in t]
            if all(0.0 <= y <= 0.05 for y in ys):
                continue                                   # floor decal
            xplane = max(xs) - min(xs) < 1e-4
            flat = max(ys) - min(ys) < 1e-4
            front = max(zs) - min(zs) < 1e-4 and zs[0] > 1.5
            back = max(zs) - min(zs) < 1e-4 and zs[0] < 0.8
            for v in t:
                if v[2] >= 0.74:
                    v[2] = 0.75 + (v[2] - 0.75) * (2.0 - 0.75) / (1.9375 - 0.75)
                if v[1] < 0.0:
                    v[1] = -0.0625
                if xplane:
                    continue
                if flat:
                    v[4] = (v[4] - 1.0) * 20.0 / 19.0
                elif front:
                    v[4] = 20.0 + (v[4] - 20.0) * 13.0 / 11.0
                elif back:
                    v[4] = (v[4] - 1.0) * 13.0 / 11.0
        for i, t in enumerate(tris):
            for k in range(3):
                f['verts'][fv + 3 * i + k][:] = struct.pack('<6f', *t[k])
                n += 1
    write(f, path)
    print('rewrote', n, 'vertices')


if __name__ == '__main__':
    main()
