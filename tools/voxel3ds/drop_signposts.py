#!/usr/bin/env python3
"""Drop sign/post records from signposts.bin (VXS3): drop_signposts.py IN OUT [LAYOUT:X:Y ...]

With no LAYOUT:X:Y given, drops the records listed in DROP below.

Project QA Change 13 (Brennan 2026-12-14 22:05, red boxes on the curb pictures): curb ends and corners the sign scan
took for posts - each stood its cell's drawing up as a card a tile tall (src/platform/voxel3d/voxel_sign.c), the
curb's white bar seen as a pale block standing beside the curb (the Battle Frontier's west canal, under its last
flag). Every record in the curb layouts (tools/voxel3ds/gen_curbs.py) on a cell whose metatile is not the signpost
(0x003) and that the curb table covers: these four. Format: voxel_sign.c (74-byte records after an 8-byte header).
"""
import struct, sys

DROP = [(26, 31, 50), (26, 37, 50),     # Route 110: the curb's corners by the cycling road's pond
        (265, 40, 6), (265, 23, 42)]    # Battle Frontier west: a curb corner, the canal's curb end under the flag
REC = 74


def main():
    src, dst = sys.argv[1:3]
    drop = [tuple(int(v) for v in a.split(':')) for a in sys.argv[3:]] or DROP
    b = open(src, 'rb').read()
    assert b[:4] == b'VXS3'
    n = struct.unpack_from('<I', b, 4)[0]
    keep, gone = [], []
    for i in range(n):
        r = b[8 + REC * i: 8 + REC * (i + 1)]
        key = struct.unpack_from('<3H', r, 0)
        (gone if key in drop else keep).append((key, r))
    missing = set(drop) - {k for k, _ in gone}
    if missing:
        sys.exit('not found: %s' % sorted(missing))
    out = b[:4] + struct.pack('<I', len(keep)) + b''.join(r for _, r in keep) + b[8 + REC * n:]
    open(dst, 'wb').write(out)
    print('dropped', [k for k, _ in gone], 'kept', len(keep))


if __name__ == '__main__':
    main()
