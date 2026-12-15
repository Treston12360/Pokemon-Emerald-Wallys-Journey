#!/usr/bin/env python3
"""Every curb of the region raised 3 px, read off the game's drawing: gen_curbs.py BUILDINGS_IN BUILDINGS_OUT HEADER_OUT

Brennan 2026-12-14 (Project QA Change 12, q9 on the Battle Frontier's curbs, his pick D): "All these look horrible.
Either some are raised and others aren't, some of the ground in front of them are raised needs to not be, the ones under
the flags are not raised at all. All should be raised by 3px." With his notes on the Frontier, Slateport, Route 110
("All curbs needs fixed") and Route 123 ("curbs needs fixed").

A curb, as the game draws it: a bar of white (255,255,255) at most 6 px thick, ringed by the two greys of its edge
(164,164,164 / 131,131,139), the lower layer of the map's drawing. Its pixels - the white and the greys within 3 px of
it (its ring; its south side: two light rows and a dark one; its east side's dark column) - are its footprint; nothing else of the cell is (the ground in front
stays flat). Each pixel column's run of it becomes a box 3 px tall (src/platform/voxel3d/voxel_mesh_builder.c,
EmitCurbs): its top the run's drawing down to its last white, its front the rows under it (up to 3) (the curb's own south side, as the
game draws it). Neighbouring columns with the same run are one box.

The curb models these replace (gen_voxel_buildings.py specs "curb", "frontier_curb*", ..., stood 3-10 px tall and over
whole cells - some with the ground in front raised, some missing under the flags) are taken off their maps: each
placement entirely on curb cells (and no more than 12 px tall) is dropped from BUILDINGS_OUT (conditions renumbered). Cells under any
other model (a building, the Safari Zone's dock) are left to it; under a flag (a model 0 px tall) the curb is raised.
Layouts: those below (the scan of every layout found curbs in these; Route 121's dock, Southern Island's and Faraway
Island's piers are models already 3 px tall; Lilycove's is the Contest Hall's stair rail, under its model).
"""
import os, re, struct, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get('E3DS_SCRIPTS', '/home/claude/e3ds-dev/3ds_port/scripts'))
import voxel_building as vb
from splice_buildings import parse, write, u16, u32

LAYOUTS = ('LAYOUT_SLATEPORT_CITY', 'LAYOUT_ROUTE110', 'LAYOUT_ROUTE122', 'LAYOUT_ROUTE123',
           'LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST', 'LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST')
W = (255, 255, 255); G1 = (164, 164, 164); G2 = (131, 131, 139)
RISE = 3

def lower_image(L):
    im = np.zeros((L.h * 16, L.w * 16, 3), np.uint8); c = {}
    for y in range(L.h):
        for x in range(L.w):
            m = L.metatile(x, y)
            if m not in c:
                c[m] = np.array(L.cell_image(m, (0,)).convert('RGB'))
            im[y * 16:y * 16 + 16, x * 16:x * 16 + 16] = c[m]
    return im

def footprint(im):
    isW = np.all(im == W, axis=2); isG1 = np.all(im == G1, axis=2); isG2 = np.all(im == G2, axis=2)
    isG = isG1 | isG2
    lab, n = ndimage.label(isW)
    keep = np.zeros_like(isW)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        comp = lab[sl] == i
        if comp.sum() < 16:
            continue
        h, w = comp.shape
        if min(h, w) > 6:
            hr = np.zeros(comp.shape, int); vr = np.zeros(comp.shape, int)
            for r in range(h):
                l2, _ = ndimage.label(comp[r]); hr[r] = np.where(comp[r], np.bincount(l2)[l2], 0)
            for c in range(w):
                l2, _ = ndimage.label(comp[:, c]); vr[:, c] = np.where(comp[:, c], np.bincount(l2)[l2], 0)
            if np.any(comp & (hr > 6) & (vr > 6)):
                continue
        big = np.zeros((h + 2, w + 2), bool); big[1:-1, 1:-1] = comp
        ring = ndimage.binary_dilation(big, structure=np.ones((3, 3))) & ~big
        ys, xs = np.nonzero(ring); ys += sl[0].start - 1; xs += sl[1].start - 1
        ok = (ys >= 0) & (xs >= 0) & (ys < im.shape[0]) & (xs < im.shape[1])
        if not ok.any() or isG[ys[ok], xs[ok]].mean() < 0.85:
            continue
        keep[sl] |= comp
    # its edge: the greys reached from the white within 3 px (the ring, its front's two light rows and the dark one
    # under them, its east side's dark column)
    m = keep.copy()
    for _ in range(3):
        m |= ndimage.binary_dilation(m, structure=np.ones((3, 3))) & isG
    return m, isW

def main():
    src, dst, header = sys.argv[1:4]
    f = parse(src)
    consts = {}
    for line in open(os.path.join(vb.ROOT, 'include/constants/layouts.h')):
        mm = re.match(r'#define (LAYOUT_\w+) (\d+)', line)
        if mm:
            consts[mm.group(1)] = int(mm.group(2))
    tables, off, drop = [], 0, set()
    for lid in LAYOUTS:
        num = consts[lid]; L = vb.LayoutArt(lid)
        mask, white = footprint(lower_image(L))
        cellcurb = mask.reshape(L.h, 16, L.w, 16).any(axis=(1, 3))
        covered = np.zeros((L.h, L.w), bool)
        off_now = 0
        for pi, p in enumerate(f['places']):
            if u16(p, 0) != num:
                continue
            mi = u16(f['pms'][u16(p, 2)], 0); m = f['models'][mi]; w, h, hts = m[0], m[1], u32(m, 12)
            x, y = u16(p, 4), u16(p, 6)
            cells = [(x + i, y + j, f['heights'][hts + j * w + i]) for j in range(h) for i in range(w)
                     if f['heights'][hts + j * w + i] < 255 and 0 <= x + i < L.w and 0 <= y + j < L.h]
            if not cells:
                continue
            top = max(c[2] for c in cells)
            if all(cellcurb[c[1], c[0]] for c in cells) and top <= 12:
                drop.add(pi); off_now += 1   # a curb model: off its map
            elif top > 0:
                for (cx, cy, _) in cells:
                    covered[cy, cx] = True
        mask &= ~np.repeat(np.repeat(covered, 16, 0), 16, 1)
        # columns' runs -> boxes (x0, x1, r0, rTop, r1) in layout pixels; neighbouring columns with one run merged
        runs = {}
        H, Wd = mask.shape
        for x in range(Wd):
            col = mask[:, x]; r = 0
            while r < H:
                if not col[r]:
                    r += 1; continue
                r0 = r
                while r < H and col[r]:
                    r += 1
                # its front: the rows under its last white (the drawn side, 3 px - as tall as it stands)
                d = 0
                while d < 3 and r - 1 - d >= r0 and not white[r - 1 - d, x]:
                    d += 1
                runs.setdefault((r0, r, d), []).append(x)
        boxes = []
        for (r0, r1, d), xs in runs.items():
            xs.sort(); s = xs[0]
            for i in range(1, len(xs) + 1):
                if i == len(xs) or xs[i] != xs[i - 1] + 1:
                    boxes.append((s, xs[i - 1] + 1, r0, r1 - d, r1)); 
                    if i < len(xs): s = xs[i]
        # one cell each (its own lift on the relief): cut at the cells' columns, and down a column at the cells' rows -
        # a piece above the last only its top (rTop = r1: no front)
        cut = []
        for (x0, x1, r0, rt, r1) in boxes:
            xs = list(range((x0 // 16 + 1) * 16, x1, 16))
            for a, b in zip([x0] + xs, xs + [x1]):
                ys = list(range((r0 // 16 + 1) * 16, r1, 16))
                for c, d in zip([r0] + ys, ys + [r1]):
                    if d < r1:
                        if c < rt:
                            cut.append((a, b, c, min(d, rt), min(d, rt)))
                    else:
                        cut.append((a, b, c, max(c, rt), r1))
        boxes = cut
        boxes.sort(key=lambda b: (b[2] // 16, b[0] // 16, b))
        tables.append((num, lid, boxes))
        print(lid, num, 'boxes', len(boxes), 'curb models off', off_now)
    # the placements dropped (the rest keep their order, sorted by layout); a condition names its placement by index
    newidx, kept = {}, []
    for i, p in enumerate(f['places']):
        if i not in drop:
            newidx[i] = len(kept); kept.append(p)
    conds = []
    for c in f['conds']:
        i = u16(c, 0)
        if i in drop:
            continue
        c = bytearray(c); struct.pack_into('<H', c, 0, newidx[i]); conds.append(c)
    f['places'], f['conds'] = kept, conds
    print(write(f, dst), 'bytes ->', dst)
    with open(header, 'w') as o:
        o.write('/* Generated by tools/voxel3ds/gen_curbs.py - every curb raised %d px (see there). Do not edit. */\n' % RISE)
        o.write('typedef struct { uint16_t x0, x1, r0, rTop, r1; } CurbBox;   /* layout pixels */\n')
        for num, lid, boxes in tables:
            o.write('static const CurbBox kCurbs_%d[] = {\n' % num)
            for b in boxes:
                o.write('    {%d, %d, %d, %d, %d},\n' % b)
            o.write('};\n')
        o.write('static const struct { uint16_t layout; uint16_t count; const CurbBox *boxes; } kCurbLayouts[] = {\n')
        for num, lid, boxes in tables:
            o.write('    {%d, %d, kCurbs_%d},   /* %s */\n' % (num, len(boxes), num, lid))
        o.write('};\n#define CURB_RISE_PX %d\n' % RISE)

if __name__ == '__main__':
    main()
