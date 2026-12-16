"""Project QA - Change 13: the Aqua Hideout's props (Wally's Journey). A copy of aqua_hideout() and the new
aqua_props() as they stand in 3ds_port/scripts/voxel_building_specs.py (Emerald 3DS's generator, not in git - see
README.md). Generator changes beside it (gen_voxel_buildings.py): a prop_aq*/prop_box* piece whose pixels another
piece already took is skipped, not an error; the Abandoned Ship deck's stacks are not found again in the Aqua
Hideout (WJ_AQUA_DECK_STACKS=1: they are); MAX_TEXTURE (512, 1024); voxel_fortree.palm takes extra_trunk (ignored).
Generated WHOLE (gen_voxel_buildings.py --output DONOR: the other rooms' furniture is found in the hideout only when
they are built too) and spliced with splice_buildings.py --layout OURS DONOR OUT 143, then 144, then 145.
"""
def aqua_hideout(floor):
    rows = AQUA_MAPS[floor].strip("\n").split("\n")
    # (Project QA Change 13 - Brennan, Change 12 AquaHideout_1F_00 box 9, AquaHideout_B1F_00 boxes 0, 7 and 8,
    # AquaHideout_B2F_00 box 5, "fix entrance", "entrances need fixed": a doorway in a wall - a cell of floor between two of the
    # wall's cells with the wall above it (each a warp) - stood as a notch cut down to the floor, its
    # sides and its dark inside askew. The wall runs on across it, the door drawn on its face. AQUA_DOOR_NOTCH=1: as
    # before)
    if not os.environ.get("AQUA_DOOR_NOTCH"):
        rows = [list(r) for r in rows]
        for y in range(1, len(rows) - 1):
            for x in range(1, len(rows[y]) - 1):
                if rows[y][x] == "." and rows[y - 1][x] == "#" and rows[y][x - 1] == "#" and rows[y][x + 1] == "#":
                    rows[y][x] = "#"
        rows = ["".join(r) for r in rows]
    at = lambda ch: [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == ch]
    out = rect_pieces("partition", runs_of(at("#")), 23, leave=AQUA_FLOOR)
    longs = run_rects(runs_of(at("-")))
    # a side railing's long faces, which the drawing never shows: the bars of
    # the floor's first long railing
    x0, y0 = longs[0][0], longs[0][1]
    bars = (x0 + 2, y0, x0 + 14, y0 + 8)
    out += [piece("edge_rail_%d_%d" % (a // 16, b // 16), [(a, b, c, d)], 12, through=True, leave=AQUA_SEE)
            for (a, b, c, d) in longs]
    # a west side railing two cells long or more is the harbor's or the
    # shipyard's, found again (theirs share its tiles): those single cells
    # long are the floor's own, and the east ones (mirrored) all are
    for ch, dx in (("[", 0), ("]", 8)):
        out += [piece("edge_rail_%s_%d_%d" % ("w" if ch == "[" else "e", a // 16, b // 16),
                      [(a + dx, b, a + dx + 8, d)], 12, through=True, leave=AQUA_SEE, side=bars)
                for (a, b, c, d) in run_rects(runs_of(at(ch))) if ch == "]" or d - b == 16]
    # the tanks with pipes and a control panel along the walls, each floor's
    # own (named as blocks: drawn alike, found from one floor in the other
    # they would stand twice)
    # (Wally's Journey, Project QA - Change 13: Brennan "fix model" on the tanks - their sides a stretch of the
    # front's dark outline pulled across; now their casing. AQUA_OLD_PROPS=1: as before)
    old = bool(os.environ.get("AQUA_OLD_PROPS"))
    # (Project QA Change 13 - Brennan, Change 12 AquaHideout_1F_00/01 "fix model", "needs to be 3D": the machine is
    # drawn from 13 px into the row above its cell - the tank's dome; cut at its cell's top that row lay flat on the
    # floor behind a block too low. Its whole drawing, 22 high. AQUA_TANK_CELL=1: as before)
    tank_old = bool(os.environ.get("AQUA_TANK_CELL"))
    out += [piece("block_tank_%d_%d" % (x, y), [(x * 16, y * 16 - (0 if tank_old else 13), x * 16 + 32, y * 16 + 32)],
                  20 if tank_old else 22, leave=AQUA_FLOOR, **({} if old else {"side": "plain"}))
            for (x, y) in AQUA_TANKS.get(floor, ())]
    if not old:
        out += aqua_props(floor)
    return out


# Wally's Journey, Project QA - Change 13 (Brennan's red boxes on the Aqua Hideout: "needs to be 3D" on the orange
# containers, the computers along the walls, the stools, the bins, the chairs, the glass cases, the TV and its table,
# the sofa and the boat model - all lay flat on the floor, painted). Each its own box (side "plain"), found by its
# pixels inside the cells of its kind; the containers each 8 px wide column, one box to each run ending at its
# vents (its front, 8 px). (metatiles, height, extra leave colours)
AQUA_PROP_KINDS = [
    ({0x230, 0x231, 0x232, 0x238, 0x239, 0x23a}, 16, ("8b94a4", "dedede", "6a7b7b")),   # computers at the walls
    ({0x21d}, 5, ()),                                    # stools
    ({0x205}, 12, ()),                                   # bins
    ({0x3e8, 0x3e9}, 10, ()),                            # chairs
    ({0x3e3, 0x3ea}, 14, ("8b94a4",)),                   # glass cases
    ({0x3f3, 0x3f4, 0x3c3, 0x3c5, 0x3fb, 0x3fc}, 8, ()),  # the TV on its table
    ({0x3f5, 0x3fd, 0x3fa}, 9, ()),                      # the sofa
    ({0x216, 0x217, 0x20e, 0x20f}, 7, ("8b94a4", "dedede", "6a7b7b")),  # the boat model
]
AQUA_CONTAINERS = {0x21f, 0x227, 0x22f, 0x237}


def aqua_props(floor):
    lay = LayoutArt("LAYOUT_AQUA_HIDEOUT_%s" % floor)
    cache = {}

    def px(x, y):
        m = lay.metatile(x // 16, y // 16)
        if m not in cache:
            cache[m] = lay.cell_image(m).convert("RGB").load()
        return "%02x%02x%02x" % cache[m][x % 16, y % 16]
    out = []
    for k, (ms, h, more) in enumerate(AQUA_PROP_KINDS):
        leave = set(AQUA_FLOOR) | set(more)
        own = {(x, y) for cy in range(lay.h) for cx in range(lay.w) if lay.metatile(cx, cy) in ms
               for y in range(cy * 16, cy * 16 + 16) for x in range(cx * 16, cx * 16 + 16)
               if px(x, y) not in leave}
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
            if len(comp) < 20:
                continue
            x0 = min(q[0] for q in comp); x1 = max(q[0] for q in comp) + 1
            y0 = min(q[1] for q in comp); y1 = max(q[1] for q in comp) + 1
            out.append(piece("prop_aq%d_%d_%d" % (k, x0, y0), [(x0, y0, x1, y1)], min(h, y1 - y0 - 2),
                             leave=tuple(leave), side="plain"))
    # the containers: each 8 px column, cut after each block of vents
    cols = {}
    for cy in range(lay.h):
        for cx in range(lay.w):
            if lay.metatile(cx, cy) in AQUA_CONTAINERS:
                for half in (0, 1):
                    cols.setdefault(cx * 2 + half, set()).add(cy)
    for hx, cys in sorted(cols.items()):
        x0 = hx * 8
        ys = [y for cy in sorted(cys) for y in range(cy * 16, cy * 16 + 16)
              if any(px(x, y) not in AQUA_FLOOR for x in range(x0 + 2, x0 + 6))]
        if not ys:
            continue
        # runs of drawn rows
        runs, a, b = [], ys[0], ys[0]
        for y in ys[1:]:
            if y == b + 1:
                b = y
            else:
                runs.append((a, b + 1)); a = b = y
        runs.append((a, b + 1))
        for (ra, rb) in runs:
            vents = [y for y in range(ra, rb) if px(x0 + 3, y) == "835a31"]
            ends, start = [], ra
            k = 0
            while k < len(vents):
                j = k
                while j + 1 < len(vents) and vents[j + 1] - vents[j] <= 4:
                    j += 1
                ends.append(min(rb, vents[j] + 2))
                k = j + 1
            if not ends or ends[-1] < rb - 3:
                ends.append(rb)
            for e in ends:
                if e - start >= 10:
                    out.append(piece("prop_box_%d_%d" % (x0, start), [(x0, start, x0 + 8, e)], 8,
                                     leave=AQUA_FLOOR, side="plain"))
                start = e
    return out


