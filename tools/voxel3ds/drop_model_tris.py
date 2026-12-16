#!/usr/bin/env python3
"""Drop the flat triangles of one building placement's model inside a box:
drop_model_tris.py IN OUT LAYOUT X Y WX0 WZ0 WX1 WZ1 [YMIN YMAX] [--fill=U,V [--grow=D] [--sides=WS]]

Project QA Change 13 (Brennan, Change 12 NewMauville_Inside_05 box 3, the L-shaped white line and the dots on the
black floor): New Mauville's wall at (29.5, 27-29) - the thin north-south wall drawn down the east half of its cells,
the west half the black past the walls - carried a flat strip over that black west half (x 29-29.5, z 27-29, 1/32
above the floor) whose texture coordinates ran over other models' texels on its page: the light dots and the line
on the black. The black floor under it is the map's own, so the strip is dropped: every triangle of the model that
lies wholly in the world box WX0..WX1, WZ0..WZ1 with every corner between YMIN and YMAX (default 0.01..0.1: just above the floor) is made empty (its three
corners the same point), in every placement at (X, Y) (a wall and its variants). A changed model must be used by
those placements only.
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16, u32


FILL = None
GROW = 0.03
SIDES = 'WS'


def main():
    global FILL, GROW, SIDES
    a = [x for x in sys.argv if not x.startswith('--fill=')]
    for x in sys.argv:
        if x.startswith('--fill='):
            FILL = tuple(float(c) for c in x[7:].split(','))
    a = [x for x in a if not x.startswith('--grow=') and not x.startswith('--sides=')]
    for x in sys.argv:
        if x.startswith('--sides='):
            SIDES = x[8:].upper()
    for x in sys.argv:
        if x.startswith('--grow='):
            GROW = float(x[7:])
    src, dst, lid, X, Y = a[1], a[2], int(a[3]), int(a[4]), int(a[5])
    x0, z0, x1, z1 = map(float, a[6:10])
    ymin, ymax = (float(a[10]), float(a[11])) if len(a) > 11 else (0.01, 0.1)
    f = parse(src)
    hit = [p for p in f['places'] if (u16(p, 0), u16(p, 4), u16(p, 6)) == (lid, X, Y)]
    assert hit, 'no placement there'
    for mi in sorted({u16(f['pms'][u16(p, 2)], 0) for p in hit}):
        drop(f, mi, X, Y, x0, z0, x1, z1, ymin, ymax, hit)
    print('%d bytes' % write(f, dst))


def drop(f, mi, X, Y, x0, z0, x1, z1, ymin, ymax, hit):
    m = f['models'][mi]
    fi, n = u32(m, 4), u32(m, 8)
    k = 0
    hit_t = []
    for t in range(fi, fi + n, 3):
        V = [struct.unpack('<6f', f['verts'][t + j]) for j in range(3)]
        if all(x0 - 1e-3 <= X + v[0] <= x1 + 1e-3 and z0 - 1e-3 <= Y + v[2] <= z1 + 1e-3 and ymin <= v[1] <= ymax
               for v in V):
            if FILL:
                hit_t.append(t)
            else:
                for j in (1, 2):
                    f['verts'][t + j] = bytearray(f['verts'][t])
            k += 1
    if hit_t:
        # painted, and grown by GROW past their outline on the SIDES named (the seam at their edges showed the
        # light floor drawn under the wall as a line and dots)
        C = [list(struct.unpack('<6f', f['verts'][t + j])) for t in hit_t for j in range(3)]
        lo_x, hi_x = min(c[0] for c in C), max(c[0] for c in C)
        lo_z, hi_z = min(c[2] for c in C), max(c[2] for c in C)
        for t in hit_t:
            for j in range(3):
                v = list(struct.unpack('<6f', f['verts'][t + j]))
                if 'W' in SIDES and abs(v[0] - lo_x) < 1e-4: v[0] -= GROW
                if 'E' in SIDES and abs(v[0] - hi_x) < 1e-4: v[0] += GROW
                if 'N' in SIDES and abs(v[2] - lo_z) < 1e-4: v[2] -= GROW
                if 'S' in SIDES and abs(v[2] - hi_z) < 1e-4: v[2] += GROW
                v[3], v[4] = FILL
                f['verts'][t + j] = bytearray(struct.pack('<6f', *v))
    if k:
        users = [p for p in f['places'] if u16(f['pms'][u16(p, 2)], 0) == mi and p not in hit]
        assert not users, 'model %d is also used by %d other placements' % (mi, len(users))
    print('model %d: %d triangles %s' % (mi, k, 'painted' if FILL else 'dropped'))


if __name__ == '__main__':
    main()
