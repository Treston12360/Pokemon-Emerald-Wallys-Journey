#!/usr/bin/env python3
"""drop_faces.py BUILDINGS.bin LAYOUT X,Y HEIGHT: a model's level faces at HEIGHT (tiles) taken out.

For the top of a wall that shows what the 2D game draws behind the room - the islands' harbour hall had a dark blue strip over it, its
only colour on the black round the room (Project QA Change 14). The faces stay in the file, folded to a point. X,Y: the cell the
model's placement starts at (list_models.py); every placement of the model changes with it.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, u16  # noqa: E402


def main():
    path, lid, at, H = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    x, y = map(int, at.split(','))
    f = parse(path)
    p = [q for q in f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)]
    if len(p) != 1:
        sys.exit('%d models start there' % len(p))
    k = u16(f['pms'][u16(p[0], 2)], 0)
    first, n = struct.unpack('<BBHIII', bytes(f['models'][k]))[3:5]
    n &= 0x7FFFFFFF
    raw = bytearray(f['raw'])
    start = f['vert_end'] - 24 * len(f['verts'])
    done = 0
    for t in range(first, first + n, 3):
        v = [bytes(f['verts'][t + j]) for j in range(3)]
        if all(abs(struct.unpack_from('<f', q, 4)[0] - H) < 1e-3 for q in v):
            for j in range(1, 3):
                raw[start + 24 * (t + j):start + 24 * (t + j + 1)] = v[0]
            done += 1
    open(path, 'wb').write(raw)
    print('model %d: %d of %d triangles out' % (k, done, n // 3))


if __name__ == '__main__':
    main()
