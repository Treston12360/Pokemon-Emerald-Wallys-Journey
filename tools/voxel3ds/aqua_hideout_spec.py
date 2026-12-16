"""Project QA - Change 13: the Aqua Hideout's rooms (Wally's Journey). A copy of everything from AQUA_TANKS to the
rooms' SPECS (aqua_hideout(), aqua_props(), AQUA_PIT) as it stands in 3ds_port/scripts/voxel_building_specs.py (Emerald
3DS's generator, not in git - see README.md), and below it the shipyard robot's line (shipyard_1f(), found again in the
Aqua Hideout B1F). Generator changes beside it (gen_voxel_buildings.py): a prop_aq*/prop_box* piece whose pixels another
piece already took is skipped, not an error; the Abandoned Ship deck's stacks are not found again in the Aqua
Hideout (WJ_AQUA_DECK_STACKS=1: they are); MAX_TEXTURE (512, 1024); voxel_fortree.palm takes extra_trunk (ignored).
Generated WHOLE (gen_voxel_buildings.py --output DONOR: the other rooms' furniture is found in the hideout only when
they are built too) and spliced with splice_buildings.py --layout OURS DONOR OUT 81, 82 (the shipyard), 143, 144, 145.
The B2F map's first row: its three cells at 30-32 are the back wall's top (0x219), '#' (they were '.', a notch).
"""
AQUA_TANKS = {"1F": ((2, 16), (24, 19), (2, 23), (24, 24)), "B2F": ((17, 7), (21, 8), (25, 8), (28, 8))}
AQUA_FLOOR = ("acb494", "839473", "dedec5", "6a7b41", "8bb4ac", "a4cdbd", "9c8b94", "628b83", "739c8b")
AQUA_SEE = AQUA_FLOOR + ("526ad5", "29418b", "39529c", "6a83d5", "acc5e6", "8ba4de")
AQUA_MAPS = {
    "1F": """
.....######################.
.....#################.####.
.#####....................#.
.#####....................#.
.#........................#.
.#......------------......#.
.#......[..........]......#.
.#......[..........]......#.
.#......------------......#.
.#........................#.
.#........................#.
.#...--------..--------...#.
.#...[................]...#.
.#...[................]...#.
.#...[................]...#.
.#...[................]...#.
.#...-................-...#.
.#........................#.
.#........................#.
.#...-................-...#.
.#...[................]...#.
.#...[................]...#.
.#...[................]...#.
.#...[................]...#.
.#...-................-...#.
.#........................#.
.#........................#.
.#........................#.
.#........................#.
............................
""",
    "B1F": """
.......###########################......###########
.......#####.#####.##########.####......###########
########......#..........#.......#......#.........#
###.####......#..........#.......#......#.........#
#.............#..........#.......#......#.........#
#.............#..........#.......#......#.........#
#.............####################......#---------#
#.............####################......#[.......]#
#.............#..........#.......#......#---------#
#.............#..........#.......#......#.........#
#.............#..........#.......#......#---------#
#.............#..........#.......#......#[.......]#
##########################.......#......#---------#
##########################.......#......#.........#
#........................#########......#---------#
#........................#########......#[.......]#
#---------------.................#......#---------#
#[.............].................#......#.........#
#[.............].................#......#.........#
#---------------.................#......###########
#................................#......###########
#................................#.................
##################################.................
##################################.................
""",
    "B2F": """
......############################
......######.#####.###############
#######.......#..................#
###.###.......#..................#
#.....#.......#..................#
#.....#.......#..................#
#.....#.......#..................#
#.....#.......#..................#
#.....#.......#..................#
#.....#.......#..................#
###############..................#
###############..................#
#.............#..................#
#.............#..................#
#.............#.........##########
#-------------#.........##########
#..............---------.........#
#......................].........#
#......................-.........#
#................................#
#......................-.........#
#......................].........#
#......................-##########
#-----------------------##########
""",
}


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
    # (Project QA Change 13 - Brennan, Change 12 AquaHideout_B2F_00 box 7 "weird off wall line and floor showing",
    # AquaHideout_B1F_00 box 10 "fix wall/floor": a wall's drawing starts 4 px into the cell north of it - its top's
    # white lip; cut at its cell's top, that lip lay flat on the floor a strip north of the wall, the floor between.
    # Where the cell north is floor the wall's piece reaches back over those 4 px, its top running back to its cell's
    # top (as Emerald 3DS's aqua_hideout does). AQUA_NO_LIP=1: as before)
    def lip(x0, y0, x1):
        if os.environ.get("AQUA_NO_LIP") or not y0:
            return 0
        return 4 if all(c == "." for c in rows[y0 // 16 - 1][x0 // 16:x1 // 16]) else 0
    out = [piece("partition_%d_%d" % (x0 // 16, y0 // 16), [(x0, y0 - lip(x0, y0, x1), x1, y1)],
                 min(23, y1 - y0 - 4), leave=AQUA_FLOOR, **({"back": y0} if lip(x0, y0, x1) and os.environ.get("AQUA_LIP_BACK") else {}))
           for (x0, y0, x1, y1) in run_rects(runs_of(at("#")))]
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
    # (Project QA Change 13 - Brennan, Change 12 AquaHideout_B1F_01 box 3 "needs to be 3D, fix seam of flooring
    # through it": B1F's big generator (29-32, 6-11) stood as the wall's drawing above and a low plate below, a strip
    # of floor between them. Its own two blocks, ahead of the walls so they take its pixels: the body, 4 cells wide,
    # from the wall's foot to its ledge (24 high, its dome the top), and the hatch in front, 2 cells wide, a low step
    # (6) whose back is inside the body's front. AQUA_GENERATOR_FLAT=1: as before)
    # (Project QA Change 13 - Brennan, Change 12 AquaHideout_1F_01 box 9 "stairs need to be 3D": the dock's flight
    # down to the water (13-14, 12) lay flat on the floor in the rock band. Real steps, as alcove_steps builds them:
    # two slabs 4 px tall, 3 deep, their fronts the drawing's grey bands, their tops the light ones. AQUA_DOCK_STEPS_FLAT=1:
    # as before)
    if floor == "1F" and not os.environ.get("AQUA_DOCK_STEPS_FLAT"):
        out = alcove_steps("dock_13_12", 13 * 16, 15 * 16, 13 * 16, steps=2, rise=4, tread=3) + out
    # (Project QA Change 13 - Brennan, Change 12 AquaHideout_B1F_00 box 6 "fix wall": the wall running north at
    # column 7 (rows 0-3) ends in a cap and a face drawn into row 4; the shipyard's pillar found again there stood
    # it as a free post taller than the walls, the wall's own run behind it. The wall's own piece, as tall as the
    # others, its face to where its drawing ends; nothing found again in its cells (AQUA_PIT). AQUA_WALL_END_POST=1:
    # as before)
    if floor == "B1F" and not os.environ.get("AQUA_WALL_END_POST"):
        for k, pc in enumerate(out):
            if pc["name"] == "partition_7_0":
                out[k] = piece("partition_7_0", [(7 * 16, 0, 8 * 16, 4 * 16 + 2)], 23, leave=AQUA_FLOOR)
    if floor == "B1F" and not os.environ.get("AQUA_GENERATOR_FLAT"):
        out = [piece("block_generator_29_6", [(29 * 16, 6 * 16 + 4, 33 * 16, 10 * 16 + 8)], 24,
                     leave=AQUA_FLOOR, side=(29 * 16 + 2, 7 * 16 + 12, 29 * 16 + 6, 10 * 16)),
               piece("block_generator_hatch_30_10", [(30 * 16, 10 * 16 + 8, 32 * 16, 11 * 16 + 14)], 6,
                     leave=AQUA_FLOOR, side="plain", back=10 * 16 + 8)] + out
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


# (B1F's generator is its own two blocks (aqua_hideout): the shipyard's submarine capsule and nose, found again there,
# left a strip of floor between them - nothing found again stands in its cells, the room's `pit`)
AQUA_PIT = {"B1F": ([] if os.environ.get("AQUA_GENERATOR_FLAT") else [(29 * 16, 6 * 16, 33 * 16, 12 * 16)])
           + ([] if os.environ.get("AQUA_WALL_END_POST") else [(7 * 16, 16, 8 * 16, 5 * 16)])}
SPECS += [{"name": "aqua_hideout_%s" % f.lower(),
           "interior": {"layout": "LAYOUT_AQUA_HIDEOUT_%s" % f, "ground": [0x228],
                        "pieces": own_shell(aqua_hideout(f)), "pit": AQUA_PIT.get(f, [])}}
          for f in ("1F", "B1F", "B2F")]



# shipyard_1f(), the robot:
#        # (Wally's Journey, Project QA - Change 13: Brennan "fix model" where it is found again in the Aqua Hideout
#        # B1F - its sides were its front's edge columns pulled across, pink and grey stripes. Its sides now the
#        # arm's lavender. SHIPYARD_ROBOT_SIDES=1: as before)
#        piece("robot", [(144, 72, 176, 120)], 24, leave=fl,
#              **({} if os.environ.get("SHIPYARD_ROBOT_SIDES") else {"side": (156, 88, 159, 100)})),
