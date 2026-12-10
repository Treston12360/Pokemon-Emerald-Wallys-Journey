#!/usr/bin/env python3
"""Project ARIA K7: copy every Kanto (FireRed) layout's placements from a DONOR buildings.bin into OURS.

usage: splice_kanto.py OURS.bin DONOR.bin OUT.bin
The donor is made by the 3DS generator with only the Kanto specs (KANTO_ONLY=1, 3ds_port/scripts/kanto_specs.py:
the room shells of every FireRed indoor layout; the towns' buildings, fences and mailboxes - with
KANTO_INTERIORS=0 only these outdoor ones, so the rooms in OURS stay as they are). Each FireRed layout's placements
replace OURS's (none before K7) via splice_buildings.splice_layout: a page of their own per layout; FireRed layouts'
deck cells (a raised deck's walkers lifted: Nugget Bridge) and animated texels (Celadon's fountain: its jets) are the
donor's. Hoenn's layouts are left byte for byte. Layout ids are layouts.json's order + 1, as the generator numbers them.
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
page_of, dpage_of = {}, {}  # a FireRed layout's page: in OURS (splice_layout appends one per layout), in DONOR
for lid in lids:
    dpage_of[lid] = {u16(donor['pms'][u16(p, 2)], 2) for p in donor['places'] if u16(p, 0) == lid}.pop()
    page_of[lid] = len(ours['pages'])
    a, g = splice_layout(ours, donor, lid)
    assert len(ours['pages']) == page_of[lid] + 1
    tot += a
print('%d Kanto layouts, %d placements' % (len(lids), tot))


# (2026-12-10, owner: "Make them move" - Celadon's fountain) the texels that follow the game's tile animations
# (voxel_building.c's ANIM table: a fountain's jet) of FireRed layouts: the donor's runs, each on the page its
# layout now has in OURS, their lives and the texels around them (statics) after OURS's, their palettes shared
# where OURS has the same colours; OURS's runs for FireRed layouts (none before) dropped. Hoenn's runs keep
# their texels, lives and colours (checked below).
def anim_rows(a):
    if a is None:
        return [], [], [], []
    nr, npal, nl, ns = struct.unpack_from('<HHII', a, 0)
    o = 12
    runs = [list(struct.unpack_from('<HHIHHII', a, o + 20 * i)) for i in range(nr)]
    o += 20 * nr
    pals = [bytes(a[o + 32 * i:o + 32 * (i + 1)]) for i in range(npal)]
    o += 32 * npal
    lives = [list(struct.unpack_from('<HHBBH', a, o + 8 * i)) for i in range(nl)]
    o += 8 * nl
    statics = list(struct.unpack_from('<%dH' % ns, a, o))
    o += 2 * ns
    assert o == len(a), 'ANIM table: %d bytes read of %d' % (o, len(a))
    return runs, pals, lives, statics


def run_data(t, r):
    """A run as the game composes it: its page, layout, offset, blocks; its lives (palettes as colours); statics."""
    runs, pals, lives, statics = t
    page, layout, offset, blocks, nl, fl, fs = runs[r]
    return ((page, layout, offset, blocks),
            [(l[0], l[1], l[2], pals[l[3]], l[4]) for l in lives[fl:fl + nl]],
            statics[fs:fs + blocks * 64])


ot, dt = anim_rows(ours['anim']), anim_rows(donor['anim'])
o_keep = [r for r in range(len(ot[0])) if ot[0][r][1] not in frlg]
d_take = [r for r in range(len(dt[0])) if dt[0][r][1] in frlg]
runs, pals, lives, statics = [], list(ot[1]), [], []
pal_at = {}
for k, c in enumerate(pals):
    pal_at.setdefault(c, k)
for t, r, page in [(ot, r, None) for r in o_keep] + [(dt, r, 0) for r in d_take]:
    (pg, layout, offset, blocks), lv, st = run_data(t, r)
    if page is not None:  # a donor run: its layout's page in OURS, the same drawing (splice_layout copied it)
        assert layout in page_of and pg == dpage_of[layout], 'donor run %d: layout %d page %d' % (r, layout, pg)
        pg = page_of[layout]
    runs.append([pg, layout, offset, blocks, len(lv), len(lives), len(statics)])
    for texel, tile, pixel, colours, bg in lv:
        if colours not in pal_at:
            pal_at[colours] = len(pals)
            pals.append(colours)
        lives.append([texel, tile, pixel, pal_at[colours], bg])
    statics += st
assert len(pals) < 256, 'ANIM palettes: %d (a live names one in a byte)' % len(pals)
if runs:
    blob = bytearray(struct.pack('<HHII', len(runs), len(pals), len(lives), len(statics)))
    for r in runs:
        blob += struct.pack('<HHIHHII', *r)
    for c in pals:
        blob += c
    for l in lives:
        blob += struct.pack('<HHBBH', *l)
    blob += struct.pack('<%dH' % len(statics), *statics)
    ours['anim'] = bytes(blob)
nt = anim_rows(ours['anim'])
for k, r in enumerate(o_keep):
    assert run_data(nt, k) == run_data(ot, r), 'Hoenn run %d changed' % r
for k, r in enumerate(d_take):
    (pg, layout, offset, blocks), lv, st = run_data(nt, len(o_keep) + k)
    _, dlv, dst = run_data(dt, r)
    assert (lv, st) == (dlv, dst), 'Kanto run %d changed' % r
    # the run's texels around its lives are the page's own (statics: "as the page holds them")
    page = ours['texels'][pg]
    assert list(struct.unpack_from('<%dH' % (blocks * 64), page, offset)) == st, 'run %d: not its page\'s texels' % r
print('%d animated runs: %d Hoenn kept, %d Kanto carried (%s)' % (len(runs), len(o_keep), len(d_take), ', '.join(
    'layout %d page %d' % (nt[0][len(o_keep) + k][1], nt[0][len(o_keep) + k][0]) for k in range(len(d_take)))))
# (2026-12-10) the decks of FireRed layouts - where a raised deck lifts its walkers (Nugget Bridge; kanto_specs
# deck_table): OURS's for them dropped, the donor's taken, the table kept in the order the game searches it
# (layout, y, x: voxel_building.c VoxelBuildings_DeckAt)
kanto_decks = [d for d in donor['decks'] if u16(d, 0) in frlg]
ours['decks'] = sorted([d for d in ours['decks'] if u16(d, 0) not in frlg] + kanto_decks,
                       key=lambda d: (u16(d, 0), d[3], d[2]))
print('%d Kanto deck cells' % len(kanto_decks))
# the game finds a ground variant only below VOXEL_VARIANTS (a cell past it shows its whole drawing)
import re
limit = int(re.search(r'#define VOXEL_VARIANTS (\d+)u', open(os.path.join(
    ROOT, 'src/platform/voxel3d/voxel_atlas.h')).read()).group(1))
if len(ours['variants']) > limit:
    raise SystemExit('%d ground variants: the game finds %d (voxel_atlas.h VOXEL_VARIANTS)'
                     % (len(ours['variants']), limit))
print('%d ground variants (the game finds %d)' % (len(ours['variants']), limit))
print(write(ours, sys.argv[3]), 'bytes')
