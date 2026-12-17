#!/usr/bin/env python3
"""Give one layout another layout's relief (its cells, cut cells and edge fills): copy_relief_layout.py IN OUT FROM TO

Project QA Change 13 (Brennan, Change 12 SkyPillar_Top_00, "the wall and stairs and entrance doesn't look 3D"): the
Sky Pillar's top after Rayquaza's visit, LAYOUT_SKY_PILLAR_TOP_CLEAN (438, the one his save shows), had no relief
at all - the wall across its middle and the pillar's outer wall lay flat on the floor. LAYOUT_SKY_PILLAR_TOP (331)
is the same map with the floor's cracks; its relief stands the wall and the outer wall up. TO takes FROM's records
(any it had are replaced): a donor is made from IN with FROM's records renumbered TO, and splice_relief.py takes TO
from it.
"""
import os, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_relief import parse  # noqa: E402


def main():
    src, dst, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    raw = bytearray(open(src, 'rb').read())
    f = parse(src)
    n = struct.unpack_from('<H', raw, 4)[0]
    k = 0
    for i in range(n):
        if struct.unpack_from('<H', raw, 8 + 14 * i)[0] == a:
            struct.pack_into('<H', raw, 8 + 14 * i, b); k += 1
    at = struct.unpack_from('<I', raw, len(raw) - 8)[0]
    nv, nc = struct.unpack_from('<HH', raw, at)
    c0 = at + 4 + 36 * nv
    for i in range(nc):
        if struct.unpack_from('<H', raw, c0 + 14 * i)[0] == a:
            struct.pack_into('<H', raw, c0 + 14 * i, b); k += 1
    e = c0 + 14 * nc
    if raw[e:e + 4] == b'EDGE':
        ne = struct.unpack_from('<H', raw, e + 4)[0]
        for i in range(ne):
            if struct.unpack_from('<H', raw, e + 8 + 18 * i)[0] == a:
                struct.pack_into('<H', raw, e + 8 + 18 * i, b); k += 1
    assert k, 'no records of layout %d' % a
    with tempfile.NamedTemporaryFile(suffix='.bin', delete=False) as t:
        t.write(raw)
    subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'splice_relief.py'),
                           src, t.name, dst, str(b)])
    os.unlink(t.name)
    print('%d records of %d copied to %d' % (k, a, b))


if __name__ == '__main__':
    main()
