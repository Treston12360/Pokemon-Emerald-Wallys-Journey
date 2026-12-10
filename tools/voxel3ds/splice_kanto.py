#!/usr/bin/env python3
"""Project ARIA K7: copy every Kanto (FireRed) layout's placements from a DONOR buildings.bin into OURS.

usage: splice_kanto.py OURS.bin DONOR.bin OUT.bin
The donor is made by the 3DS generator with only the Kanto specs (KANTO_ONLY=1, 3ds_port/scripts/kanto_specs.py:
the room shells of every FireRed indoor layout; the towns' buildings, fences and mailboxes - with
KANTO_INTERIORS=0 only these outdoor ones, so the rooms in OURS stay as they are). Each FireRed layout's placements
replace OURS's (none before K7) via splice_buildings.splice_layout: a page of their own per layout. Hoenn's layouts
are left byte for byte. Layout ids are layouts.json's order + 1, as the generator numbers them.
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, splice_layout, u16

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
L = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
frlg = {k + 1 for k, e in enumerate(L) if e and e.get('layout_version') == 'frlg'}
ours, donor = parse(sys.argv[1]), parse(sys.argv[2])
lids = sorted({u16(p, 0) for p in donor['places']} & frlg)
tot = 0
for lid in lids:
    a, g = splice_layout(ours, donor, lid)
    tot += a
print('%d Kanto layouts, %d placements' % (len(lids), tot))
# the game finds a ground variant only below VOXEL_VARIANTS (a cell past it shows its whole drawing)
import re
limit = int(re.search(r'#define VOXEL_VARIANTS (\d+)u', open(os.path.join(
    ROOT, 'src/platform/voxel3d/voxel_atlas.h')).read()).group(1))
if len(ours['variants']) > limit:
    raise SystemExit('%d ground variants: the game finds %d (voxel_atlas.h VOXEL_VARIANTS)'
                     % (len(ours['variants']), limit))
print('%d ground variants (the game finds %d)' % (len(ours['variants']), limit))
print(write(ours, sys.argv[3]), 'bytes')
