"""POL-31: New Mauville's 3D models (Wally's Journey). This is a copy of the code added to
3ds_port/scripts/voxel_building_specs.py (Emerald 3DS's generator, not in git - see README.md / docs/POL-37 section 6),
just before "# Fortree's gym", plus its entry in the interiors list:

    {
        "name": "new_mauville_inside",
        "interior": {"layout": "LAYOUT_NEW_MAUVILLE_INSIDE", "ground": [0x210],
                     "pieces": own_shell(new_mauville_inside())},
    },
    {
        "name": "new_mauville_inside_alt",
        "interior": {"layout": "LAYOUT_NEW_MAUVILLE_INSIDE", "ground": [0x210],
                     "draw": NEW_MAUVILLE_HIDDEN, "pieces": new_mauville_inside_alt()},
    },

and gen_voxel_buildings.py: MAX_TEXTURE = (512, 1024) (was the 3DS's 512x512; New Mauville's page is 512x536; our
voxel_building.c takes pages up to 1024x1024). Spliced into pc_data/voxel/buildings.bin with
tools/voxel3ds/splice_buildings.py --layout OURS DONOR OUT 185.
"""
# Wally's Journey (POL-31, Brennan 2026-11-15: New Mauville "the models inside are still 2D whenever in 3D";
# 2026-11-17, asked what: the machines and computers, the electric barriers, the floor switches, and the walls -
# "Too short ... They just look flat like 2D and not 3D"). Emerald 3DS never modelled New Mauville (VOXEL_STATUS:
# not started). Its walls are Mossdeep's gym's kind (mossdeep_gym): every blocked cell of the walls - their cream
# tops, their olive faces, the long strips running back - a run down its column, a piece to each rectangle
# (run_rects), 24 px: the face drawn from the top cell's 9th row down the face cell (21f over 227). The props
# standing in the rooms and against the walls are left out of the walls and stand as their own boxes, one to
# each group of their cells; the barriers and switches are not in this first pass.

NEW_MAUVILLE_FLOOR = ("cdcdcd", "acbdac", "d5ded5", "83948b", "000000")
NEW_MAUVILLE_VOID = {0x208}
# the barriers (x, y of the Top cell, lit Top metatile): a column of 4 cells - Top (the north wall's top),
# TopMid (its face), BottomMid (the corridor), Bottom (the corridor's last rows and the south wall's top edge).
# The bar is the left 8 px of the column. The scripts hide them (setmetatile: Top -> 0x269, TopMid -> 0x271,
# BottomMid -> 0x26d, Bottom -> 0x281) and light them (Blue 2b7/2bf/2c7/2cf, Green 2b6/2be/2c6/2ce)
NEW_MAUVILLE_BARRIERS = [(10, 0, 0x2b7), (21, 2, 0x2b6), (10, 16, 0x2b7), (28, 22, 0x2b6), (10, 24, 0x2b6),
                         (37, 33, 0x2b6), (23, 34, 0x2b7)]
NEW_MAUVILLE_BARRIER = {0x2c6, 0x2c7}  # the corridor's barrier cells: not walls
# the floor switches (x, y, metatile as drawn): blue 236, green 22e, the generator's red 23e; pressed 24f
NEW_MAUVILLE_BUTTONS = [(33, 6, 0x23e), (13, 10, 0x236), (17, 10, 0x22e), (2, 11, 0x22e), (6, 11, 0x236),
                        (25, 18, 0x22e), (16, 22, 0x236), (4, 26, 0x236), (18, 36, 0x22e), (30, 38, 0x236)]
# every barrier hidden: the drawing new_mauville_inside_alt reads its hidden wall halves from
NEW_MAUVILLE_HIDDEN = {}
for _x, _y, _m in NEW_MAUVILLE_BARRIERS:
    NEW_MAUVILLE_HIDDEN.update({(_x, _y): 0x269, (_x, _y + 1): 0x271, (_x, _y + 2): 0x26d, (_x, _y + 3): 0x281})
# props, by kind: (metatiles, face height px)
NEW_MAUVILLE_PROPS = [
    ({0x2a1, 0x2a2, 0x2a9, 0x2aa}, 20),                      # parts shelves
    ({0x2d6, 0x2d7, 0x2de, 0x2df}, 16),                      # computers
    ({0x2b0, 0x2b1, 0x2b8, 0x2b9}, 14),                      # cabinets
    ({0x2c0, 0x2c1, 0x2c2, 0x2c3, 0x2b2, 0x2b3, 0x2ba, 0x2bb, 0x2a3, 0x2a4}, 10),  # crates
    ({0x2d4, 0x2d5, 0x2dc, 0x2dd, 0x2e4, 0x2e5}, 24),        # tank machines
    ({0x2d0, 0x2d1, 0x2d2, 0x2d3, 0x2d8, 0x2d9, 0x2da, 0x2db, 0x2e0, 0x2e1, 0x2e2, 0x2e3,
      0x2e8, 0x2e9, 0x2ea, 0x2eb}, 24),                      # the generator
    ({0x2ab, 0x2ac}, 8),                                     # bench
]
NEW_MAUVILLE_SIDE = (64, 24, 80, 32)  # a stretch of a wall's face (cell (4, 1), 227)


def new_mauville_inside():
    lay = LayoutArt("LAYOUT_NEW_MAUVILLE_INSIDE")
    blocked = lambda x, y: (lay.blocks[y * lay.w + x] >> 10) & 3
    kind = {}
    for k, (ms, h) in enumerate(NEW_MAUVILLE_PROPS):
        for m in ms:
            kind[m] = k
    column = {(x, y + k) for (x, y, _) in NEW_MAUVILLE_BARRIERS for k in (0, 1)}
    # (Brennan 2026-11-17 17:06: "to the south of each switched walls the wall to the bottom of it is still a
    # half wall") the barrier's Bottom cell is the south wall's top band (its rows 4-15) with the bar's end over
    # rows 0-3: the south wall's column there starts below it, its band taken as a 0x237's is (`ext`)
    bottoms = {(x, y + 3) for (x, y, _) in NEW_MAUVILLE_BARRIERS}
    # ... and the south wall under the bar is a wall like the rest, its whole cell, in both states (the bar had
    # taken its west half: the dark notch south of each barrier)
    walls = [(x, y) for y in range(lay.h) for x in range(lay.w)
             if blocked(x, y) and lay.metatile(x, y) not in NEW_MAUVILLE_VOID
             and lay.metatile(x, y) not in NEW_MAUVILLE_BARRIER and lay.metatile(x, y) not in kind
             and (x, y) not in column]
    # POL-31 (Brennan 2026-11-17 16:00, with his picture: "the wall is short and cut off ... make this a full wall";
    # "The cabinet is cut of at the top of it along with the wall behind being short, make the cabinet 3D model
    # and raise the back wall to align with the rest across the top"; "raise them to be even across the top"):
    # a prop standing against a wall (its top row in the wall's face row: the wall cell north of it) leaves that
    # row to the wall, so the wall runs whole behind it; and every wall stands its whole 24 px (rect_pieces
    # whole=True) - a run a single cell tall stood 12, cut short.
    wallset = set(walls)
    against = set()
    for y in range(lay.h):
        for x in range(lay.w):
            if lay.metatile(x, y) in kind and blocked(x, y) and (x, y - 1) in wallset:
                against.add((x, y))
    walls += sorted(against)
    pieces = []
    # the barriers, lit (while their corridor cell holds the lit bar): the bar a solid strip 8 px wide from the
    # north wall's top to the south wall, 24 px tall as the walls; the column's east half of wall stands always
    for (x, y, top) in NEW_MAUVILLE_BARRIERS:
        mid = top + 0x10  # 2b6/2b7 -> 2c6/2c7
        pieces.append(piece("bar_%d_%d" % (x, y), [(x * 16, y * 16, x * 16 + 8, (y + 3) * 16 + 4)], 24,
                            solid=True, when=(x, y + 2, mid)))
        pieces.append(piece("block_bar_%d_%d" % (x, y), [(x * 16 + 8, y * 16, x * 16 + 16, (y + 2) * 16)], 24,
                            side=NEW_MAUVILLE_SIDE, solid=True))
    # the switches: a low round button, while it is drawn up (pressed: flat, as drawn)
    for (x, y, m) in (NEW_MAUVILLE_BUTTONS if os.environ.get("NM_RAISED_BUTTONS") else ()):
        pieces.append(piece("button_%d_%d" % (x, y), [(x * 16 + 2, y * 16 + 1, x * 16 + 15, y * 16 + 15)], 3,
                            leave=NEW_MAUVILLE_FLOOR, side=(x * 16 + 6, y * 16 + 6, x * 16 + 10, y * 16 + 10),
                            when=(x, y, m)))
    # props first (front first): groups of neighbouring prop cells
    seen = set()
    for y in range(lay.h):
        for x in range(lay.w):
            m = lay.metatile(x, y)
            if m not in kind or (x, y) in seen:
                continue
            group, todo = [], [(x, y)]
            seen.add((x, y))
            while todo:
                cx, cy = todo.pop()
                group.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < lay.w and 0 <= ny < lay.h and (nx, ny) not in seen \
                       and kind.get(lay.metatile(nx, ny)) == kind[m]:
                        seen.add((nx, ny))
                        todo.append((nx, ny))
            x0 = min(c[0] for c in group); x1 = max(c[0] for c in group) + 1
            y0 = min(c[1] for c in group); y1 = max(c[1] for c in group) + 1
            h = max(NEW_MAUVILLE_PROPS[kind[lay.metatile(*c)]][1] for c in group)
            hh = min(h, (y1 - y0) * 16 - 4)
            backed = any((cx, cy) in against for (cx, cy) in group)
            # its sides a patch of its own front, inside its outline (not the dark outline the generator
            # otherwise takes: "dark sides" in the interior lint)
            fx = (x0 * 16 + x1 * 16) // 2
            # Wally's Journey, Project QA - Change 13 (Brennan's red boxes on every machine, shelf and desk: "bad 3D
            # model"): neighbouring props of different kinds (a shelf beside a tank machine, the computers beside the
            # generator) had been one box of the tallest one's height, their sides a 4 px stretch of the front pulled
            # across (stripes). Now each kind is its own group (above) and its sides are its casing (plain_side).
            # NM_OLD_PROP_SIDES=1: the stretch of the front, as before.
            # (and the props drawn as more than one thing are modelled so: the desk with a crate on it, the
            # generator's dome on its plate, the tank machine's tank, cabinet, console and coil - each fitted to its
            # drawing. NM_BOX_PROPS=1: one box each, as before)
            X, Y, kk = x0 * 16, y0 * 16, kind[m]
            nm_leave = NEW_MAUVILLE_FLOOR + ("acac8b", "947b6a", "cdcdb4")
            if not os.environ.get("NM_BOX_PROPS") and kk == 2 and (x1 - x0, y1 - y0) == (2, 2):
                # (the crate first: the pieces before take their pixels - the desk's top under it is the crate's)
                pieces.append(piece("prop_crate_%d_%d" % (x0, y0), [(X + 2, Y - 3, X + 15, Y + 10)], 6, base=13,
                                    leave=nm_leave, side="plain"))
                pieces.append(piece("prop_%d_%d" % (x0, y0), [(X, Y + 4, X + 32, Y + 24)], 13,
                                    leave=nm_leave, side="plain"))
                continue
            if not os.environ.get("NM_BOX_PROPS") and kk == 5 and (x1 - x0, y1 - y0) == (4, 4):
                pieces.append(piece("prop_dome_%d_%d" % (x0, y0), [(X + 10, Y + 1, X + 56, Y + 55)], 22, base=2,
                                    leave=nm_leave + ("dedec5", "ffffe6", "b4b4a4", "7b7b6a"), round="lathe"))
                pieces.append(piece("prop_%d_%d" % (x0, y0), [(X, Y + 8, X + 64, Y + 64)], 2,
                                    leave=nm_leave, side="plain"))
                continue
            if not os.environ.get("NM_BOX_PROPS") and kk == 6:
                continue   # (the bench's legs: with its seat, the crates' group below)
            if not os.environ.get("NM_BOX_PROPS") and kk == 3:
                # the crates (and the red parts, the bench's seat): each thing its own box, found by its colours -
                # a stack of crates had stood as one box the stack's size
                stuff = {"f6e67b", "f6c55a", "9c735a", "d5a44a", "c5414a", "f67b7b", "397b9c", "739cb4", "a4bdbd"}
                cimg = {}

                def nmpx(x, y):
                    mm = lay.metatile(x // 16, y // 16)
                    if mm not in cimg:
                        cimg[mm] = lay.cell_image(mm).convert("RGB").load()
                    return "%02x%02x%02x" % cimg[mm][x % 16, y % 16]
                cells = set(group)
                bench = {c for c in cells if lay.metatile(*c) in (0x2a3, 0x2a4)}
                if bench:
                    bx0 = min(c[0] for c in bench) * 16; bx1 = (max(c[0] for c in bench) + 1) * 16
                    by0 = min(c[1] for c in bench) * 16
                    pieces.append(piece("prop_bench_%d_%d" % (bx0 // 16, by0 // 16),
                                        [(bx0, by0, bx1, by0 + 32)], 9, leave=nm_leave, side="plain"))
                own = {(x, y) for (cx, cy) in cells if (cx, cy) not in bench
                       for y in range(cy * 16 - 4, cy * 16 + 16) for x in range(cx * 16, cx * 16 + 16)
                       if y >= 0 and nmpx(x, y) in stuff}
                done = set()
                for st in sorted(own, key=lambda q: (q[1], q[0])):
                    if st in done:
                        continue
                    comp, todo = [], [st]
                    done.add(st)
                    while todo:
                        q = todo.pop()
                        comp.append(q)
                        for nq in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
                            if nq in own and nq not in done:
                                done.add(nq)
                                todo.append(nq)
                    if len(comp) < 12:
                        continue
                    cx0 = min(q[0] for q in comp) - 1; cx1 = max(q[0] for q in comp) + 2
                    cy0 = min(q[1] for q in comp) - 1; cy1 = max(q[1] for q in comp) + 2
                    red = any(nmpx(*q) in ("c5414a", "f67b7b") for q in comp)
                    front = len({q[1] for q in comp if nmpx(*q) == "9c735a"})
                    hh2 = 4 if red else max(4, min(8, front + 1))
                    pieces.append(piece("prop_%s_%d_%d" % ("red" if red else "crate", cx0, cy0),
                                        [(cx0, cy0, cx1, cy1)], hh2, leave=nm_leave, side="plain"))
                continue
            if not os.environ.get("NM_BOX_PROPS") and kk == 4 and (x1 - x0, y1 - y0) == (2, 3):
                pieces.append(piece("prop_%d_%d" % (x0, y0), [(X + 15, Y + 26, X + 32, Y + 48)], 16,
                                    leave=nm_leave, side="plain"))
                pieces.append(piece("prop_cab_%d_%d" % (x0, y0), [(X, Y + 9, X + 16, Y + 48)], 22,
                                    leave=nm_leave, side="plain"))
                pieces.append(piece("prop_coil_%d_%d" % (x0, y0), [(X + 24, Y + 12, X + 32, Y + 26)], 8,
                                    leave=nm_leave, side="plain"))
                pieces.append(piece("prop_tank_%d_%d" % (x0, y0), [(X + 8, Y + 1, X + 24, Y + 26)], 16,
                                    leave=nm_leave, side="plain"))
                continue
            pieces.append(piece("prop_%d_%d" % (x0, y0), [(x0 * 16, y0 * 16, x1 * 16, y1 * 16)], hh,
                                leave=NEW_MAUVILLE_FLOOR, against=(y0 + 1) * 16 if backed else None,
                                side=((fx - 2, y1 * 16 - hh + 3, fx + 2, y1 * 16 - 4)
                                      if os.environ.get("NM_OLD_PROP_SIDES") else "plain")))
    # a wall whose top is drawn on the walkable cell north of it (0x237 and its kind: the wall's top band and
    # the top of its face on a floor cell - the cartridge lets you walk there, behind the wall) takes those
    # rows too: its drawing from the band down, as a wall whose top cell is blocked has it (Brennan's red boxes
    # 1 and 4: those walls stood with their top cut off). `ext`: the north cell's bottom rows that are not floor.
    floor_rgb = set(NEW_MAUVILLE_FLOOR[:4])

    def ext(x, y):
        if (x, y) in bottoms:
            return 12
        if y < 0 or blocked(x, y):
            return 0
        im = lay.cell_image(lay.metatile(x, y)).convert("RGB")
        px = im.load()
        n = 0
        for r in range(15, -1, -1):
            if any("%02x%02x%02x" % px[c, r] not in floor_rgb for c in range(16)):
                n += 1
            else:
                break
        return n if n < 16 else 0
    # and a run whose first cell's top rows are the black past the walls (0x21f: rows 0-3) starts below them,
    # so every wall's top is its cream band, the same depth everywhere ("check every wall in new mauville and
    # check if their tops align with one another make it make sense and look clean")
    def black_top(x, y):
        im = lay.cell_image(lay.metatile(x, y)).convert("RGB")
        px = im.load()
        n = 0
        for r in range(16):
            if all(px[c, r] == (0, 0, 0) for c in range(16)):
                n += 1
            else:
                break
        return n if n < 16 else 0
    # POL-31 (Brennan 2026-11-17 17:06: "check every wall in new mauville and check if their tops align with one
    # another make it make sense and look clean"): the walls are built in half cells, 8 px wide, as drawn - a thin
    # wall running north-south is drawn 8 px wide down one half of its cells (0x26a/272/27a/282, the other half
    # the black past the walls), and where it meets an east-west wall the cell is half each (0x28e/296). Whole
    # cells had stood a thin wall a whole cell wide over the black, and one column's run went on from an
    # east-west wall down the thin wall, the east-west wall's face laid flat as its top (the dark "half walls"
    # south of the barriers). Now: a half that is all black is no wall; a half's run ends at its foot (its face
    # down to the outline in row 15: the wall's front), so every wall's front is its drawn face, 24 px up.
    pix = {}

    def half(x, y, h):
        m = lay.metatile(x, y)
        if m not in pix:
            im = lay.cell_image(m).convert("RGB")
            px = im.load()
            pix[m] = [["%02x%02x%02x" % px[c, r] for c in range(16)] for r in range(16)]
        return [row[h * 8:h * 8 + 8] for row in pix[m]]
    FACE = {"acac8b", "947b6a"}

    def black(rows):
        return all(c == "000000" for row in rows for c in row)

    def foot(rows):
        return all(c == "414a6a" for c in rows[15][1:7]) and any(c in FACE for c in rows[14])

    def black_top_h(rows):
        n = 0
        for row in rows:
            if all(c == "000000" for c in row):
                n += 1
            else:
                break
        return n if n < 16 else 0
    halves = [(2 * x + h, y) for (x, y) in walls for h in (0, 1) if not black(half(x, y, h))]
    split = []
    for (hx, y0, y1) in runs_of(halves):
        start = y0
        for y in range(y0, y1 + 1):
            if y < y1 and foot(half(hx // 2, y, hx % 2)):
                split.append((hx, start, y))
                start = y + 1
        split.append((hx, start, y1))
    rows = {}
    for (hx, y0, y1) in split:
        x = hx // 2
        if (x, y0) in bottoms:
            e = -4   # the barrier's Bottom cell: the bar's end over rows 0-3, the south wall's band from row 4
        else:
            e = ext(x, y0 - 1) or -black_top_h(half(x, y0, hx % 2))
        rows.setdefault((y0, y1, e), []).append(hx)
    for (y0, y1, e), xs in sorted(rows.items()):
        xs.sort()
        start = prev = xs[0]
        for hx in xs[1:] + [None]:
            if hx is None or hx != prev + 1:
                pieces.append(piece("block_%d_%d_%d" % (start, y0, prev), [(start * 8, y0 * 16 - e, (prev + 1) * 8,
                                                                            (y1 + 1) * 16)], 24,
                                    side=NEW_MAUVILLE_SIDE, solid=True))
                start = hx
            if hx is not None:
                prev = hx
    return pieces



def new_mauville_inside_alt():
    """The barriers hidden: each column's west half of wall, as the hidden drawing has it."""
    return [piece("block_hid_%d_%d" % (x, y), [(x * 16, y * 16, x * 16 + 8, (y + 2) * 16)], 24,
                  side=NEW_MAUVILLE_SIDE, solid=True, when=(x, y, 0x269))
            for (x, y, _) in NEW_MAUVILLE_BARRIERS]
