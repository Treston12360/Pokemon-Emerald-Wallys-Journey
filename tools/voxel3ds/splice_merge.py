#!/usr/bin/env python3
"""Copy every placement a donor buildings.bin has at one cell of a layout into ours, its drawing added to OUR page.

usage: splice_merge.py OURS.bin DONOR.bin OUT.bin LAYOUT_ID X Y [--replace]
  --replace: OURS's placements at that cell are dropped first.

Project QA Change 13 (2026-12-15). splice_buildings.py swaps a layout's whole page for the donor's, so it needs the
donor's drawings of every other model of that layout to be ours texel for texel - and pc_data's rooms were made by
generators of several dates, so a model fixed in today's generator (a chair, a machine) could only come in with the
whole room as today's generator makes it, every other model changed with it. Here only the donor placements at
(X, Y) come over: their models (vertices, heights, footprints, quarters) and their ground patches, and the part of
the donor's page they read (the models' drawings and the patches' pixels, as one rectangle) is added under OUR
layout's page, rows of 8 at its foot (the page grows; the PICA200's largest texture is 1024 rows). Nothing of
OURS's other models moves.
"""
import math
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_buildings import parse, write, u16, u32, read_anim  # noqa: E402

MORTON = (0, 1, 4, 5, 16, 17, 20, 21)


def tix(x, y, w):
    return ((y // 8) * (w // 8) + x // 8) * 64 + (MORTON[x % 8] | (MORTON[y % 8] << 1))


def fl(v, o):
    return struct.unpack_from('<f', v, o)[0]


def main():
    ours, donor = parse(sys.argv[1]), parse(sys.argv[2])
    out, lid, px, py = sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
    replace = '--replace' in sys.argv[7:]
    at = lambda p: (u16(p, 0), u16(p, 4), u16(p, 6)) == (lid, px, py)

    hits = [p for p in donor['places'] if at(p)]
    assert hits, 'no donor placement there'
    if replace:
        drop = [i for i, p in enumerate(ours['places']) if at(p)]
        assert not [c for c in ours['conds'] if u16(c, 0) in drop], 'conditions on a replaced placement'
        keep = [p for i, p in enumerate(ours['places']) if i not in drop]
        for c in ours['conds']:
            i = u16(c, 0)
            struct.pack_into('<H', c, 0, i - sum(1 for d in drop if d < i))
        ours['places'] = keep
    assert not [p for p in ours['places'] if at(p)], 'OURS already has a placement there (--replace)'
    ours_on = [p for p in ours['places'] if u16(p, 0) == lid]
    assert ours_on, 'OURS has no placement in that layout: no page to add to'
    opages = {u16(ours['pms'][u16(p, 2)], 2) for p in ours_on}
    assert len(opages) == 1, 'OURS layout pages: %r' % opages
    page = opages.pop()
    dpages = {u16(donor['pms'][u16(p, 2)], 2) for p in hits}
    assert len(dpages) == 1
    dpage = dpages.pop()

    for one in hits:
        hits1 = [one]
        # what of the donor's page they read, in its pixels
        xs, ys = [], []
        for p in hits1:
            pm = donor['pms'][u16(p, 2)]
            m = donor['models'][u16(pm, 0)]
            ox, oy = struct.unpack_from('<hh', pm, 4)
            first, count = u32(m, 4), u32(m, 8) & 0x7FFFFFFF
            for k in range(first, first + count):
                xs.append(ox + fl(donor['verts'][k], 12)); ys.append(oy + fl(donor['verts'][k], 16))
            n, f0 = u16(p, 10), u32(p, 12)
            for k in range(f0, f0 + n):
                xs.append(fl(donor['verts'][k], 12)); ys.append(fl(donor['verts'][k], 16))
        x0, y0 = max(0, int(math.floor(min(xs)))), max(0, int(math.floor(min(ys))))
        x1, y1 = int(math.ceil(max(xs))), int(math.ceil(max(ys)))
        dw, dh_raw = u16(donor['pages'][dpage], 0), u16(donor['pages'][dpage], 2)
        dh, dglass = dh_raw & 0x7FFF, bool(dh_raw & 0x8000)
        x1, y1 = min(x1, dw), min(y1, dh)
        ow, oh_raw = u16(ours['pages'][page], 0), u16(ours['pages'][page], 2)
        oh, oglass = oh_raw & 0x7FFF, bool(oh_raw & 0x8000)
        if x1 - x0 > ow:
            # our page widened (a power of two, up to 1024): its texels re-laid at the new width, each in its place
            nw = ow
            while nw < x1 - x0:
                nw *= 2
            assert nw <= 1024, 'the drawing (%d wide) is wider than a page can be' % (x1 - x0)
            # (an animated run names its texels by their offset in the page: a page with one cannot be re-laid)
            assert not [r for r in read_anim(ours['anim'])[0] if r[0] == page], 'our page has animated texels'
            old_t = ours['texels'][page]
            t2 = bytearray(2 * nw * oh)
            m2 = bytearray(nw * oh) if oh_raw & 0x8000 else None
            for yy in range(oh):
                for xx in range(ow):
                    si, di = tix(xx, yy, ow), tix(xx, yy, nw)
                    t2[2 * di:2 * di + 2] = old_t[2 * si:2 * si + 2]
                    if m2 is not None:
                        m2[di] = old_t[2 * ow * oh + si]
            ours['texels'][page] = bytes(t2) + (bytes(m2) if m2 is not None else b'')
            struct.pack_into('<H', ours['pages'][page], 0, nw)
            ow = nw
        add = (y1 - y0 + 7) // 8 * 8
        nh = oh + add
        # (the PC game takes pages up to 4096 rows - voxel_building.c TakePage; the 3DS's 1024 is no limit here)
        assert nh <= 4096, 'our page would be %d rows' % nh
        glass = oglass or dglass
        dt, ot = donor['texels'][dpage], ours['texels'][page]
        tex = bytearray(ot[:2 * ow * oh]) + bytearray(2 * ow * add)
        msk = bytearray(ow * nh) if glass else None
        if oglass:
            msk[:ow * oh] = ot[2 * ow * oh:2 * ow * oh + ow * oh]
        # (the new rows: their tiles follow the old ones, whole rows of 8x8 tiles, so the old texels keep their places)
        for y in range(y0, y1):
            for x in range(x0, x1):
                s, d = tix(x, y, dw), tix(x - x0, oh + y - y0, ow)
                tex[2 * d:2 * d + 2] = dt[2 * s:2 * s + 2]
                if glass and dglass:
                    msk[d] = dt[2 * dw * dh + s]
        ours['texels'][page] = bytes(tex) + (bytes(msk) if glass else b'')
        struct.pack_into('<H', ours['pages'][page], 2, nh | (0x8000 if glass else 0))
        dx, dy = -x0, oh - y0          # donor page pixels -> ours

        for p in hits1:
            dpm = donor['pms'][u16(p, 2)]
            dm = donor['models'][u16(dpm, 0)]
            w, h = dm[0], dm[1]
            first, count, hts = u32(dm, 4), u32(dm, 8), u32(dm, 12)
            static, count = count & 0x80000000, count & 0x7FFFFFFF
            new_first = len(ours['verts'])
            ours['verts'] += [bytearray(v) for v in donor['verts'][first:first + count]]
            new_hts = len(ours['heights'])
            ours['heights'] += donor['heights'][hts:hts + w * h]
            ours['quarters'] += donor['quarters'][hts:hts + w * h]
            for k in range(w * h):
                mk = donor['foot'][hts + k]
                if mk != 0xFFFF:
                    ours['masks'].append(bytearray(donor['masks'][mk]))
                    mk = len(ours['masks']) - 1
                ours['foot'].append(mk)
            model = bytearray(dm)
            struct.pack_into('<III', model, 4, new_first, count | static, new_hts)
            ours['models'].append(model)
            pm = bytearray(dpm)
            ox, oy = struct.unpack_from('<hh', dpm, 4)
            struct.pack_into('<HHhh', pm, 0, len(ours['models']) - 1, page, ox + dx, oy + dy)
            ours['pms'].append(pm)
            place = bytearray(p)
            n, f0 = u16(p, 10), u32(p, 12)
            new_extra = len(ours['verts'])
            for k in range(f0, f0 + n):
                v = bytearray(donor['verts'][k])
                struct.pack_into('<ff', v, 12, fl(v, 12) + dx, fl(v, 16) + dy)
                ours['verts'].append(v)
            struct.pack_into('<H', place, 2, len(ours['pms']) - 1)
            struct.pack_into('<I', place, 12, new_extra if n else 0)
            idx = len(ours['places'])
            for i, q in enumerate(ours['places']):
                if u16(q, 0) > lid:
                    idx = i
                    break
            ours['places'].insert(idx, place)
            for c in ours['conds']:
                if u16(c, 0) >= idx:
                    struct.pack_into('<H', c, 0, u16(c, 0) + 1)
            for c in donor['conds']:
                if donor['places'][u16(c, 0)] is p:
                    c = bytearray(c)
                    struct.pack_into('<H', c, 0, idx)
                    ours['conds'].append(c)
    have = {bytes(v) for v in ours['variants']}
    for v in donor['variants']:
        if u16(v, 0) == lid and bytes(v) not in have:
            ours['variants'].append(bytearray(v))
    assert len(ours['heights']) < 65536
    print('%d placements; %d bytes' % (len(hits), write(ours, out)))


if __name__ == '__main__':
    main()
