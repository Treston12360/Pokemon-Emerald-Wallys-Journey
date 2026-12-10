#!/usr/bin/env python3
"""Project ARIA K7: take every Kanto (FireRed) layout's sign records from a DONOR signposts.bin (VXS3) into OURS.

usage: splice_signs_kanto.py OURS.bin DONOR.bin OUT.bin
The donor is Emerald 3DS's scripts/gen_voxel_sign_masks.py run on this repo (its OUT pointed elsewhere):
    python3 -c "import gen_voxel_sign_masks as g; g.OUT = 'DONOR.bin'; g.main()"
OURS's Kanto records go and the donor's come; every other record stays byte for byte (pc_data's Hoenn records
come from other runs, and a fresh run differs from them). Records are sorted as the generator writes them
(layout, y, x): the game finds them by binary search (src/platform/voxel3d/voxel_sign.c FindMask).
Why (2026-12-09): pc_data's file (2026-11-13) was made when layouts.json numbered Kanto's layouts otherwise;
its Kanto records stood other maps' signs on wrong maps (27 on Route 23, 8 in Seafoam B3F) and left most
signs flat. Layout ids are layouts.json's order + 1, as the generator numbers them.
"""
import json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
FRLG = {k + 1 for k, e in enumerate(L) if e and e.get('layout_version') == 'frlg'}
REC = 74


def load(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'VXS3', path
    n = struct.unpack_from('<I', b, 4)[0]
    assert len(b) == 8 + REC * n, path
    return [b[8 + REC * i: 8 + REC * (i + 1)] for i in range(n)]


def key(rec):
    lid, x, y = struct.unpack_from('<HHH', rec, 0)
    return (lid, y, x)


def main():
    ours, donor, out = sys.argv[1:4]
    a, d = load(ours), load(donor)
    keep = [r for r in a if key(r)[0] not in FRLG]
    take = [r for r in d if key(r)[0] in FRLG]
    recs = sorted(keep + take, key=key)
    open(out, 'wb').write(b'VXS3' + struct.pack('<I', len(recs)) + b''.join(recs))
    print('kept %d records; Kanto %d -> %d; %d in all' % (len(keep), len(a) - len(keep), len(take), len(recs)))


if __name__ == '__main__':
    main()
