#!/usr/bin/env python3
"""Ever Grande's stone hedges raised, read off the game's drawing: gen_hedges.py BUILDINGS HEADER_OUT

Project QA Change 13 (Brennan, Change 12 EverGrandeCity_03: "All hedges need to be 3D", twice): the low stone walls
round Ever Grande's flower beds (its tileset's 0x232-0x237, 0x23A and the bed edges 0x299-0x29E) lay flat - their top
drawn light, their front drawn dark. As the curbs (gen_curbs.py): each pixel column's run of hedge becomes a box - its
top the light stones (164,172,123 / 197,197,164 / 222,222,197), seen RISE px up, its front the dark stones under them
(98,98,123 / 131,131,139; the navy outline 65,74,106 goes with whichever it borders), RISE the front's drawn height
(a column with no front - the runs north-south - stands at the hedge's usual height, the median of the fronts).
Cells under a model (buildings.bin) are left to it. Writes src/platform/voxel3d/voxel_hedges_table.h
(src/platform/voxel3d/voxel_mesh_builder.c EmitHedgeRow).
"""
import os, re, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get('E3DS_SCRIPTS', '/home/claude/e3ds-dev/3ds_port/scripts'))
import voxel_building as vb
from splice_buildings import parse, u16, u32

LAYOUTS = ('LAYOUT_EVER_GRANDE_CITY',)
TOP = [(164, 172, 123), (197, 197, 164), (222, 222, 197)]
FRONT = [(98, 98, 123), (131, 131, 139)]
NAVY = (65, 74, 106)
MIN_TOP = 20
# the Frontier's flower planters (General 0x005-0x007): their rim's first row (col 1 a4625a, col 12 6a5a5a), the soil
# under it 5 rows on (col 1 413931); WJPC-free: PLANTER_RISE px tall
PLANTER_LAYOUTS = ('LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST', 'LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST')
PLANTER = {0x005, 0x006, 0x007}
PLANTER_RIM, PLANTER_CORNER, PLANTER_SOIL = (0xa4, 0x62, 0x5a), (0x6a, 0x5a, 0x5a), (0x41, 0x39, 0x31)
PLANTER_RISE = int(os.environ.get('PLANTER_RISE', '6'))
MANUAL_BOXES = {'LAYOUT_SLATEPORT_CITY': [(161, 175, 577, 581, 590, 9)]}   # a hedge cell: at least this many light-stone pixels
# the hedge's metatiles (Ever Grande's tileset): tops on grass 0x22A-0x22F, the runs 0x232-0x237 and 0x263, the dark
# fronts 0x233-0x235 / 0x23A, tops under the flower beds 0x298-0x2A7, a run's end on the one across it 0x273
HEDGE = set(range(0x22A, 0x230)) | set(range(0x232, 0x238)) | {0x23A, 0x263, 0x273} | set(range(0x298, 0x2A8))


def image(L):
    im = np.zeros((L.h * 16, L.w * 16, 3), np.uint8); c = {}
    for y in range(L.h):
        for x in range(L.w):
            m = L.metatile(x, y)
            if m not in c:
                c[m] = np.array(L.cell_image(m, (0, 1)).convert('RGB'))
            im[y * 16:y * 16 + 16, x * 16:x * 16 + 16] = c[m]
    return im


def isin(im, cols):
    out = np.zeros(im.shape[:2], bool)
    for c in cols:
        out |= np.all(im == c, axis=2)
    return out


def main():
    src, header = sys.argv[1:3]
    f = parse(src)
    consts = {}
    for line in open(os.path.join(vb.ROOT, 'include/constants/layouts.h')):
        mm = re.match(r'#define (LAYOUT_\w+) (\d+)', line)
        if mm:
            consts[mm.group(1)] = int(mm.group(2))
    tables = []
    for lid in LAYOUTS:
        num = consts[lid]; L = vb.LayoutArt(lid)
        im = image(L)
        top, front, navy = isin(im, TOP), isin(im, FRONT), np.all(im == NAVY, axis=2)
        # hedge cells: enough light stone, a secondary (Ever Grande) metatile, not under a model
        cell = np.zeros((L.h, L.w), bool)
        for y in range(L.h):
            for x in range(L.w):
                if L.metatile(x, y) in HEDGE and top[y * 16:y * 16 + 16, x * 16:x * 16 + 16].sum() >= MIN_TOP:
                    cell[y, x] = True
        for p in f['places']:
            if u16(p, 0) != num:
                continue
            mi = u16(f['pms'][u16(p, 2)], 0); m = f['models'][mi]; w, h, hts = m[0], m[1], u32(m, 12)
            x, y = u16(p, 4), u16(p, 6)
            for j in range(h):
                for i in range(w):
                    if f['heights'][hts + j * w + i] < 255 and f['heights'][hts + j * w + i] > 0 \
                       and 0 <= x + i < L.w and 0 <= y + j < L.h:
                        cell[y + j, x + i] = False
        # a front's cells: the cell under a hedge cell whose top half is dark (0x233/0x234 under 0x29x)
        allow = np.repeat(np.repeat(cell, 16, 0), 16, 1)
        for y in range(L.h - 1):
            for x in range(L.w):
                # (a hedge's own only: the signpost before one has the same greys along its top - it was read as more of the front, and
                # the hedge behind the sign got none: a square of grass in the wall, Project QA Change 14)
                if cell[y, x] and L.metatile(x, y + 1) in HEDGE and front[(y + 1) * 16:(y + 1) * 16 + 8, x * 16:x * 16 + 16].sum() >= 30:
                    allow[(y + 1) * 16:(y + 2) * 16, x * 16:x * 16 + 16] = True
        hedge = (top | front | navy) & allow
        H, Wd = hedge.shape
        cols = []
        for x in range(Wd):
            r = 0
            while r < H:
                if not hedge[r, x]:
                    r += 1; continue
                r0 = r
                while r < H and hedge[r, x]:
                    r += 1
                seg = slice(r0, r)
                tr = np.nonzero(top[seg, x])[0]
                if len(tr) == 0:
                    continue
                # the front begins at the first dark stone (its light highlights are front too), the navy line over it
                # included; a column with no dark stone is all top
                dark = front[seg, x] | navy[seg, x]
                fr = [k for k in range(len(dark) - 2) if front[r0 + k, x] and dark[k + 1] and dark[k + 2]]
                if fr:
                    rtop = r0 + fr[0]
                    if rtop - 1 >= r0 and navy[rtop - 1, x]:
                        rtop -= 1
                    r1 = r
                else:
                    rtop = r1 = r
                if rtop <= r0 + tr[0]:
                    continue
                cols.append((x, r0 + tr[0], rtop, r1))
        fronts = [c[3] - c[2] for c in cols if c[3] - c[2] >= 4]
        rise = int(np.median(fronts)) if fronts else 8
        # (one box per cell along a run, at the run's median rows there: column by column the stones' wavy outline
        # stood up as a fence of 1 px side faces, the top streaked)
        groups = {}
        for x, r0, rt, r1 in cols:
            groups.setdefault((x // 16, r0 // 16), []).append((x, r0, rt, r1))
        cols = []
        for k, g in groups.items():
            med = lambda i: int(np.median([c[i] for c in g]))
            r0, rt, r1 = med(1), med(2), med(3)
            for c in g:
                cols.append((c[0], r0, rt, r1))
        runs = {}
        for x, r0, rt, r1 in cols:
            d = r1 - rt if r1 - rt >= 4 else 0
            runs.setdefault((r0, rt, r1 if d else rt, d or rise), []).append(x)
        boxes = []
        for (r0, rt, r1, rs), xs in runs.items():
            xs.sort(); s = xs[0]
            for i in range(1, len(xs) + 1):
                if i == len(xs) or xs[i] != xs[i - 1] + 1:
                    boxes.append((s, xs[i - 1] + 1, r0, rt, r1, rs))
                    if i < len(xs): s = xs[i]
        # one cell each (its own lift): cut at the cells' columns and rows
        cut = []
        for (x0, x1, r0, rt, r1, rs) in boxes:
            xs = list(range((x0 // 16 + 1) * 16, x1, 16))
            for a, b in zip([x0] + xs, xs + [x1]):
                ys = list(range((r0 // 16 + 1) * 16, max(r1, rt), 16))
                for c, d in zip([r0] + ys, ys + [max(r1, rt)]):
                    if d < max(r1, rt):
                        if c < rt:
                            cut.append((a, b, c, min(d, rt), min(d, rt), rs))
                    else:
                        cut.append((a, b, c, max(c, rt), r1, rs))
        # (a pixel column at a cell's side whose run was not read - its outline alone at the top - though the front is drawn on it: the box
        # beside it goes over it; a line of grass stood in the wall there, beside the run that ends on it. Change 14)
        for i, (a, b, c, d, e, rs) in enumerate(cut):
            if e > d and b % 16 == 15 and not any(q[0] <= b < q[1] and q[2] // 16 == c // 16 for q in cut) \
               and hedge[d:e, b].sum() >= (e - d) - 2:
                cut[i] = (a, b + 1, c, d, e, rs)
        for i, (a, b, c, d, e, rs) in enumerate(cut):
            if e > d and a % 16 == 1 and not any(q[0] <= a - 1 < q[1] and q[2] // 16 == c // 16 for q in cut) \
               and hedge[d:e, a - 1].sum() >= (e - d) - 2:
                cut[i] = (a - 1, b, c, d, e, rs)
        cut.sort(key=lambda b: (b[2] // 16, b[0] // 16, b))
        tables.append((num, lid, cut))
        print(lid, num, 'hedge cells', int(cell.sum()), 'boxes', len(cut), 'rise', rise)
    # Project QA Change 13 (Brennan, Change 12 BattleFrontier_OutsideWest_03/07: "all these flower pots need to be 3D"):
    # the Frontier's flower planters (General metatiles 0x005-0x007, one or two a cell: 14 px wide, the rim and flowers
    # rows 0-4, the soil-dark front rows 5-7) lay flat. Each a box PLANTER_RISE px tall, its top the rim and flowers, its
    # front the drawn front (3 px) stood up to that height.
    for lid in PLANTER_LAYOUTS:
        num = consts[lid]; L = vb.LayoutArt(lid)
        under = set()
        for p in f['places']:
            if u16(p, 0) != num:
                continue
            mi = u16(f['pms'][u16(p, 2)], 0); m = f['models'][mi]; w, h, hts = m[0], m[1], u32(m, 12)
            x, y = u16(p, 4), u16(p, 6)
            for j in range(h):
                for i in range(w):
                    if 0 < f['heights'][hts + j * w + i] < 255:
                        under.add((x + i, y + j))
        boxes = []
        for y in range(L.h):
            for x in range(L.w):
                if L.metatile(x, y) not in PLANTER or (x, y) in under:
                    continue
                im = np.array(L.cell_image(L.metatile(x, y), (0, 1)).convert('RGB'))
                for r in range(0, 9):
                    if tuple(im[r, 1]) == PLANTER_RIM and tuple(im[r, 12]) == PLANTER_CORNER and tuple(im[r + 5, 1]) == PLANTER_SOIL:
                        boxes.append((x * 16 + 1, x * 16 + 15, y * 16 + r, y * 16 + r + 5, y * 16 + r + 8, PLANTER_RISE))
        boxes.sort(key=lambda b: (b[2] // 16, b[0] // 16, b))
        tables.append((num, lid, boxes))
        print(lid, num, 'planters', len(boxes), 'rise', PLANTER_RISE)
    # Project QA Change 13 (Brennan, Change 12 SlateportCity_04: "Sign needs to be 3D"): boxes placed by hand, as
    # (layout, x0, x1, r0, rTop, r1, rise) in layout pixels - Slateport market's price board (0x366 at 10,36, drawn
    # face on, rows 1-13 of its cell) stood up as a box 9 px tall, its top frame rows 1-4 its top. (Slateport's models are hand-edited - curbs - so the
    # generator's splice would bring back what was taken off; the board is a box here instead.)
    for lid, boxes in MANUAL_BOXES.items():
        num = consts[lid]
        tables.append((num, lid, sorted(boxes, key=lambda b: (b[2] // 16, b[0] // 16, b))))
        print(lid, num, 'manual boxes', len(boxes))
    with open(header, 'w') as o:
        o.write('/* Generated by tools/voxel3ds/gen_hedges.py - Ever Grande\'s stone hedges, the Frontier\'s planters and hand-placed boxes raised (see there). Do not edit. */\n')
        o.write('typedef struct { uint16_t x0, x1, r0, rTop, r1, rise; } HedgeBox;   /* layout pixels */\n')
        for num, lid, boxes in tables:
            o.write('static const HedgeBox kHedges_%d[] = {\n' % num)
            for b in boxes:
                o.write('    {%d, %d, %d, %d, %d, %d},\n' % b)
            o.write('};\n')
        o.write('static const struct { uint16_t layout; uint16_t count; const HedgeBox *boxes; } kHedgeLayouts[] = {\n')
        for num, lid, boxes in tables:
            o.write('    {%d, %d, kHedges_%d},   /* %s */\n' % (num, len(boxes), num, lid))
        o.write('};\n')


if __name__ == '__main__':
    main()
