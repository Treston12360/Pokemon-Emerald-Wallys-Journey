# Wally's Journey PC (Change 13, 2026-12-15): the Pike's and the Palace's glass terminals in 3D. Paste into
# voxel_building_specs.py (before frontier_palace_lobby); the lobbies' terminal pieces call frontier_terminal(...).
# def round_plan(cx, cz, rx, rz, n=16):
#     """Wally's Journey PC: an ellipse (cx, cz, rx across, rz deep) as a plan for PlanPrism - the back west to east,
#     then the front east to west, as the other plans run."""
#     return [(round(cx + rx * math.cos(math.radians(180 + 360 * k / n)), 3),
#              round(cz + rz * math.sin(math.radians(180 + 360 * k / n)), 3)) for k in range(n)]
# 
# 
# def pike_pillar(x, y):
#     """A Battle Pike pillar on cell (x, y): its cap from 15 px above the
#     cell, 21 px tall, as the lobby's. (Wally's Journey PC, Project QA - Change 13: Brennan "weird box" on the Pike
#     lobby's pillars - tried round (WJ_PIKE_ROUND_PILLARS=1), but the drawing is a square column: boxes)"""
#     extra = {"plan": round_plan(x * 16 + 8, y * 16 + 10, 7.0, 5.0)} if os.environ.get("WJ_PIKE_ROUND_PILLARS") else {}
#     return piece("pillar_%d_%d" % (x, y), [(x * 16, y * 16 - 15, x * 16 + 16, y * 16 + 16)], 21, **extra)
# 
# 
# def frontier_terminal(name, x0, y0, leave):
#     """Wally's Journey PC (Project QA - Change 13, Brennan "needs fixed" / "weird box" on the Pike's and the Palace's
#     glass terminals): the terminal on its post (16 x 28 from (x0, y0)) stood as a flat card. Now its screen a block
#     5 px deep and 14 tall on a post 7 px tall, each reading its own rows of the drawing (WJ_FLAT_TERMINALS=1: the
#     card)."""
#     if os.environ.get("WJ_FLAT_TERMINALS"):
#         return piece(name, [(x0, y0, x0 + 16, y0 + 28)], 28, card=True, leave=leave)
#     return piece(name, [(x0, y0, x0 + 16, y0 + 28)], 21, leave=leave,
#                  plan=[("head", [(x0, y0 + 21), (x0 + 16, y0 + 21), (x0 + 16, y0 + 26), (x0, y0 + 26)], 7, 21,
#                         (x0 + 2, x0 + 14, y0 + 19)),
#                        ("post", [(x0 + 5, y0 + 22), (x0 + 11, y0 + 22), (x0 + 11, y0 + 27), (x0 + 5, y0 + 27)], 0, 7,
#                         (x0 + 6, x0 + 10, y0 + 27))])
# 
# 
# def tower_lamp_plan(x, y, n=16):
#     """Wally's Journey PC (Project QA - Change 13, Brennan on the Battle Tower's lamps: "should be its own 3D model"):
#     the lamp on cell (x, y) as a round column - its top drawn as an ellipse 12 px across and 8 rows deep (rows
#     y*16-8 .. y*16), so in the 45-degree view a cylinder 12 px wide and 8 deep, its front on row y*16+15."""
#     cx, cz, rx, rz = x * 16 + 8, y * 16 + 11, 6.0, 4.0
#     return [(round(cx + rx * math.cos(math.radians(180 + 360 * k / n)), 3),
#              round(cz + rz * math.sin(math.radians(180 + 360 * k / n)), 3)) for k in range(n)]
# 
# 
# def tower_battle_room():
#     # the four lamps in its corners, 16 px tall (Wally's Journey PC: round, tower_lamp_plan; WJ_TOWER_BOX_LAMPS=1
#     # the boxes as before)
#     box = bool(os.environ.get("WJ_TOWER_BOX_LAMPS"))
#     return [piece("lamp_%d_%d" % (x, y), [(x * 16, y * 16 - 8, x * 16 + 16, y * 16 + 16)], 16,
#                   **({} if box else {"plan": tower_lamp_plan(x, y)}))
#             for (x, y) in ((0, 2), (9, 2), (0, 8), (9, 8))] + room_shell(160, 144, 32)
# 
# 
# def dome_pre_battle_room():
#     # the black down its west side is beyond the room
#     side = (64, 0, 80, 32)
#     return [
#         piece("wall", [(32, 0, 144, 32)], 32, fill=16, foot=32, side=side),
#         piece("side_w", [], 32, side=side, walls=[((32, 128), (32, 32))]),
#         piece("side_e", [], 32, side=side, walls=[((144, 32), (144, 128))]),
#     ]
# 
# 
# def dome_battle_room():
#     # a wall's top is filled from its own top rows: 8 of them, the banner
#     # being 16 px tall. In two halves: in one, 320 px wide and a cell tall,
#     # its faces read a row past its drawing, and the page has no room for it
#     side = (64, 48, 80, 64)
#     return [
#         piece("wall_w", [(0, 48, 160, 64)], 16, fill=8, foot=64, side=side),
#         piece("wall_e", [(160, 48, 320, 64)], 16, fill=8, foot=64, side=side),
#         piece("side_w", [], 16, side=side, walls=[((0, 160), (0, 64))]),
#         piece("side_e", [], 16, side=side, walls=[((320, 64), (320, 160))]),
#     ]
# 
# 
# def pike_three_path_room():
#     # its pillars, silver, stand here; the other Pike rooms' are these,
#     # found again (a pillar defined in two rooms would be found in each)
#     return [pike_pillar(x, y) for (x, y) in ((0, 4), (4, 4), (8, 4), (12, 4), (3, 10), (8, 10))]
# 
# 
# def pike_wild_mons_room():
#     # the gold pillars in rows across the room; its silver ones are the
#     # three-path room's, found again
#     cells = cell_runs((0, 6, 6), (1, 6, 6), (2, 6, 6), (6, 6, 6), (7, 6, 6), (8, 6, 6))
#     cells += [(x, 8) for x in range(0, 8)] + [(x, 10) for x in range(1, 9)]
#     cells += [(x, 12) for x in range(0, 7)] + [(8, 12), (0, 14)] + [(x, 14) for x in range(2, 9)]
#     cells += [(x, 16) for x in range(0, 7)] + [(8, 16), (0, 18), (1, 18), (7, 18), (8, 18)]
#     return [pike_pillar(x, y) for (x, y) in cells]
# 
# 
# def arena_corridor():
#     """The Battle Arena's corridor runs round a block: its face to the south,
#     shoji 64 px tall, its sides along the corridors; the black over it, and
#     between the two stretches of the back wall, is beyond the room."""
#     side = (64, 0, 80, 48)
#     shoji = (112, 128, 128, 192)
#     return [
#         piece("wall_w", [(0, 0, 96, 48)], 48, fill=16, foot=48, side=side),
#         piece("wall_e", [(192, 0, 288, 48)], 48, fill=16, foot=48, side=side),
#         piece("block", [(48, 128, 240, 192)], 64, fill=16, foot=192, side=shoji),
#         piece("block_sides", [], 64, side=shoji,
#               walls=[((96, 48), (96, 80)), ((48, 80), (48, 192)), ((192, 80), (192, 48)),
#                      ((240, 192), (240, 80))]),
#         piece("side_w", [], 48, side=side, walls=[((0, 224), (0, 48))]),
#         piece("side_e", [], 48, side=side, walls=[((288, 48), (288, 224))]),
#     ] + ([] if os.environ.get("WJ_ARENA_FLAT_POTS") else [
#         # (Wally's Journey, Project QA - Change 13: Brennan "needs to be 3D" - the potted plant by the corridor's
#         # west wall)
#         piece("pot_w", [(0, 47, 16, 64)], 10, leave=("decd83", "eee6a4")),
#     ])
# 
# 
# # (name, layout, ground, pieces[, more of the room's keys])
# FRONTIER_ROOMS = [
#     ("frontier_tower_corridor", "LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_CORRIDOR", 0x229,
#      lambda: room_shell(272, 80, 32)),
#     ("frontier_tower_multi_corridor", "LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_MULTI_CORRIDOR", 0x229,
#      lambda: room_shell(272, 80, 32)),
#     ("frontier_tower_battle_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_BATTLE_ROOM", 0x23a,
#      tower_battle_room),
#     # the Tower's elevator, Trainer Hill's too
#     ("battle_elevator", "LAYOUT_BATTLE_ELEVATOR", 0x265, lambda: room_shell(80, 112, 48)),
#     ("frontier_tower_multi_partner_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_TOWER_MULTI_PARTNER_ROOM",
#      0x200, lambda: room_shell(336, 240, 32)),
#     ("frontier_dome_corridor", "LAYOUT_BATTLE_FRONTIER_BATTLE_DOME_CORRIDOR", 0x341,
#      lambda: room_shell(768, 112, 64)),
#     ("frontier_dome_pre_battle_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_DOME_PRE_BATTLE_ROOM", 0x346,
#      dome_pre_battle_room),
#     # the banner along the foot of the stands, 16 px; the stands stay drawn,
#     # the audience standing in them (as a wall they would hide it)
#     ("frontier_dome_battle_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_DOME_BATTLE_ROOM", 0x309,
#      dome_battle_room),
#     ("frontier_palace_corridor", "LAYOUT_BATTLE_FRONTIER_BATTLE_PALACE_CORRIDOR", 0x201,
#      lambda: room_shell(272, 224, 64)),
#     ("frontier_palace_battle_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_PALACE_BATTLE_ROOM", 0x206,
#      lambda: room_shell(240, 160, 48)),
#     # the pipes, the shutters, the doorways and the desks in the alcoves,
#     # all above row 6, painted on its wall
#     ("frontier_factory_pre_battle_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_FACTORY_PRE_BATTLE_ROOM",
#      0x202, lambda: room_shell(272, 224, 96)),
#     ("frontier_factory_battle_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_FACTORY_BATTLE_ROOM", 0x2f1,
#      lambda: room_shell(208, 192, 64)),
#     # the Pike's: their pillars copper (the lobby's), silver (the three-path
#     # room's) and gold (the wild Pokemon's room's); the normal room's
#     # curtain, which opens by script, is painted on its wall
#     # the corridor's two silver pillars by the curtain are its own (the
#     # curtain behind them is not the three-path room's)
#     ("frontier_pike_corridor", "LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_CORRIDOR", 0x2c1,
#      lambda: [pike_pillar(3, 4), pike_pillar(9, 4)] + room_shell(224, 128, 64)),
#     ("frontier_pike_three_path_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_THREE_PATH_ROOM", 0x2c1,
#      lambda: pike_three_path_room() + room_shell(208, 176, 64)),
#     ("frontier_pike_room_normal", "LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_ROOM_NORMAL", 0x2c1,
#      lambda: room_shell(144, 128, 64)),
#     # its gold pillars, at the room's edges, are drawn a pixel narrower than
#     # the wild room's: its own, and named as its edge's (own_shell) - found
#     # again in the wild room, they would take its pillars' pixels
#     ("frontier_pike_room_final", "LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_ROOM_FINAL", 0x340,
#      lambda: [dict(pike_pillar(x, y), name="edge_pillar_%d_%d" % (x, y))
#               for (x, y) in ((0, 4), (4, 4), (0, 7), (4, 7))] + room_shell(80, 128, 64),
#      {"shade": [0x341]}),
#     # (its floor's shaded cells run on beside the pillars at the ends of
#     # their rows: floor, not theirs)
#     ("frontier_pike_room_wild_mons", "LAYOUT_BATTLE_FRONTIER_BATTLE_PIKE_ROOM_WILD_MONS", 0x2c1,
#      lambda: pike_wild_mons_room() + room_shell(144, 320, 64), {"shade": [0x2da, 0x2d9]}),
#     ("frontier_arena_corridor", "LAYOUT_BATTLE_FRONTIER_BATTLE_ARENA_CORRIDOR", 0x201,
#      arena_corridor),
#     ("frontier_arena_battle_room", "LAYOUT_BATTLE_FRONTIER_BATTLE_ARENA_BATTLE_ROOM", 0x202,
#      lambda: room_shell(256, 176, 48)),
# ]
# 
# 
# def front_corners(w, h):
#     """A room's two bottom corner cells the GBA leaves black, as `open`."""
#     return [[(0, h - 16), (16, h - 16), (16, h), (0, h)],
#             [(w - 16, h - 16), (w, h - 16), (w, h), (w - 16, h)]]
# 
# 
# # Fortree (voxel_fortree.py). The forest floor the tree houses stand on,
# # and what their cells draw that is the wood's: the canopy (both layers of
# # 0x22A, 0x244, 0x237's bottom), the path (0x261, 0x253)
# FORTREE_GROUND = [GRASS, 0x22A, 0x244, 0x237, 0x261, 0x253]
# # a house's cells: not its top corners (small trees of the wood) nor the
# # row under its deck but the ladder's foot
# FORTREE_OWNED = [(i, j) for j in range(5) for i in range(5) if (i, j) not in ((0, 0), (4, 0))] + [(2, 5)]
# FORTREE_OWNED_DEEP = [(i, j) for j in range(6) for i in range(5) if (i, j) not in ((0, 0), (4, 0))] + [(2, 6)]
# 
# 
# def flat_art(make):
#     """flat() for parts read off the art (voxel_fortree): their hidden faces
#     read the grown band."""
#     def parts(art):
#         tex = Mound.with_ring(art, ())
#         return [Grown(p, 2 * art.size[1]) for p in make(art)], tex
#     return parts
# 
# 
# 
# def wj_rounded_plan(x0, x1, z0, z1, rx, rz, seg=6, rz_back=None):
#     """Wally's Journey: a rectangle (x0..x1, z0..z1) with elliptical corners
#     (rx across, rz deep), as a plan for PlanPrism, in the order the space
#     block's plan runs: the back west to east, then the front east to west."""
#     pts = []
#     rb = rz if rz_back is None else rz_back
#     corners = [(x1 - rx, z0 + rb, -90.0, 0.0, rb), (x1 - rx, z1 - rz, 0.0, 90.0, rz),
#                (x0 + rx, z1 - rz, 90.0, 180.0, rz), (x0 + rx, z0 + rb, 180.0, 270.0, rb)]
#     for cx, cz, a0, a1, r in corners:
#         for k in range(seg + 1):
#             a = math.radians(a0 + (a1 - a0) * k / seg)
#             pts.append((cx + rx * math.cos(a), cz + r * math.sin(a)))
#     return pts
# 
# 
# # Wally's Journey, Project QA - Change 13 (Brennan, Change 12 Route119_02 #1: "edge of building has an opening ... maybe
# # look into a better model for the weather institute if its in Emerald 3DS"): Emerald 3DS's own model of the Weather
# # Institute (its upstream dev branch, 2026-12-13: weather_institute(art)), copied as it is. WJ_OLD_WI=1: our POL-36
# # model (weather_institute() below) instead.
# def weather_institute_e3ds(art):
#     """The Weather Institute on Route 119 (art 176 x 128), the same east and
#     west of x 88.
# 
#         body    one flat-roofed block 56 high: a long hall whose ends are
#                 rounded off in facets (the plan below, read off the foot of
#                 the walls and the roof's outline). Its roof is rows 6-55 of
#                 the middle (the louvred panels, the back edge's dark line)
#                 and the brown tops of the ends; its front the walls: the
#                 portico's facade at z 112, the brown panels and the glass
#                 slanting back to the ends.
#         pillars the portico's four, 8 wide, standing 8 in front of the
#                 facade and as high: their tops are the pale caps of rows
#                 56-63, their feet row 119.
#         posts   the same four columns again at the roof's back edge, 3 high
#                 (rows 3-5).
#         steps   the door's, rows 112-119, a slab 1 high.
#         domes   on each end's roof: a wide low one, the white radome on
#                 its shoulder (drawn over it though it is further back, so
#                 it stands higher), a small one on its front and another
#                 beside it on the roof. A solid lifted onto the roof.
# 
#     Route 119's trees are drawn over the west end's foot: there the walls
#     take the east end's pixels, mirrored, and the crowns stay the map's."""
#     W, H = art.size
#     L = 56.0
#     art = art.copy()
#     px = art.load()
#     east = {px[u, v][:3] for v in range(H) for u in range(W // 2, W) if px[u, v][3] >= 128}
#     for v in range(H):
#         for u in range(W // 2):
#             if px[u, v][3] >= 128 and px[u, v][:3] not in east:
#                 px[u, v] = px[W - 1 - u, v]
#     tex = Mound.with_ring(art, ())
#     apx = art.load()
#     half = [(128, 62), (134, 64), (138, 66), (158, 70), (164, 75), (166, 79.5), (168, 83), (168, 93),
#             (166, 95), (164, 97.5), (161, 100), (151, 104), (143, 104.5), (128, 112)]
#     plan = half + [(W - x, z) for (x, z) in reversed(half)]
#     domes = Volume()
#     for m in (lambda x: x, lambda x: W - x):
#         (domes.dome(m(139.5), 32.4, 19.5, 17.1, 8.0)
#          .dome(m(144.5), 27.3, 13.5, 11.2, 11.2, y0=6.0)
#          .dome(m(143.5), 44.9, 5.5, 4.6, 4.6, y0=3.0)
#          .dome(m(157.0), 40.0, 6.0, 5.0, 5.0))
#     roofish = {}
# 
#     def on_domes(u, v):
#         if (u, v) not in roofish:
#             roofish[(u, v)] = v < 52 and silhouette(domes, u, v, 64)
#         return roofish[(u, v)]
#     tex, band = own_bands(tex, H, {"domes": on_domes})
#     other = lambda u, v: apx[u, v][3] >= 128 and not on_domes(u, v)
#     box = lambda x0, x1, z0, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
#     parts = [PlanPrism("institute", plan, 0, L, (122, 126, 119))]
#     for a in (48, 72, 96, 120):
#         parts.append(PlanPrism("pillar", box(a, a + 8, 112, 120), 0, L, (a + 2, a + 6, 119)))
#         parts.append(PlanPrism("post", box(a, a + 8, 60, 62), L, L + 3, (a + 2, a + 6, 119),
#                                top=Tile(a + 1, 4, a + 7, 6)))
#     parts.append(PlanPrism("steps", box(80, 96, 113, 120), 0, 1, (82, 86, 119)))
#     parts = [Grown(p, 2 * H) for p in parts]
#     # (Wally's Journey: the radomes' solid shows its far side streaked from the PC's camera, higher than the 3DS's
#     # - they stay drawn on the roof unless WJ_WI_RADOMES=1)
#     if os.environ.get("WJ_WI_RADOMES"):
#         parts.append(HeightSolid("radomes", tex, H, domes, depth=(0.0, 64.0), step=1, mirror_z=32.0,
#                                  cell=2, tol=1, band=band["domes"], lift=L, behind=other))
#     return parts, tex
# 
# 
# 
# def weather_institute():
#     """Wally's Journey (POL-36, Brennan 2026-11-15): Route 119's Weather
#     Institute (rect cells 1..11 x 26..33, 176 x 128 px). Emerald 3DS has no
#     model for it and drew it flat on the ground. Read off the drawing:
# 
#         a rounded body x 8-168, its glass ends standing on row 98, its wall
#         51 px tall (the glass from row 47), the roof back to row 5;
#         a portico x 48-128 standing out to row 119, 62 px tall (its pillar
#         tops at row 57); two domes on the roof, centred x 32 and 144.
# 
#     Every face reads the drawing projected (PlanPrism, ProjDome): the
#     model only has to stand where the drawing shows it."""
#     body_h, porch_h = 51, 62
#     body = PlanPrism("body", wj_rounded_plan(8, 168, 56, 112, 40, 14, rz_back=10), 0, body_h,
#                      (10, 30, 98))
#     porch = PlanPrism("porch", [(48, 100), (128, 100), (128, 119), (48, 119)], 0, porch_h,
#                       (50, 58, 119))
#     domes = [ProjDome("dome_w", 32, 79, 13, 7, 20, y0=body_h),
#              ProjDome("dome_e", 144, 79, 13, 7, 20, y0=body_h)]
#     return [body, porch] + domes
# 
# 
# def ferry_terminal():
#     """Wally's Journey PC (Change 13, Brennan's boxes "needs to be 3D" on Birth
#     Island's and Navel Rock's exteriors): the ferry terminal at the end of the
#     pier (rect 7 x 5 cells, 112 x 80 px; Dewford metatiles 0x352-0x377) had no
#     model and lay flat on the sea. Read off the drawing:
# 
#         the hall x 16-96, its front wall standing on row 79, 25 px tall (the
#         windows from row 54), its corrugated roof drawn back to row 8 - a
#         lean-to rising to the back (z 79 -> 40, 25 -> 32 px);
#         two steel trestles each side (x 0-16 and 96-112), their tops drawn
#         rows 16-30 and 48-62, their fronts 12 px tall standing on rows 42, 74.
# 
#     Every face the view sees reads the drawing projected; the ends and backs
#     are dressed with a strip of the hall's wall / a trestle's front."""
#     hall = SectionPrism("hall", [(79, 0), (79, 25), (40, 32), (40, 0)], 16, 96, (20, 30, 79))
#     parts = [hall]
#     for x0 in (0, 96):
#         for foot in (42, 74):
#             parts.append(PlanPrism("trestle", [(x0, foot - 14), (x0 + 16, foot - 14), (x0 + 16, foot), (x0, foot)],
#                                    0, 12, (x0 + 4, x0 + 10, foot)))
#     return parts
# 
# SPECS = [
#     {
#         # Wally's Journey PC: the ferry terminal at the end of Birth Island's /
#         # Navel Rock's pier (ferry_terminal); the pier's end above it stays drawn
#         "name": "ferry_terminal_birth",
#         "layout": "LAYOUT_BIRTH_ISLAND_EXTERIOR",
#         "rect": (12, 24, 7, 5),
#         "ground": [0x170],
#         "ground_px": True,
#         "keep": [(0, 8, 112, 80)],
#         "parts_art": flat(ferry_terminal),
#         "exact": [(0, 8, 112, 80)],
#     },
#     {
#         "name": "ferry_terminal_navel",
#         "layout": "LAYOUT_NAVEL_ROCK_EXTERIOR",
#         "rect": (7, 18, 7, 5),
#         "ground": [0x170],
#         "ground_px": True,
#         "keep": [(0, 8, 112, 80)],
#         "parts_art": flat(ferry_terminal),
#         "exact": [(0, 8, 112, 80)],
#     },
#     {
#         "name": "littleroot_house_w",
#         "layout": "LAYOUT_LITTLEROOT_TOWN",
#         "rect": (2, 4, 5, 5),
#         "ground": [GRASS],
#         "parts": lambda: littleroot_house(8),
#         "exact": HOUSE_EXACT,
#     },
#     {
#         "name": "littleroot_house_e",
#         "layout": "LAYOUT_LITTLEROOT_TOWN",
#         "rect": (13, 4, 5, 5),
#         "ground": [GRASS],
#         "parts": lambda: littleroot_house(64),
#         "exact": HOUSE_EXACT,
#     },
#     {
#         "name": "littleroot_lab",
#         "layout": "LAYOUT_LITTLEROOT_TOWN",
#         "rect": (3, 12, 7, 5),
#         "ground": [GRASS],
#         "parts": littleroot_lab,
#         "exact": LAB_EXACT,
#     },
#     {
#         # The canonical copy: Oldale paints its path into the top row.
#         "name": "pokemon_center",
#         "layout": "LAYOUT_PETALBURG_CITY",
#         "rect": (19, 13, 4, 4),
#         "match_rows": (1, 4),
#         "ground": [GRASS],
#         "parts": lambda: center_or_mart((9, 16), crown=True),
#         "exact": CROWN_EXACT,
#     },
#     {
#         # Oldale's copy has a tree's crown over its top-right corner.
#         "name": "poke_mart",
#         "layout": "LAYOUT_MAUVILLE_CITY",
#         "rect": (22, 11, 4, 4),
#         "match_rows": (1, 4),
#         "ground": [GRASS],
#         "parts": lambda: center_or_mart((12, 16)),
#         "exact": CENTER_EXACT,
#     },
#     {
#         "name": "oldale_house",
#         "layout": "LAYOUT_OLDALE_TOWN",
#         "rect": (4, 4, 4, 4),
#         "ground": [GRASS],
#         "parts": oldale_house,
#         "exact": OLDALE_HOUSE_EXACT,
#     },
#     {
#         "name": "dewford_house",
#         "layout": "LAYOUT_DEWFORD_TOWN",
#         "rect": (16, 11, 4, 4),
#         "match_rows": (1, 4),
#         "ground": [0x124],
#         "parts": lambda: dewford_house(64),
#         "exact": kit_house_exact(64),
#     },
#     {
#         "name": "dewford_hall",
#         "layout": "LAYOUT_DEWFORD_TOWN",
#         "rect": (1, 0, 5, 4),
#         "ground": [0x124],
#         "parts": lambda: dewford_house(80),
#         "exact": kit_house_exact(80),
#     },
#     {
#         # Wally's Journey PC: Lavaridge's gym had no model (it stood as a low block); the
#         # gym of Petalburg/Dewford, its bottom row porch and the town's grass.
#         "name": "lavaridge_gym_exterior",
#         "layout": "LAYOUT_LAVARIDGE_TOWN",
#         "rect": (2, 11, 6, 5),
#         "match_rows": (0, 4),
#         "ground": [GRASS],
#         "parts": gym,
#         "exact": GYM_EXACT,
#     },
#     {
#         # Wally's Journey: Emerald 3DS has no model for Lavaridge's gym (its
#         # art did not match any spec, so the gym was drawn flat). Same gym
#         # as Petalburg's: the bottom row is porch and the town's own ground.
#         "name": "lavaridge_gym_exterior",
#         "layout": "LAYOUT_LAVARIDGE_TOWN",
#         "rect": (2, 11, 6, 5),
#         "match_rows": (0, 4),
#         "ground": [GRASS],
#         "parts": gym,
#         "exact": GYM_EXACT,
#     },
#     {
#         # Wally's Journey (POL-36): the Weather Institute on Route 119, drawn
#         # flat in Emerald 3DS. Its rectangle's corner cells that are rock,
#         # trees, grass or the sign are not the model's.
#         "name": "weather_institute_exterior",
#         "layout": "LAYOUT_ROUTE119",
#         "rect": (1, 26, 11, 8),
#         "ground": [GRASS],
#         "owned": {(i, j) for i in range(11) for j in range(8)}
#                  - {(0, 0), (10, 0), (0, 6), (0, 7), (1, 7), (2, 7), (8, 7), (9, 7), (10, 7)},
#         "parts": weather_institute,
#     } if os.environ.get("WJ_OLD_WI") else {
#         # (Change 13: Emerald 3DS's own, as its spec has it - weather_institute_e3ds above)
#         "name": "weather_institute_exterior",
#         "lod": (4, 4, 2),
#         "layout": "LAYOUT_ROUTE119",
#         "rect": (1, 26, 11, 8),
#         "ground": [GRASS, 0x07C, 0x0A9, 0x091, 0x089, 0x071, 0x074, 0x07D, 0x07A, 0x003],
#         "ground_px": True,
#         "ground_rgb": [(115, 197, 164), (164, 213, 197), (156, 115, 115), (131, 90, 90),
#                        (189, 148, 139), (98, 65, 82)],
#         "keep": [(0, 0, 176, 112), (48, 112, 56, 120), (72, 112, 104, 120), (120, 112, 128, 120)],
#         "parts_art": weather_institute_e3ds,
#         "exact": [(48, 0, 176, 112), (0, 0, 48, 78), (48, 112, 56, 120), (72, 112, 104, 120),
#                   (120, 112, 128, 120)],
#     },
#     {
#         # Wally's Journey (POL-5, Brennan 2026-11-14: "Trainer hill entrance is
#         # missing the top of the door"): the doorway cut into the cliff under
#         # Route 111's Trainer Hill (cells 30..32 x 112..113): its green cap
#         # (rows 3-9) is drawn on the cliff's face cells and was lost to the
#         # relief. A frame 29 px tall standing on the row the door's cells end,
#         # 4 deep; above its foot row the cliff stays the relief's.
#         "name": "trainer_hill_door",
#         "layout": "LAYOUT_ROUTE111",
#         "relief_bare": True,
#         "rect": (30, 112, 3, 2),
#         "ground": [0x1D1],
#         "ground_px": True,
#         # the cliff face beside the door's foot (cells 30 and 32 of row 113:
#         # its rock and the posts' feet) stands as the relief stood it, a
#         # pixel behind the frame: its cells are the model's, not the relief's
#         # (both from 1 px up: a face reaching the ground read the row under the drawing - a light line
#         # along the foot)
#         "parts": lambda: [PlanPrism("face", [(0, 31.5), (48, 31.5), (48, 32), (0, 32)], 1, 16, (0, 8, 32)),
#                           PlanPrism("door", [(12, 28), (36, 28), (36, 32), (12, 32)], 1, 29, (12, 14, 32))],
#     },
#     {
#         "name": "dewford_gym_exterior",
#         "layout": "LAYOUT_DEWFORD_TOWN",
#         "rect": (5, 13, 6, 5),
#         "ground": [0x124],
#         "parts": gym,
#         "exact": GYM_EXACT,
#     },
#     {
#         "name": "briney_house",
#         "layout": "LAYOUT_ROUTE104",
#         "rect": (15, 47, 5, 4),
#         "ground": [GRASS],
#         "parts": briney_house,
#         "exact": BRINEY_HOUSE_EXACT,
#     },
#     {
#         "name": "flower_shop",
#         "layout": "LAYOUT_ROUTE104",
#         "rect": (3, 15, 6, 4),
#         # the cobbled path round it
#         "ground": [GRASS, 0x206, 0x207],
#         "parts": flower_shop,
#         "exact": FLOWER_SHOP_EXACT,
#     },
#     {
#         "name": "kit_house_4",
#         "layout": "LAYOUT_PETALBURG_CITY",
#         "rect": (9, 16, 4, 4),
#         "ground": [GRASS],
#         "parts": lambda: kit_house(64),
#         "exact": kit_house_exact(64),
#     },
#     {
#         "name": "kit_house_5",
#         "layout": "LAYOUT_PETALBURG_CITY",
#         "rect": (5, 2, 5, 4),
#         "ground": [GRASS],
#         "parts": lambda: kit_house(80),
#         "exact": kit_house_exact(80),
#     },
#     {
#         # The kit house in Slateport's purple: the same rows, its own tiles.
#         # The copy by the harbour (20, 41) is found from this one.
#         "name": "slateport_house_4",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (4, 16, 4, 4),
#         "ground": [GRASS],
#         "keep": kit_house_keep(64),
#         "patch_own": True,
#         "parts": lambda: kit_house(64),
#         "exact": kit_house_exact(64),
#     },
#     {
#         # the same house five cells wide: Route 109's Seashore House, on sand
#         "name": "slateport_house_5",
#         "layout": "LAYOUT_ROUTE109",
#         "rect": (10, 2, 5, 4),
#         "ground": [0x124],
#         "parts": lambda: kit_house(80),
#         "exact": kit_house_exact(80),
#     },
#     {
#         "name": "slateport_house_6",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (24, 41, 6, 4),
#         "ground": [0x202],
#         "keep": kit_house_keep(96),
#         "patch_own": True,
#         "parts": lambda: kit_house(96),
#         "exact": kit_house_exact(96),
#     },
#     {
#         # Slateport's awning over the way to Route 110; the market's gate is
#         # the same awning over the market's paving (found from this one).
#         # Lifted 12 so that people walk under it.
#         "name": "slateport_awning",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (16, 7, 5, 3),
#         "match_rows": (0, 2),
#         "ground": [GRASS],
#         "ground_px": True,
#         # the market's gate stands over the market's path, not on the grass
#         # round it: the path runs on under the roof, in its shade as the row
#         # of the posts draws it (the roof's back rows show the path still in
#         # the sun above it)
#         "cell_ground_at": {("LAYOUT_SLATEPORT_CITY", 8, 30): {
#             (1, 0): 0x210, (2, 0): 0x211, (3, 0): 0x212,
#             (1, 1): 0x286, (2, 1): 0x285, (3, 1): 0x287,
#             (1, 2): 0x286, (2, 2): 0x285, (3, 2): 0x287}},
#         "parts": lambda: [Awning("awning", 8, 72, top_v=1, valance_v=24, post_v=32,
#                                  foot_v=47, back=0, lift=12, repeat=(3, 11),
#                                  posts=[(8, 14), (66, 72)], shaft=(34, 43), foot=(43, 47))],
#         "exact": [(8, 3, 72, 32)],
#     },
#     {
#         "name": "fan_club",
#         # its projected shapes stand past its drawing: cut to it
#         "clip_art": True,
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         # with the row of cells under it, where the door posts' feet are
#         # drawn: as the ground's they lay flat on the paving beside the posts
#         "rect": (2, 22, 5, 6),
#         "ground": [GRASS, 0x209, 0x218, 0x219],
#         "patch_cells": [(i, 5) for i in range(5)],
#         # of that row only the posts' feet are its own: the path's edge
#         # drawn there is the map's (as the model's, nothing drew it)
#         "keep": [(0, 0, 80, 80), (29, 80, 33, 96), (47, 80, 51, 96)],
#         "parts": fan_club,
#         "exact": FAN_CLUB_EXACT,
#     },
#     {
#         "name": "museum",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (25, 7, 7, 6),
#         "ground": [GRASS],
#         # the trees' feet in its top row are not its own, nor the leaves and
#         # grass beside its roof's rounded back corners (rows 2-7)
#         "keep": [(6, 2, 106, 3), (5, 3, 107, 4), (4, 4, 108, 5), (3, 5, 109, 6), (2, 6, 110, 7),
#                  (1, 7, 111, 8), (0, 8, 112, 96)],
#         "parts": museum,
#         "exact": MUSEUM_EXACT,
#     },
#     {
#         "name": "contest_hall",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (28, 22, 6, 6),
#         "ground": [GRASS],
#         # the seawall drawn behind it is not its own
#         "keep": [(0, 9, 96, 96)],
#         "parts": contest_hall,
#         "exact": CONTEST_EXACT,
#     },
#     {
#         # The battle tent: a smooth dome and its door (battle_tent). The same
#         # drawing stands in Verdanturf and Fallarbor in their own tiles.
#         "name": "battle_tent",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (6, 6, 3),
#         # the coarse grid misses 6 pixels of its outline at 45 degrees
#         "tolerance": 6,
#         "anywhere": True,
#         # Verdanturf paints its cliff into the top row
#         "match_rows": (1, 5),
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (8, 8, 5, 5),
#         "ground": [GRASS],
#         # on its lawn: the paving in front of it is commoner round it; and
#         # every cell as the map paints it round the tent (its grass's dots)
#         "ground_fixed": {"LAYOUT_SLATEPORT_CITY": GRASS},
#         "patch_own": True,
#         "ground_px": True,
#         "parts_art": battle_tent,
#         "exact": [(0, 0, 80, 80)],
#     },
#     {
#         # Slateport's sailboat; the copies the pier hides the hull of are
#         # found from its top rows (the drawing cuts the hull there)
#         "name": "sailboat",
#         # its projected shapes stand past its drawing: cut to it
#         "clip_art": True,
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (34, 44, 3, 3),
#         "ground": [0x170],
#         # on the sea, not on the pier round it
#         "ground_fixed": True,
#         "ground_px": True,
#         "parts_art": sailboat,
#         "exact": [(0, 0, 48, 48)],
#     },
#     {
#         # the same boat with its hull behind the pier's edge
#         "name": "sailboat_cut",
#         # its projected shapes stand past its drawing: cut to it
#         "clip_art": True,
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (36, 37, 3, 2),
#         "ground": [0x170],
#         # on the sea, not on the pier round it
#         "ground_fixed": True,
#         "ground_px": True,
#         "parts_art": lambda art: sailboat(art, keel=-6),
#         "exact": [(0, 0, 48, 32)],
#     },
#     {
#         # two of them moored one behind the other, drawn 8 and 24 rows lower
#         # than the whole one; the seawall's shadow across the top is not theirs
#         "name": "sailboat_pair",
#         # its projected shapes stand past its drawing: cut to it
#         "clip_art": True,
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (33, 35, 3, 4),
#         "ground": [0x170],
#         # on the sea, not on the pier round it
#         "ground_fixed": True,
#         "ground_px": True,
#         "keep": [(0, 8, 48, 64)],
#         # the seawall's shadow on its top row stays as the map paints it
#         "patch_cells": [(0, 0), (1, 0), (2, 0)],
#         "parts_art": lambda art: sailboat(art, (8, 24)),
#         "exact": [(0, 8, 48, 64)],
#     },
#     {
#         "name": "rowboat",
#         # its projected shapes stand past its drawing: cut to it
#         "clip_art": True,
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (21, 35, 3, 2),
#         "ground": [GRASS],
#         "ground_px": True,
#         "parts_art": rowboat,
#         "exact": [(0, 0, 48, 32)],
#     },
#     {
#         # the square's stone lantern; the plot's border round it is not its own
#         "name": "slateport_lantern",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (32, 51, 2, 4),
#         "ground": [GRASS, 0x202],
#         "ground_px": True,
#         "keep": [(4, 8, 28, 15), (0, 15, 32, 64)],
#         "parts_art": lantern,
#         # true cubes, thousands of them: drawn from its own mesh, not copied
#         # into the chunk it stands in
#         "static": True,
#         # judged against its drawing moved back with it
#         "drawing": lantern_drawing,
#         "exact": [(0, 0, 32, 64 - LANTERN_BACK)],
#         # its outline is a 32-sided polygon, not the drawing's pixel stair
#         # (2 wrong, 8 missing, 16 extra), and its cap's far half takes the
#         # near half's colours, not the thick outline the GBA draws there (66
#         # wrong) - measured 2026-10-10
#         "tolerance": 92,
#         # under it: the plaza's bricks and the lawn's border in its top row
#         # (the drawing's cap stood there), its lawn in the others
#         "cell_ground": {(0, 0): 0x34C, (1, 0): 0x34C},
#     },
#     {
#         # Slateport's round bush: a low dome of leaves
#         "name": "slateport_bush",
#         # its projected shapes stand past its drawing: cut to it
#         "clip_art": True,
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (7, 10, 1, 1),
#         "ground": [GRASS],
#         # on its lawn, whatever paving is round it
#         "ground_fixed": True,
#         # and its cell as the map paints it round the bush (the grass
#         # dots its outline leaves out)
#         "patch_own": True,
#         "ground_px": True,
#         # the bush's own outline: the grass dots drawn round it (its top
#         # row, beside its crown and foot) would stand up as part of it
#         "keep": [(6, 1, 10, 2), (4, 2, 12, 3), (3, 3, 13, 4), (2, 4, 14, 6), (1, 6, 14, 10),
#                  (2, 10, 14, 12), (3, 12, 13, 14), (5, 14, 11, 15)],
#         # a smooth dome under its drawing: the height field cut column by
#         # column left fins on its flanks and stood in steps
#         "parts": lambda: [ProjDome("bush", 7.5, 8.6, 7.6, 7.0, 8.0)],
#         "exact": [(0, 0, 16, 16)],
#     },
#     {
#         # the harbour's bollard: a white cap on a short post, its shadow a
#         # disc on the paving
#         "name": "slateport_bollard",
#         # its projected shapes stand past its drawing: cut to it
#         "clip_art": True,
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (33, 34, 1, 1),
#         "ground": [0x202],
#         # on the pier, not on the sea beside it
#         "ground_fixed": True,
#         "ground_px": True,
#         # its plan half as deep as wide, as the drawing's rings are (round,
#         # it stood past the drawing's top and was cut flat behind)
#         # turned smooth (ProjLathe): a height field cut column by column had
#         # left a fin on its flank
#         "parts": lambda: [ProjLathe("bollard", 8, 11.5, BOLLARD, squash=0.5, seg=10)],
#         "exact": [(0, 0, 16, 16)],
#     },
#     {
#         # Route 109's beach parasols (red, blue and green: found by their own
#         # pixels from this one when the drawing matches)
#         "name": "parasol",
#         "layout": "LAYOUT_ROUTE109",
#         "rect": (9, 6, 2, 3),
#         "ground": [0x124],
#         "ground_px": True,
#         "ground_rgb": PARASOL_SHADOW,
#         "parts_art": parasol,
#         "exact": [(0, 0, 32, 48)],
#     },
#     {
#         "name": "parasol_blue",
#         "layout": "LAYOUT_ROUTE109",
#         "rect": (18, 4, 2, 3),
#         "ground": [0x124],
#         "ground_px": True,
#         "ground_rgb": PARASOL_SHADOW,
#         "parts_art": parasol,
#         "exact": [(0, 0, 32, 48)],
#     },
#     {
#         "name": "parasol_green",
#         "layout": "LAYOUT_ROUTE109",
#         "rect": (13, 14, 2, 3),
#         "ground": [0x124],
#         "ground_px": True,
#         "ground_rgb": PARASOL_SHADOW,
#         "parts_art": parasol,
#         "exact": [(0, 0, 32, 48)],
#     },
#     {
#         # a sun lounger (art 16x48, v 9-37): a frame on legs, its back
#         # raised to the north
#         "name": "sun_lounger",
#         "layout": "LAYOUT_ROUTE109",
#         "rect": (17, 8, 1, 3),
#         "ground": [0x124],
#         "ground_px": True,
#         "parts_art": sun_lounger,
#         "exact": [(0, 0, 16, 48)],
#     },
#     {
#         # an air mattress (art 16x48, v 9-36), flat on the sand
#         "name": "beach_mat",
#         "layout": "LAYOUT_ROUTE109",
#         "rect": (9, 9, 1, 3),
#         "ground": [0x124],
#         "ground_px": True,
#         "parts_art": beach_mat,
#         "exact": [(0, 0, 16, 48)],
#         # the pillow's square top corners (row 9), which the drawing rounds
#         "tolerance": 5,
#     },
#     {
#         # the Abandoned Ship; the rock beside its bow is the sea's (a prop)
#         "name": "abandoned_ship",
#         "layout": "LAYOUT_ROUTE108",
#         "rect": (27, 3, 6, 4),
#         "ground": [0x19E, 0x194, 0x1BE, 0x1BD, 0x1A3, 0x1A4, 0x170],
#         "ground_px": True,
#         # the shallows (0x19E) under it, and its bottom row as the map paints
#         # it: the shallows' edge on the deep sea
#         "patch_cells": [(i, 3) for i in range(6)],
#         "keep": [(0, 0, 80, 64), (80, 19, 96, 64)],
#         "parts_art": abandoned_ship,
#         "exact": [(0, 0, 96, 64)],
#     },
#     {
#         "name": "trick_house",
#         "layout": "LAYOUT_ROUTE110",
#         "rect": (9, 61, 5, 6),
#         "ground": [GRASS, 0x171, 0x179, 0x190],
#         # the pond's water under its back; west of its walls, two columns of
#         # the lawn drawn in its own cells
#         "cell_ground": {(0, 4): GRASS, (0, 5): GRASS},
#         "parts": trick_house,
#         "exact": TRICK_EXACT,
#     },
#     {
#         # Route 110's cycling road gatehouses: a flat-roofed block, its roof
#         # in 8-row courses (rows 10-32) behind a parapet (back rows 0-10,
#         # front 32-40), the yellow facade below with its two doors
#         "name": "cycling_gate",
#         "layout": "LAYOUT_ROUTE110",
#         "rect": (14, 12, 6, 5),
#         "ground": [GRASS, 0x149],
#         # the southern gate's east column, one pixel of the sea beside it
#         # (the ground under it is the lawn round it)
#         "cell_ground_at": {("LAYOUT_ROUTE110", 15, 84): {(5, 1): 0x170}},
#         # drawn over columns 1-94 (95: its shadow)
#         "parts": lambda: flat_block(96, 80, ((10, 32), (10, 18), (0, 10)), (32, 40), 40, x0=1, x1=95),
#         "exact": [(1, 10, 95, 80)],
#     },
#     {
#         "name": "pink_house_4",
#         "layout": "LAYOUT_MAUVILLE_CITY",
#         "rect": (18, 11, 4, 4),
#         "ground": [GRASS, 0x004],
#         "parts": lambda: pink_house(64),
#         "exact": pink_house_exact(64),
#     },
#     {
#         # Route 118's house by the sea: the same, plain wall where the door is
#         "name": "pink_house_4w",
#         "layout": "LAYOUT_ROUTE118",
#         "rect": (0, 14, 4, 4),
#         "ground": [GRASS, 0x004],
#         "parts": lambda: pink_house(64),
#         "exact": pink_house_exact(64),
#     },
#     {
#         "name": "pink_house_5",
#         "layout": "LAYOUT_MAUVILLE_CITY",
#         "rect": (34, 2, 5, 4),
#         "ground": [GRASS, 0x004],
#         "parts": lambda: pink_house(80),
#         "exact": pink_house_exact(80),
#     },
#     {
#         # Rydel's cycles: the same house, its facade with a shop window
#         "name": "pink_house_5b",
#         "layout": "LAYOUT_MAUVILLE_CITY",
#         "rect": (31, 11, 5, 4),
#         "ground": [GRASS, 0x004],
#         "parts": lambda: pink_house(80, x0=2),
#         "exact": pink_house_exact(80),
#     },
#     {
#         # the cycling road's gatehouse four cells wide, one door
#         "name": "cycling_gate_4",
#         "layout": "LAYOUT_MAUVILLE_CITY",
#         "rect": (36, 11, 4, 5),
#         "ground": [GRASS, 0x00E],
#         "parts": lambda: flat_block(64, 80, ((10, 32), (10, 18), (0, 10)), (32, 40), 40, x0=1, x1=63),
#         "exact": [(1, 10, 63, 80)],
#     },
#     {
#         # the flowers in its bottom row are the town's
#         "name": "game_corner",
#         "layout": "LAYOUT_MAUVILLE_CITY",
#         "rect": (5, 10, 7, 5),
#         "ground": [GRASS, 0x004],
#         "keep": [(0, 0, 112, 64)],
#         "parts_art": game_corner,
#         # its front corners are drawn rounded off at the top
#         "exact": [(8, 3, 104, 9), (0, 9, 112, 64)],
#     },
#     {
#         # Rydel's parked bicycles, two to a three-cell stand, drawn side on:
#         # a card standing at their wheels' foot, like a potted plant (the
#         # wheels keep their holes)
#         "name": "parked_bikes",
#         "layout": "LAYOUT_MAUVILLE_CITY",
#         "rect": (26, 3, 3, 1),
#         "ground": [GRASS, 0x004],
#         "ground_px": True,
#         "parts_art": lambda art: [Card("bikes", art, 15)],
#         "exact": [(0, 0, 48, 16)],
#     },
#     {
#         "name": "verdanturf_house_4",
#         "layout": "LAYOUT_VERDANTURF_TOWN",
#         "rect": (0, 11, 4, 4),
#         "ground": [GRASS, 0x204, 0x205],
#         "parts": lambda: verdanturf_house(64),
#         "exact": verdanturf_house_exact(64),
#     },
#     {
#         "name": "verdanturf_house_5",
#         "layout": "LAYOUT_VERDANTURF_TOWN",
#         "rect": (8, 11, 5, 4),
#         "ground": [GRASS, 0x204, 0x205],
#         "parts": lambda: verdanturf_house(80),
#         "exact": verdanturf_house_exact(80),
#     },
#     {
#         "name": "battle_tent_verdanturf",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (6, 6, 3),
#         # the coarse grid misses 6 pixels of its outline at 45 degrees
#         "tolerance": 6,
#         "layout": "LAYOUT_VERDANTURF_TOWN",
#         # its top row is the foot of the cliff behind it, the dome's top
#         # drawn over it: the relief's, drawn less the dome (bare_quarters)
#         "relief_bare": True,
#         "rect": (1, 3, 5, 5),
#         "ground": [GRASS],
#         "ground_px": True,
#         "parts_art": battle_tent_elsewhere,
#         "exact": [(0, 0, 80, 80)],
#     },
#     {
#         # the flower box by Verdanturf's west edge (flower_box)
#         "name": "verdanturf_flower_box",
#         "layout": "LAYOUT_VERDANTURF_TOWN",
#         "rect": (0, 15, 1, 2),
#         "ground": [GRASS, 0x204, 0x205],
#         "ground_px": True,
#         "parts_art": flower_box,
#         "exact": [(0, 0, 16, 32)],
#     },
#     {
#         "name": "fallarbor_house_4",
#         "layout": "LAYOUT_FALLARBOR_TOWN",
#         "rect": (0, 3, 4, 4),
#         "ground": [0x279, 0x269],
#         "parts": lambda: fallarbor_house(64),
#         "exact": fallarbor_house_exact(64),
#     },
#     {
#         "name": "fallarbor_cozmo_house",
#         "layout": "LAYOUT_FALLARBOR_TOWN",
#         "rect": (5, 13, 4, 5),
#         "ground": [0x279],
#         "parts_art": cozmo_house,
#         # the real depth raises the roof behind the antenna (behind: True)
#         "exact": [(3, 55, 62, 78), (10, 29, 54, 55), (32, 2, 57, 18, True)],
#     },
#     # WJTEST: sand_bath dropped (Wally's Journey PC: smeared domes, placed from vanilla's bathers)
#     {
#         # Route 113's glass workshop: Fallarbor's house with a roof of glass
#         # (the trees' crowns overlap its top row)
#         "name": "glass_workshop",
#         "layout": "LAYOUT_ROUTE113",
#         "rect": (32, 2, 4, 4),
#         "ground": [0x218, 0x26D, 0x26E, 0x20C, 0x20D],
#         "parts": lambda: fallarbor_house(64),
#         "exact": fallarbor_house_exact(64),
#     },
#     {
#         # Route 114's Fossil Maniac's house: Fallarbor's, its ridge drawn
#         # against the brick cliff behind it
#         "name": "fossil_maniac_house",
#         "layout": "LAYOUT_ROUTE114",
#         "rect": (28, 2, 4, 4),
#         "ground": [0x279, 0x269],
#         "parts": lambda: fallarbor_house(64),
#         "exact": fallarbor_house_exact(64),
#     },
#     {
#         # Route 111's Mirage Tower (art 48 x 96): three round stone tiers,
#         # each set back on the one below - the base (r 24, rows 72-96), the
#         # middle (r 22, rows 26-70) and the top with its rounded crown (r 18,
#         # rows 0-44) - its door in the base
#         "name": "mirage_tower",
#         "layout": "LAYOUT_ROUTE111",
#         "rect": (18, 53, 3, 6),
#         "ground": [0x251, 0x259, 0x121, 0x25A],
#         "parts_art": flat(lambda: [PlanPrism("base", rounded_plan(24, 80, 25.0, 16.6, p=3.5, n=40), 0, 24, (2, 8, 96)),
#                           PlanPrism("mid", rounded_plan(24, 80, 23.6, 14.4, p=2.0, n=40), 24, 47, (2, 8, 72)),
#                           PlanPrism("top", rounded_plan(24, 80, 18.4, 11.0, p=2.0, n=40), 47, 72, (8, 14, 49),
#                                     shrink=1.0),
#                           ] + [PlanPrism("crown", rounded_plan(24, 80, 18.4 * k, 11.0 * k, p=2.0, n=40), y, y + 2,
#                                          (8, 14, 49))
#                                for y, k in zip(range(72, 86, 2), (0.97, 0.91, 0.84, 0.76, 0.68, 0.61, 0.55))] + [
#                           PlanPyramid("tip", rounded_plan(24, 80, 10.1, 6.05, p=2.0, n=24), 86, (24, 92, 80))]),
#         "exact": [(0, 0, 48, 96)],
#     },
#     {
#         # Route 112's cable car station (80 x 80): a block 34 high, its flat
#         # roof drawn rows 0-46 (z 34-80), its east end a slope falling 24 to
#         # the east - the drawing's diagonal edges at the top right and along
#         # the facade's right end
#         "name": "cable_car_station",
#         "layout": "LAYOUT_ROUTE112",
#         "rect": (27, 23, 5, 5),
#         "ground": [0x271, 0x210, 0x218, 0x21A],
#         "parts_art": flat(lambda: [PlatePrism("station", [(0, 0), (0, 34), (56, 34), (80.5, 9.5), (80.5, 0)], 34, 80, (2, 10, 80))]),
#         "exact": [(0, 0, 80, 80)],
#     },
#     {
#         # Mt Chimney's cable car station: Route 112's drawn the other way
#         # round (96 x 80), its slope falling 31 to the west
#         "name": "cable_car_station_top",
#         "layout": "LAYOUT_MT_CHIMNEY",
#         "rect": (14, 32, 6, 5),
#         "ground": [0x271],
#         "parts_art": flat(lambda: [PlatePrism("station", [(96, 0), (96, 34), (40, 34), (8.5, 2.5), (8.5, 0)], 34, 80, (86, 94, 80))]),
#         "exact": [(0, 0, 96, 80)],
#     },
#     {
#         # the Winstrates' house on Route 111: the flat-roofed block five wide
#         "name": "cycling_gate_5",
#         "layout": "LAYOUT_ROUTE111",
#         "rect": (11, 109, 5, 5),
#         "ground": [GRASS, 0x149],
#         "parts": lambda: flat_block(80, 80, ((10, 32), (10, 18), (0, 10)), (32, 40), 40, x0=1, x1=79),
#         "exact": [(1, 10, 79, 80)],
#     },
#     {
#         # Route 111's Trainer Hill entrance, on the plateau (80 x 96; below
#         # row 82 the cliff's own drawing): a block 36 high, its flat roof
#         # drawn rows 0-46 with a hexagonal lantern in its middle
#         "name": "trainer_hill_entrance",
#         "layout": "LAYOUT_ROUTE111",
#         "rect": (29, 106, 5, 6),
#         "ground": [0x070, 0x073, 0x071, 0x07B, 0x075, 0x089],
#         "keep": [(0, 0, 80, 82)],
#         "parts_art": flat(lambda: [PlanPrism("hill", [(0, 36), (80, 36), (80, 82), (0, 82)], 0, 36, (2, 10, 82)),
#                           PlanPyramid("lantern", [(57, 56), (48.5, 66), (31.5, 66), (23, 56), (31.5, 46),
#                                                   (48.5, 46)], 36, (40, 48, 56))]),
#         "exact": [(0, 0, 80, 82)],
#     },
#     {
#         "name": "lilycove_house_4",
#         "layout": "LAYOUT_LILYCOVE_CITY",
#         "rect": (35, 3, 4, 4),
#         "ground": [GRASS, 0x1D4, 0x1D5, 0x1DC, 0x1DD, 0x1E4, 0x1E5, 0x1E6, 0x1E7],
#         # the houses below the cliff paint the cliff's foot into the roof's
#         # top rows, the fenced ones the fence's ends into the eave's: the
#         # facade and the eave say which house it is
#         "match_rows": (2, 4),
#         "parts": lambda: lilycove_house(64),
#         "exact": lilycove_house_exact(64),
#     },
#     {
#         "name": "lilycove_house_5",
#         "layout": "LAYOUT_LILYCOVE_CITY",
#         "rect": (37, 11, 5, 4),
#         "ground": [GRASS, 0x004],
#         "match_rows": (2, 4),
#         "parts": lambda: lilycove_house(80),
#         "exact": lilycove_house_exact(80),
#     },
#     {
#         # Lilycove's department store (144 x 112): drawn as its tall front
#         # alone, the roof above the map's edge - a block 112 high and 64
#         # deep, its flat roof standing above the map's top (open_top)
#         "name": "department_store",
#         "layout": "LAYOUT_LILYCOVE_CITY",
#         "rect": (23, 0, 9, 7),
#         "ground": [GRASS, 0x233, 0x22B],
#         "parts_art": flat(lambda: [PlanPrism("store", [(0, 48), (144, 48), (144, 112), (0, 112)], 0, 112, (2, 10, 112),
#                                     top=Tile(4, 4, 20, 20))]),
#         "exact": [(0, 0, 144, 112)],
#     },
#     {
#         # Lilycove's museum (160 x 96): a long block 44 high, its flat roof
#         # drawn rows 16-52, and its middle (x 40-120) a storey higher, 68,
#         # its windowed front standing on the lower block's front edge
#         "name": "lilycove_museum",
#         "layout": "LAYOUT_LILYCOVE_CITY",
#         "rect": (7, 1, 10, 6),
#         "ground": [GRASS, 0x002, 0x208, 0x207, 0x004],
#         "parts_art": flat(lambda: [PlanPrism("museum", [(0, 52), (160, 52), (160, 96), (0, 96)], 0, 44, (2, 10, 96)),
#                           PlanPrism("museum_hall", [(40, 60), (120, 60), (120, 94), (40, 94)], 0, 68, (42, 50, 94))]),
#         "exact": [(0, 0, 160, 96)],
#     },
#     {
#         # Lilycove's contest hall (112 x 112): a block 30 high on a plan with
#         # its four corners cut off 8, its studded flat roof drawn rows 8-82
#         "name": "lilycove_contest_hall",
#         "layout": "LAYOUT_LILYCOVE_CITY",
#         "rect": (20, 18, 7, 7),
#         "ground": [GRASS, 0x233, 0x22B, 0x23B],
#         "ground_px": True,
#         "parts_art": flat(lambda: [PlanPrism("hall", [(8, 38), (104, 38), (112, 46), (112, 104), (104, 112), (8, 112),
#                                                 (0, 104), (0, 46)], 0, 30, (16, 40, 112))]),
#         "exact": [(0, 0, 112, 112)],
#     },
#     {
#         # Lilycove's harbour (112 x 96): a white block 34 high under a
#         # corrugated roof of low pitch - its red eave rows 54-62 standing 2
#         # out, the slope drawn rows 1-54 up to the ridge over z 56 (the back
#         # half hidden behind it)
#         "name": "lilycove_harbor",
#         "layout": "LAYOUT_LILYCOVE_CITY",
#         "rect": (9, 27, 7, 6),
#         "ground": [GRASS, 0x233, 0x22B, 0x23B],
#         "parts_art": flat(lambda: [SectionPrism("harbor", [(96, 0), (96, 34), (98, 36), (98, 44), (56, 55), (14, 44),
#                                                 (14, 36), (16, 34), (16, 0)], 0, 112, (2, 10, 96))]),
#         "exact": [(0, 0, 112, 96)],
#     },
#     {
#         "name": "safari_gate",
#         "layout": "LAYOUT_ROUTE121",
#         "rect": (35, 0, 5, 6),
#         "ground": [GRASS, 0x004],
#         "parts": safari_gate,
#         "exact": [(0, 0, 80, 96)],
#     },
#     {
#         "name": "safari_south_wing",
#         "layout": "LAYOUT_SAFARI_ZONE_SOUTH",
#         "rect": (30, 29, 10, 5),
#         "ground": [GRASS, 0x004],
#         "parts": safari_south,
#         "exact": [(0, 7, 160, 80)],
#     },
#     {
#         # its first column only down to the long wing's foot: the trees
#         # below are the wood's
#         "name": "safari_southeast_wing",
#         "layout": "LAYOUT_SAFARI_ZONE_SOUTHEAST",
#         "rect": (0, 29, 6, 11),
#         "owned": {(0, j) for j in range(5)} | {(i, j) for i in range(1, 6) for j in range(11)},
#         "ground": [GRASS, 0x004],
#         "parts": safari_southeast,
#         "exact": [(0, 7, 16, 80), (16, 7, 96, 176)],
#     },
#     {
#         "name": "lilycove_motel",
#         "layout": "LAYOUT_LILYCOVE_CITY",
#         "rect": (36, 20, 6, 5),
#         "ground": [GRASS, 0x004, 0x233],
#         "parts": lilycove_motel,
#         "exact": [(3, 56, 93, 80), (22, 50, 74, 56), (22, 40, 72, 50), (26, 16, 58, 40)],
#     },
#     {
#         # Mossdeep's red-roofed house (64 x 64): a block 22 high (its facade
#         # rows 40-62) under a hipped roof drawn rows 0-37
#         "name": "mossdeep_house",
#         "layout": "LAYOUT_MOSSDEEP_CITY",
#         "rect": (18, 7, 4, 4),
#         "ground": [GRASS, 0x004, 0x002],
#         "parts": lambda: mossdeep_house_parts(64),
#         "exact": [(4, 38, 60, 62), (12, 8, 52, 33)],
#     },
#     {
#         # the same house without the reference's chimney, its roof's top
#         # corners drawn over the sea, a cliff or grass (rows 1-3 must match)
#         "name": "mossdeep_house_b",
#         "layout": "LAYOUT_MOSSDEEP_CITY",
#         "rect": (27, 6, 4, 4),
#         "ground": [GRASS, 0x004, 0x002],
#         "match_rows": (1, 4),
#         "parts": lambda: mossdeep_house_parts(64),
#         "exact": [(4, 38, 60, 62), (12, 8, 52, 33)],
#     },
#     {
#         # Mossdeep's wide house (80 x 80), built as Oldale's: a hipped roof
#         # railed in white (ridge rows 8-20, slope 20-48, fascia 48-53) over
#         # the facade down to row 79, its sides the vine-grown stone
#         "name": "mossdeep_house_wide",
#         "layout": "LAYOUT_MOSSDEEP_CITY",
#         "rect": (35, 20, 5, 5),
#         "ground": [GRASS, 0x004, 0x120, 0x121, 0x129],
#         "ground_px": True,
#         "parts": lambda: pitched_house(80, (8, 14), (14, 21), (21, 48), (22, 38), (48, 53), 79,
#                                        (22, 38), (22, 38), (1, 7)),
#         "exact": [(4, 53, 76, 78), (16, 21, 64, 48)],
#     },
#     {
#         # Pacifidlog's round hut on its raft (48 x 64): a round wall 22 high
#         # (rows 41-63), a conical thatch over it (its eave r 25) and the
#         # finial on its top (rows 0-14); round things drawn as the GBA draws
#         # them, their plan about half as deep as wide. The raft's planks
#         # round it are the ground
#         "name": "pacifidlog_hut",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (4, 4, 2),
#         "layout": "LAYOUT_PACIFIDLOG_TOWN",
#         "rect": (1, 9, 3, 4),
#         "ground": [0x221, 0x170],
#         "ground_px": True,
#         "keep": [(0, 0, 48, 35), (2, 35, 46, 37), (3, 37, 45, 64)],
#         "parts_art": pacifidlog_hut,
#         # every cell: the raft's planks and the sea round the hut as the
#         # map paints them, whatever ground the placement takes
#         "patch_cells": [(i, j) for j in range(4) for i in range(3)],
#         "exact": [(0, 0, 48, 64)],
#     },
#     {
#         # Sootopolis's spire house (48 x 80): an octagonal white base 22 high
#         # (its front rows 56-78, its flat top rows 18-56: z 40-78, the
#         # corners cut 8) under an eight-sided pyramid of dark stone rising
#         # 29 from it (its apex row 8)
#         "name": "sootopolis_spire_house",
#         "layout": "LAYOUT_SOOTOPOLIS_CITY",
#         "relief_bare": True,
#         "rect": (22, 1, 3, 5),
#         "ground": [0x2D9, 0x2E1, 0x2E2, 0x2D3, 0x2DA],
#         "ground_px": True,
#         "parts_art": sootopolis_spire,
#         "patch_cells": [(i, j) for j in range(5) for i in range(3)],
#         "exact": [(0, 0, 48, 80)],
#     },
#     {
#         # Sootopolis's flat-roofed white house (48 x 64): a block 30 high
#         # under a flat roof with its skylight
#         "name": "sootopolis_house",
#         "layout": "LAYOUT_SOOTOPOLIS_CITY",
#         "relief_bare": True,
#         "rect": (2, 6, 3, 4),
#         "ground": [0x2D9, 0x2E1, 0x2E2, 0x2D3, 0x2DA],
#         "ground_px": True,
#         "parts_art": sootopolis_flat_house,
#         "patch_cells": [(i, j) for j in range(4) for i in range(3)],
#         "exact": [(0, 0, 48, 64)],
#     },
#     {
#         # the same with a window where the other has its door
#         "name": "sootopolis_house_window",
#         "layout": "LAYOUT_SOOTOPOLIS_CITY",
#         "relief_bare": True,
#         "rect": (30, 1, 3, 4),
#         "ground": [0x2D9, 0x2E1, 0x2E2, 0x2D3, 0x2DA],
#         "ground_px": True,
#         "parts_art": sootopolis_flat_house,
#         "patch_cells": [(i, j) for j in range(4) for i in range(3)],
#         "exact": [(0, 0, 48, 64)],
#     },
#     {
#         # Sootopolis's flat-roofed house with a gate (48 x 64): its porch
#         # stands out of the front in two steps (sootopolis_flat_house)
#         "name": "sootopolis_gate_house",
#         "layout": "LAYOUT_SOOTOPOLIS_CITY",
#         "relief_bare": True,
#         "rect": (47, 22, 3, 4),
#         "ground": [0x2D9, 0x2E1, 0x2E2, 0x2D3, 0x2DA],
#         "ground_px": True,
#         "parts_art": sootopolis_gate_house,
#         "patch_cells": [(i, j) for j in range(4) for i in range(3)],
#         "exact": [(0, 0, 48, 64)],
#     },
#     {
#         # the spire house with its door (the diamond) for a window
#         "name": "sootopolis_spire_house_door",
#         "layout": "LAYOUT_SOOTOPOLIS_CITY",
#         "relief_bare": True,
#         "rect": (53, 15, 3, 5),
#         "ground": [0x2D9, 0x2E1, 0x2E2, 0x2D3, 0x2DA],
#         "ground_px": True,
#         "parts_art": sootopolis_spire,
#         "patch_cells": [(i, j) for j in range(5) for i in range(3)],
#         "exact": [(0, 0, 48, 80)],
#     },
#     {
#         # the spire house whose gate stands back between two dark pillars
#         "name": "sootopolis_spire_house_gate",
#         "layout": "LAYOUT_SOOTOPOLIS_CITY",
#         "relief_bare": True,
#         "rect": (43, 13, 3, 5),
#         "ground": [0x2D9, 0x2E1, 0x2E2, 0x2D3, 0x2DA],
#         "ground_px": True,
#         "parts_art": sootopolis_spire_gate,
#         "patch_cells": [(i, j) for j in range(5) for i in range(3)],
#         "exact": [(0, 0, 48, 80)],
#     },
#     {
#         # the stone posts before the Cave of Origin (sootopolis_posts), a
#         # pair of cells drawn alike either side of the path to it
#         "name": "sootopolis_posts",
#         "layout": "LAYOUT_SOOTOPOLIS_CITY",
#         "rect": (30, 19, 1, 2),
#         "ground": CAVE_ORIGIN_GROUND,
#         "ground_px": True,
#         "parts_art": sootopolis_posts,
#         "exact": [(0, 0, 16, 32)],
#     },
# ] + [
#     {
#         # the Cave of Origin's doorway (cave_origin), in the city and in the
#         # city of the legends' battle: it owns the plaza's cells only, the
#         # cliff's stay the relief's
#         "name": "cave_origin" + suffix,
#         "layout": layout,
#         "rect": CAVE_ORIGIN[1:],
#         "owned": {(i, j) for j in (2, 3) for i in range(5)},
#         "ground": CAVE_ORIGIN_GROUND,
#         "ground_px": True,
#         "parts_art": cave_origin,
#         "patch_cells": [(i, j) for j in (2, 3) for i in range(5)],
#         "exact": [(0, 0, 80, 64)],
#     } for (layout, suffix) in (("LAYOUT_SOOTOPOLIS_CITY", ""),
#                                ("LAYOUT_SOOTOPOLIS_CITY_LEGENDS_BATTLE", "_legends"))
# ] + [
#     {
#         # Ever Grande's Pokemon League: see pokemon_league()
#         "name": "pokemon_league",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (6, 6, 3),
#         "layout": "LAYOUT_EVER_GRANDE_CITY",
#         "rect": (13, 0, 11, 8),
#         "ground": [0x001, 0x222, 0x221, 0x270, 0x271, 0x272],
#         "ground_px": True,
#         "parts_art": pokemon_league,
#         "exact": [(0, 0, 176, 128)],
#     },
#     {
#         # Ever Grande's round bushes along the paths (the League's own four
#         # are in its model): a low dome of leaves, on grass and on shade
#         "name": "ever_grande_bush",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (6, 6, 3),
#         "layout": "LAYOUT_EVER_GRANDE_CITY",
#         "rect": (14, 8, 1, 1),
#         "ground": [0x001, 0x222, 0x221],
#         "ground_px": True,
#         "owned": {(0, 0)},
#         "repeat_at": [(14, 8), (15, 8), (14, 9), (15, 9), (14, 10), (15, 10), (21, 10), (22, 10),
#                       (23, 24), (29, 24), (23, 25), (24, 25), (28, 25), (29, 25)],
#         "parts_art": small_round("bush", Volume().dome(8, 9, 8, 6.5, 8.5)),
#         "exact": [(0, 0, 16, 16)],
#     },
#     {
#         "name": "ever_grande_bush_shade",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (6, 6, 3),
#         "layout": "LAYOUT_EVER_GRANDE_CITY",
#         "rect": (21, 8, 1, 1),
#         "ground": [0x221, 0x222, 0x001],
#         "ground_px": True,
#         "owned": {(0, 0)},
#         "repeat_at": [(21, 8), (22, 8), (21, 9), (22, 9)],
#         "parts_art": small_round("bush", Volume().dome(8, 9, 8, 6.5, 8.5)),
#         "exact": [(0, 0, 16, 16)],
#     },
#     {
#         # the Battle Frontier's Battle Dome: see battle_dome()
#         "name": "battle_dome",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (8, 8, 3),
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (13, 4, 13, 14),
#         "ground": [0x001, 0x268, 0x269, 0x26A, 0x26B, 0x270, 0x271, 0x272, 0x273, 0x003],
#         "ground_px": True,
#         "keep": DOME_KEEP,
#         "parts_art": battle_dome,
#         # the shell shows through the gaps of the glass base, as the dome behind it
#         "exact": [(0, 0, 208, 160), (0, 160, 208, 224, True)],
#     },
#     {
#         # the Battle Frontier's Battle Factory: see battle_factory()
#         "name": "battle_factory",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (4, 30, 15, 9),
#         "ground": [0x189, 0x170, 0x172, 0x19A, 0x198, 0x180, 0x181, 0x05E],
#         "ground_px": True,
#         # its platform, which its front row shows, not the sea of its back
#         # corners (more of its cells, but behind it)
#         "ground_fixed": {"LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST": 0x05E},
#         "keep": [(0, 4, 232, 144), (88, 0, 152, 4), (232, 44, 240, 144)],
#         "parts_art": flat(battle_factory),
#         "exact": [(0, 0, 240, 144)],
#     },
#     {
#         # the Battle Frontier's small houses (48 x 64): a rounded block 36
#         # high (its front z 62, its flat orange roof rows 0-26, the red band
#         # and the walls its front), its plan a superellipse
#         "name": "frontier_house",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (43, 2, 3, 4),
#         "ground": [0x001, 0x170, 0x005, 0x0E0, 0x002, 0x007, 0x101],
#         "ground_px": True,
#         # drawn alike in the East's own tiles (its houses by the Tower, the
#         # Pyramid and the walk to the Palace)
#         "anywhere": True,
#         "parts_art": flat(lambda: [PlanPrism("house", rounded_plan(24, 49.5, 24.6, 14.2, p=10.0), 0, 36, (10, 18, 63))]),
#         "exact": [(0, 0, 48, 64)],
#     },
#     {
#         # the glass-fronted one (rows 1-3 must match: a cliff's foot shows
#         # above its roof at 4,17)
#         "name": "frontier_house_glass",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (52, 41, 3, 4),
#         "ground": [0x001, 0x170, 0x005, 0x0E0, 0x002, 0x007, 0x101],
#         "ground_px": True,
#         # drawn alike in the East's own tiles (its houses by the Tower, the
#         # Pyramid and the walk to the Palace)
#         "anywhere": True,
#         "match_rows": (1, 4),
#         "parts_art": flat(lambda: [PlanPrism("house", rounded_plan(24, 49.5, 24.6, 14.2, p=10.0), 0, 36, (20, 28, 63))]),
#         "exact": [(0, 0, 48, 64)],
#     },
#     {
#         "name": "frontier_house_long",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (44, 41, 6, 4),
#         "ground": [0x001, 0x170, 0x005, 0x0E0, 0x002, 0x007, 0x101],
#         "ground_px": True,
#         # drawn alike in the East's own tiles (its houses by the Tower, the
#         # Pyramid and the walk to the Palace)
#         "anywhere": True,
#         "parts_art": flat(lambda: [PlanPrism("house", rounded_plan(48, 49.5, 48.6, 14.2, p=14.0, n=48), 0, 36,
#                                     (10, 18, 63))]),
#         "exact": [(0, 0, 96, 64)],
#     },
#     {
#         # the Battle Frontier's halls (frontier_hall): the one by the Tower's
#         # stairs, its door in the middle
#         "name": "frontier_hall",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (7, 24, 7, 5),
#         "ground": [0x001, 0x079, 0x0C7, 0x016, 0x3B6],
#         "ground_px": True,
#         # the cliff behind it, either side of its crown, is the relief's
#         "owned": {(i, j) for j in range(1, 5) for i in range(7)} | {(2, 0), (3, 0), (4, 0)},
#         "keep": HALL_KEEP,
#         "parts_art": frontier_hall,
#         "exact": [(0, 0, 112, 80)],
#     },
#     {
#         # the one below the Pyramid's cliff, a porch on two posts before its
#         # door
#         "name": "frontier_hall_porch",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (32, 8, 7, 5),
#         "ground": [0x0C6, 0x0A9, 0x00F, 0x001],
#         "ground_px": True,
#         "owned": {(i, j) for j in range(1, 5) for i in range(7)} | {(2, 0), (3, 0), (4, 0)},
#         "keep": HALL_KEEP,
#         "parts_art": lambda art: frontier_hall(art, vault=HALL_VAULT_PORCH),
#         "exact": [(0, 0, 112, 80)],
#     },
#     {
#         # the gate the boat brings you to, the walk through its middle
#         "name": "frontier_hall_gate",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (23, 61, 7, 5),
#         "ground": [0x05E, 0x05D, 0x055, 0x170],
#         "ground_px": True,
#         "owned": {(i, j) for j in range(1, 5) for i in range(7)} | {(2, 0), (3, 0), (4, 0)},
#         "keep": HALL_KEEP[:1] + [(0, 16, 112, 56), (0, 56, 40, 80), (72, 56, 112, 80)],
#         "parts_art": lambda art: frontier_hall(art, gate=True),
#         "exact": [(0, 0, 112, 80)],
#     },
#     {
#         # the Battle Frontier's flowerbeds on the plazas: a bed raised in an
#         # orange stone rim, its front 6 rows (the red course under the rim),
#         # the flowers its top
#         "name": "frontier_planter_west",
#         "components": {
#             "secondary": "gTileset_BattleFrontierOutsideWest",
#             "tiles": {0x208, 0x209, 0x20A, 0x210, 0x211, 0x212, 0x218, 0x219, 0x21A},
#             "height": 6, "block": 4,
#         },
#         "ground": [0x05E, 0x05D, 0x05F],
#     },
#     {
#         "name": "frontier_planter_east",
#         "components": {
#             "secondary": "gTileset_BattleFrontierOutsideEast",
#             "tiles": {0x2C8, 0x2CB, 0x2F7, 0x2D0, 0x2CC, 0x2FF, 0x2C9, 0x2CD, 0x307},
#             "height": 6, "block": 4,
#         },
#         "ground": [0x05E, 0x101, 0x109],
#     },
#     {
#         # the arches over the walk from the gate to the plaza (three, drawn
#         # alike): see frontier_arch
#         "name": "frontier_arch",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (24, 46, 5, 5),
#         "ground": [0x05E, 0x05D, 0x05F],
#         "ground_px": True,
#         "parts_art": lambda art: flat(lambda: frontier_arch(art))(art),
#         # the arch's own few pixels under its band (its underside's shadow)
#         # are stood behind by its front
#         "exact": [(0, 0, 80, 80, True)],
#     },
#     {
#         # the Battle Frontier's Battle Pike: see battle_pike()
#         "name": "battle_pike",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (8, 8, 3),
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST",
#         "rect": (40, 17, 5, 13),
#         "ground": [0x001, 0x204, 0x017, 0x004, 0x003],
#         "ground_px": True,
#         "keep": [(16, 0, 80, 208), (0, 36, 16, 208)],
#         "parts_art": battle_pike,
#         "exact": [(0, 0, 80, 208)],
#     },
#     {
#         # the Battle Tower (272 x 256), its glass shaft cut by the map's top
#         # edge: two wings of brick and glass (x 3-46, 226-270) standing to
#         # z 248, the middle set back to z 232 above the lobby, a block 36
#         # high before it whose dark roof is drawn rows 196-212; the roofs
#         # above the map laid with the brickwork
#         "name": "battle_tower",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (8, 0, 17, 16),
#         "ground": [0x001, 0x201, 0x203, 0x202],
#         "ground_px": True,
#         # the doormat before the doors is the plaza's paint
#         "keep": [(0, 0, 272, 248), (0, 248, 100, 256), (172, 248, 272, 256)],
#         "patch_cells": [(i, 15) for i in range(6, 11)],
#         "parts_art": flat(lambda: [
#             PlanPrism("wing", [(0, 136), (46, 136), (46, 248), (0, 248)], 0, 320, (20, 40, 248),
#                       top=Tile(20, 0, 40, 16)),
#             PlanPrism("wing", [(226, 136), (272, 136), (272, 248), (226, 248)], 0, 320, (232, 252, 248),
#                       top=Tile(20, 0, 40, 16)),
#             PlanPrism("shaft", [(46, 136), (226, 136), (226, 232), (46, 232)], 0, 320, (60, 76, 196),
#                       top=Tile(20, 0, 40, 16)),
#             PlanPrism("lobby", [(46, 232), (226, 232), (226, 248), (46, 248)], 0, 36, (60, 76, 248))]),
#         "exact": [(0, 0, 272, 256)],
#     },
#     {
#         # the Battle Frontier's Battle Pyramid: see battle_pyramid()
#         "name": "battle_pyramid",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (51, 5, 15, 11),
#         "ground": [0x121, 0x129, 0x120, 0x128, 0x001, 0x003],
#         "ground_px": True,
#         "keep": PYRAMID_KEEP,
#         "parts_art": sand_specks(flat(battle_pyramid)),
#         "exact": [(0, 0, 240, 176)],
#     },
#     {
#         # the Battle Arena's hall (144 x 112), built as Oldale's: a hipped
#         # roof of dark boards (ridge rows 0-4, the slope 8-64 with its seams
#         # every 8 columns, the eave 64-69) reaching 8 over the deck either
#         # side; the white walls with their posts down to row 112, 8 in
#         "name": "battle_arena",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (35, 23, 9, 7),
#         "ground": [0x286, 0x285, 0x170, 0x189],
#         "ground_px": True,
#         "parts": lambda: pitched_house(144, (0, 4), (4, 8), (8, 64), (8, 16), (64, 69), 112,
#                                        (18, 26), (18, 26), (16, 32), inset=8, overhang=2, back_z=32),
#         "exact": [(17, 69, 127, 112), (17, 8, 127, 64)],
#     },
#     {
#         # the Battle Arena's gate (112 x 64): two blocks of pillars and white
#         # walls (x 0-32, 80-112) 36 high, and between them the lintel over
#         # the path, 24 up; the two-tier roof drawn rows 0-28 their tops
#         "name": "battle_arena_gate",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (36, 36, 7, 4),
#         "ground": [0x0C6, 0x001, 0x003, 0x00E, 0x1D9, 0x1D8, 0x1DA],
#         "ground_px": True,
#         "parts_art": flat(lambda: [
#             PlanPrism("gate", [(0, 36), (32, 36), (32, 64), (0, 64)], 0, 36, (10, 20, 64)),
#             PlanPrism("gate", [(80, 36), (112, 36), (112, 64), (80, 64)], 0, 36, (90, 100, 64)),
#             PlanPrism("lintel", [(32, 36), (80, 36), (80, 64), (32, 64)], 24, 36, (40, 48, 64))]),
#         "exact": [(0, 0, 112, 64)],
#     },
#     {
#         # the Battle Palace's side pavilions (48 x 96, the flowerbeds above
#         # and below them the ground's paint), built as Oldale's: a golden
#         # hipped roof (ridge rows 8-16, the slope 16-46 in courses of 8,
#         # the eave 46-48) over red walls with their columns down to row 80
#         "name": "battle_palace_wing",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (40, 50, 3, 6),
#         "ground": [0x004, 0x017, 0x00E, 0x0C6, 0x003],
#         "ground_px": True,
#         "keep": [(0, 8, 48, 80)],
#         "patch_cells": [(i, j) for j in (0, 5) for i in range(3)],
#         "parts": lambda: pitched_house(48, (8, 16), (16, 20), (20, 46), (23, 31), (46, 48), 80,
#                                        (16, 24), (16, 24), (2, 8), inset=2, overhang=2, back_z=40),
#         "exact": [(4, 48, 36, 80), (16, 20, 24, 46)],
#     },
#     {
#         # the Battle Palace's middle pavilion (80 x 128): the hall (walls 18
#         # high to z 104) under its golden hipped roof - flat faces, the
#         # drawing projected: eave z 34-106 at 20, ridge x 23-57 over z 71 at
#         # 47 (the back eave drawn row 16, the ridge row 24) - and before it
#         # the porch (x 18-62, 42 high to z 128) under its own (eave z 90-130
#         # at 44, ridge x 31-49 at 55), the two stone plinths either side
#         "name": "battle_palace",
#         "layout": "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST",
#         "rect": (43, 49, 5, 8),
#         "ground": [0x004, 0x017, 0x00E, 0x0C6, 0x003],
#         "ground_px": True,
#         "keep": [(0, 16, 80, 96), (8, 96, 72, 128)],
#         "patch_cells": [(i, j) for i in range(5) for j in (0, 6, 7)],
#         "parts_art": flat(lambda: [
#             PlanPrism("hall", [(0, 40), (80, 40), (80, 104), (0, 104)], 0, 18, (72, 78, 104)),
#             PlanPrism("eave", [(-2, 34), (82, 34), (82, 106), (-2, 106)], 18, 20, (72, 78, 106)),
#             PlanHip("hall_roof", -2, 82, 34, 106, 20, 23, 57, 71, 47),
#             PlanPrism("porch", [(18, 88), (62, 88), (62, 128), (18, 128)], 0, 42, (20, 26, 128)),
#             PlanPrism("plinth", [(8, 116), (18, 116), (18, 128), (8, 128)], 0, 32, (10, 16, 128)),
#             PlanPrism("plinth", [(62, 116), (72, 116), (72, 128), (62, 128)], 0, 32, (64, 70, 128)),
#             PlanPrism("porch_eave", [(14, 90), (66, 90), (66, 130), (14, 130)], 42, 44, (20, 26, 130)),
#             PlanHip("porch_roof", 14, 66, 90, 130, 44, 31, 49, 111, 55)]),
#         "exact": [(0, 16, 80, 128)],
#     },
# ] + [
#     # The Battle Frontier's flags, on every wall they stand on (voxel_props
#     # finds them by their tiles): a pole and its cloth, flat - a card
#     # standing at the pole's foot, facing the view - the cloth waving as the
#     # game animates its tiles (their texels live). The wall or the cliff
#     # under them is the map's own.
#     {"name": name, "props": name, "ground": [0x170], "shape": "flag", "static": True,
#      "live_tiles": (730, 736)}
#     for name in ("frontier_flag_east", "frontier_flag_west")
# ] + [
#     {
#         # Mossdeep's Space Center (144 x 224): see space_center(); the sea
#         # behind the rocket stays the map's paint
#         "name": "space_center",
#         # a coarser grid for its round parts (2026-10-10: the console's
#         # budgets), the drawing still projected wherever the view sees it
#         "lod": (4, 4, 2),
#         "layout": "LAYOUT_MOSSDEEP_CITY",
#         "rect": (60, 2, 9, 14),
#         "ground": [0x170, GRASS, 0x002, 0x004],
#         "ground_px": True,
#         "parts_art": space_center,
#         # the sea and the shore behind the rocket, as the map paints them
#         "patch_cells": [(i, j) for j in range(6) for i in range(9)],
#         "exact": [(0, 0, 144, 224)],
#     },
#     {
#         "name": "shipyard",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (24, 32, 8, 7),
#         "ground": [0x202, GRASS],
#         # its top row is the sea behind it, not its roof's
#         "keep": [(0, 1, 128, 112)],
#         "parts": shipyard,
#         "exact": SHIPYARD_EXACT,
#     },
#     {
#         # Slateport market's stalls, six of them, half a cell off the grid
#         # (the east row's metatiles differ, its drawing does not). Lifted 12
#         # like the awnings. Only the stall is its own: the pots and baskets
#         # standing under it are not.
#         "name": "slateport_stall",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (2, 41, 5, 3),
#         # the paving and its shade under the stall, told apart pixel by
#         # pixel from the posts drawn over it
#         "ground": [0x211, 0x285],
#         "ground_px": True,
#         "keep": stall_keep(72),
#         # its outer column as the map paints it (the paving's edge): under
#         # the roof the goods stand on their own, not laid flat again
#         "patch_cells": [(0, 0), (0, 1), (0, 2)],
#         "parts": lambda: [stall(72, 57.5, ((24, 3, 55, 8), (9, 12, 12, 20), (60, 12, 69, 20)))],
#         "exact": [(8, 11, 72, 29)],
#     },
#     {
#         # the east row's stalls are a cell narrower
#         "name": "slateport_stall_e",
#         "layout": "LAYOUT_SLATEPORT_CITY",
#         "rect": (10, 41, 4, 3),
#         "ground": [0x211, 0x285],
#         "ground_px": True,
#         "keep": stall_keep(56),
#         "patch_cells": [(3, 0), (3, 1), (3, 2)],
#         "parts": lambda: [stall(56, 41.5, ((24, 3, 39, 8), (9, 12, 12, 20), (44, 12, 53, 20)))],
#         "exact": [(8, 11, 56, 29)],
#     },
#     {
#         "name": "gym",
#         "layout": "LAYOUT_PETALBURG_CITY",
#         "rect": (12, 4, 6, 5),
#         # the bottom row is porch and the town's own ground
#         "match_rows": (0, 4),
#         "ground": [GRASS],
#         "parts": gym,
#         "exact": GYM_EXACT,
#     },
#     {
#         # Petalburg's hedges. Not a building: a run of metatiles of any shape,
#         # so each connected run becomes its own model, read column by column
#         # off its drawing. The front, where a run ends to the south, is
#         # drawn 11 rows tall. 23F is the rounded north end of a run.
#         "name": "hedge",
#         "components": {
#             "secondary": "gTileset_Petalburg",
#             "tiles": {0x23c, 0x23d, 0x23e, 0x23f, 0x244, 0x245, 0x246, 0x24c, 0x24d, 0x24e,
#                       0x254, 0x255, 0x256, 0x264, 0x265, 0x266},
#             "height": 11,
#             # the row under the woods carries the crowns' lower leaves: the
#             # trees draw those (voxel_tree.c EmitMissingRow), the hedge is
#             # its plain twin
#             "clean": {0x24d: 0x23d, 0x24e: 0x23d, 0x255: 0x23c, 0x256: 0x23e,
#                       # an arm's inner corner (244, 246): the run turning into
#                       # it draws its front across the arm's top; in 3D that
#                       # front ends at the arm's side, and the arm is straight
#                       0x244: 0x24c, 0x246: 0x24c},
#             # and the run turning into those corners, from the east (244)
#             # or the west (246), meets the arm with no slit
#             "joins": {0x244: 1, 0x246: -1},
#             # a run that goes on behind a house: drawn on under its roof as
#             # the bare hedge is (23D over 245)
#             "under": {0x23d: 0x245},
#             "side_longest": True,
#             # its shaded east band has texels of the lawn's colours
#             "close": 2,
#             # its shadow on the lawn, past its dark outline, is no hedge
#             "outline": (57, 82, 0),
#         },
#         "ground": [GRASS],
#     },
#     {
#         # Rustboro's stone blocks, any width and any number of storeys: every
#         # one in the map is found by its corners and modelled from its own art.
#         "name": "rustboro_stone",
#         "kit": {"layout": "LAYOUT_RUSTBORO_CITY", "corner": 0x224, "top": {0x225},
#                 "end": {0x226}, "foot": 0x21c},
#         "ground": [0x2BB, 0x2C3, GRASS],
#         "parts": stone_block,
#         "exact": lambda w, h, meta: flat_block_exact(w, h, 7),
#     },
#     {
#         "name": "rustboro_olive",
#         "kit": {"layout": "LAYOUT_RUSTBORO_CITY", "corner": 0x220, "top": {0x221, 0x222},
#                 "end": {0x223, 0x23F}, "foot": 0x240},
#         "ground": [0x2BB, 0x2C3, GRASS],
#         "parts": olive_block,
#         "exact": lambda w, h, meta: flat_block_exact(w, h, 8),
#     },
#     {
#         # The gym again: Rustboro's copy has its own roof and flanks.
#         "name": "gym_rustboro",
#         "layout": "LAYOUT_RUSTBORO_CITY",
#         "rect": (24, 15, 6, 5),
#         "ground": [0x2BB, 0x2C3, GRASS],
#         "parts": gym,
#         "exact": GYM_EXACT,
#     },
#     {
#         # Route 110's Seaside Cycling Road: a deck on piers over the sea and
#         # the paths it spans, read off its drawing block by block
#         # (voxel_bridge.py)
#         "name": "cycling_road",
#         "bridge": True,
#     },
#     {
#         # Rustboro's iron railings, read column by column like the hedges: a
#         # railing along a row is all front, one down a column is a line on top
#         # with its front where it ends. The bars keep their gaps (alpha).
#         "name": "railing",
#         "components": {
#             "secondary": "gTileset_Rustboro",
#             "tiles": {0x2A7, 0x2FC, 0x318, 0x319, 0x31A, 0x315, 0x31D, 0x320, 0x321,
#                       0x32C, 0x32D, 0x2BE, 0x2BF, 0x2CD, 0x352, 0x2E9,
#                       # the same railings over grass or a building's shade
#                       0x2B7, 0x2C6, 0x2C7, 0x2D5, 0x2D7, 0x2DC, 0x2DE, 0x2DF,
#                       0x2E6, 0x2E7, 0x2EC, 0x31B},
#             "height": 12, "hull": 12, "bridge": 3, "block": 4,
#             # drawn whole on the upper layer; the bottom one is the ground
#             # with its grass edges, which the map paints under it
#             "upper": True,
#             # a railing down a column shows its bars on its sides: those of
#             # the railing along a row
#             "flank": 0x2A7,
#         },
#         "ground": [0x2BB, 0x2C3, GRASS],
#     },
#     {
#         # The General tileset's grey picket fence, built post by post
#         # (voxel_fence.py): every post found by its light 4x2 cap, standing
#         # where its front ends on the ground (8 rows along a row, 10 down a
#         # column, where the next post hides its foot), the rails 2 rows thick
#         # between the posts of a row and down a column. Every town and route
#         # that draws it shares it, in the General's metatiles and in the
#         # secondary tilesets' own copies over their own ground (`also`): the
#         # Battle Frontier's sand and walls, Verdanturf's tall grass, Route
#         # 112's and Mt Chimney's ash.
#         "name": "fence",
#         "components": {
#             "primary": "gTileset_General",
#             "tiles": {0x132, 0x133, 0x134, 0x138, 0x139, 0x13A, 0x140, 0x141, 0x142,
#                       0x148, 0x149, 0x14A},
#             "also": {
#                 "gTileset_BattleFrontierOutsideEast": {0x24D, 0x255, 0x25D, 0x26D, 0x27D, 0x320,
#                                                        0x322, 0x324, 0x3D7, 0x3E5, 0x3E7},
#                 "gTileset_BattleFrontierOutsideWest": {0x22F, 0x286, 0x28E, 0x296, 0x29E, 0x2A6,
#                                                        0x2E5, 0x2E8, 0x2ED, 0x2F0, 0x2F4, 0x2F5,
#                                                        0x2F8, 0x2FC, 0x2FD, 0x300, 0x304, 0x308,
#                                                        0x30C},
#                 "gTileset_Mauville": {0x323, 0x34D, 0x34E, 0x381, 0x3B0},
#                 "gTileset_Lavaridge": {0x285, 0x286, 0x287, 0x28D, 0x28E, 0x28F, 0x293, 0x294,
#                                        0x296, 0x297},
#             },
#             "block": 4, "upper": True,
#             "posts": {
#                 "kind": "box",
#                 # the post along a row: its cap at (2, 3), 4 wide and 2 deep
#                 "ref": 0x149, "find": (2, 3, 4, 2), "post": (2, 6), "top": 3, "depth": 2,
#                 "scan": 3, "hidden": 10, "rail": (4, 6),
#                 # a post's own colours (cap and front), its front's
#                 "body": (2, 3, 6, 13), "trunk": (2, 5, 6, 13), "strip": (3, 5, 5, 13),
#             },
#         },
#         # under the fence its own bottom layer, the same in every one of the
#         # General's metatiles and drawn whole by the grass: the patches lay
#         # that layer a hair over the ground, and the commonest cell round a
#         # run (a path beside it, the sea's edge along Slateport's market, the
#         # grass with flowers) showed in a line at their edges in the game's
#         # view
#         "ground": [GRASS],
#         "ground_fixed": True,
#     },
#     {
#         # Lilycove's blue iron railings, read column by column like the fence
#         "name": "railing_lilycove",
#         "components": {
#             "secondary": "gTileset_Lilycove",
#             # 0x341: Route 121's railing corner (a rail with the post that turns down the column) - left out, it
#             # lay flat on the ground (Brennan 2026-11-20 12:27, Q10: "one of the fences knocked over")
#             "tiles": {0x249, 0x250, 0x251, 0x252, 0x258, 0x25A, 0x341},
#             "height": 12, "hull": 12, "bridge": 3, "block": 4,
#             "upper": True,
#             "flank": 0x251,
#         },
#         "ground": [GRASS],
#     },
#     {
#         # The General tileset's white curb stones (Route 110's paths, the
#         # edges of lawns and piers in many towns): the same slabs as
#         # Slateport's, a top in a grey frame and 3 rows of front.
#         "name": "curb",
#         "components": {
#             "primary": "gTileset_General",
#             "tiles": {0x03D, 0x03E, 0x03F, 0x045, 0x047, 0x04D, 0x04E, 0x04F,
#                       0x055, 0x056, 0x057, 0x05D, 0x05E, 0x05F},
#             "height": 3, "block": 4,
#             # the slab's middle (05E) has no stone drawn in it: it is the
#             # plain paving inside a frame of curb (Southern Island, Route
#             # 121's landing), and on its own the road itself - Rustboro's
#             # and Mauville's streets, which stood up in curb blocks
#             "fill": {0x05E},
#             # the Battle Frontier paves its walks with the same stones: a
#             # floor to walk on, not a curb
#             "skip": ("LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST", "LAYOUT_BATTLE_FRONTIER_OUTSIDE_EAST"),
#         },
#         # every cell as the map paints it under the slabs: one ground for a
#         # whole run laid paving over the lawn drawn beside it (Slateport's
#         # beach steps)
#         "patch_own": True,
#         "ground": [GRASS, 0x001],
#     },
#     {
#         # Mauville's fence of short logs (Mauville, Routes 111 and 117), log
#         # by log (voxel_fence.py): each an upright log 5 pixels across, its
#         # cut face the drawn ellipse, standing where its bark ends on the
#         # ground (7 rows; down a column, where the next log hides its foot,
#         # as tall)
#         "name": "stakes",
#         "components": {
#             "secondary": "gTileset_Mauville",
#             "tiles": {0x273, 0x27A, 0x27B, 0x27C, 0x27D, 0x280, 0x282, 0x288, 0x28A, 0x290,
#                       0x291, 0x292, 0x2B1, 0x2B2, 0x2B9, 0x2BA},
#             "block": 4, "upper": True,
#             "posts": {
#                 "kind": "log",
#                 # the cut face's two full rows at (1, 5); its middle row 6,
#                 # its centre column 3.5, 2.5 across and 2 deep
#                 "ref": 0x291, "find": (1, 5, 5, 2), "log": (3.5, 2.5, 2.0), "top": 6,
#                 "scan": 3, "trunk_row": 8, "hidden": 7, "sides": 16,
#                 "body": (1, 4, 6, 14), "trunk": (1, 8, 6, 14), "strip": (1, 8, 6, 14),
#             },
#         },
#         "ground": [GRASS],
#     },
#     {
#         # Sootopolis's white walls along the terraces' edges and the stairs,
#         # read column by column like the hedges: along a row a top 4 rows
#         # deep (its outline, two rows of top, a white edge) over 8 rows of
#         # front; down a column a line of top, its front where it ends.
#         "name": "sootopolis_wall",
#         "components": {
#             "secondary": "gTileset_Sootopolis",
#             "tiles": SOOTOPOLIS_WALL,
#             "height": 8, "block": 4,
#         },
#         "ground": SOOTOPOLIS_GROUND,
#         # the rock round a run, and the wall's shadow cast on it, drawn in
#         # the run's own cells: the map's, laid as patches
#         "ground_rgb": SOOTOPOLIS_ROCK,
#     },
#     {
#         # Lavaridge's hot spring: its rim of round stones, 4 rows of front
#         "name": "spring_rim",
#         "components": {
#             "secondary": "gTileset_Lavaridge",
#             "tiles": {0x299, 0x29A, 0x29B, 0x2A1, 0x2A5, 0x2A9, 0x2AD, 0x2B1, 0x2B2, 0x2B3,
#                       0x2B4, 0x2B5},
#             "height": 4,
#         },
#         "ground": [0x2A3, 0x31D, 0x2A8, 0x2BC],
#     },
#     {
#         # the wooden benches by the spring, two to a cell, 4 rows of front
#         "name": "spring_bench",
#         "components": {
#             "secondary": "gTileset_Lavaridge",
#             "tiles": {0x29C, 0x29E},
#             "height": 4, "block": 1,
#         },
#         "ground": [0x2A8, 0x274, 0x2AE],
#     },
#     {
#         # Slateport's harbour curbs: white stone slabs along the pier's edge,
#         # a top in a grey frame and 3 rows of front, read column by column
#         # like the hedges; a run down a column is a line of slab tops.
#         "name": "slateport_curb",
#         "components": {
#             "secondary": "gTileset_Slateport",
#             "tiles": {0x245, 0x24D, 0x255, 0x25D, 0x2FF, 0x2FE, 0x23C, 0x234, 0x2CF},
#             "height": 3, "block": 4,
#         },
#         # every cell as the map paints it under the slabs (the sea beside a
#         # corner, the pier's bricks under a row): one ground for a whole run
#         # was the sea under a pier's edge
#         "patch_own": True,
#         "ground": [0x202],
#         # and the pier's bricks under the slabs themselves: the commonest
#         # ground round a run along the edge is the sea or the pier's rocky
#         # side, and a patch, lying a hair above the ground, shows a line of
#         # whatever is under it along its edges in the game's view
#         "ground_fixed": True,
#         # the paving and the lawn beside a run (the Contest Hall's east
#         # edge), drawn in the run's own cells, rose with it as a ragged
#         # lump: the slabs are white, grey and their outline, never these
#         "ground_rgb": {(65, 180, 131), (115, 197, 164), (164, 213, 197), (205, 205, 222),
#                        (230, 230, 238)},
#     },
#     {
#         # The grey rock in the sea, found by its four tiles wherever they are
#         # drawn (voxel_props.py): over the water round it, by a sandbank, by
#         # a shore. A low dome, as deep as it is drawn tall below its crest.
#         # The water round it stays the map's own, animated.
#         "name": "sea_rock",
#         "props": "sea_rock",
#         "ground": [0x170],
#         "rise": 1.0,
#         "step": 2,
#         # its foam on the water
#         "ring": [(222, 230, 238)],
#     },
#     {
#         # A boulder on the sand or the grass, a cell across (Route 106's beach,
#         # Route 111's desert, the Safari Zone).
#         "name": "sand_boulder",
#         "props": "sand_boulder",
#         "ground": [0x124],
#         "rise": 1.0,
#         "step": 2,
#     },
#     {
#         # Slateport market's crates, slatted or labelled: a lid and a front
#         # of 8 rows, drawn whole on the upper layer over the paving. One
#         # model per cell, placed at every crate drawn alike.
#         "name": "crate",
#         "components": {
#             "secondary": "gTileset_Slateport",
#             "tiles": {0x33E, 0x33F},
#             "height": 8, "block": 1, "upper": True,
#         },
#         "ground": [0x211],
#     },
#     {
#         # Wally's Journey PC (Project QA - Change 13, Brennan "Sign needs to be 3D", Slateport's market): the price
#         # board standing at the market (0x366), drawn face on over the paving - stood up as a board 11 px tall
#         "name": "market_sign",
#         "components": {
#             "secondary": "gTileset_Slateport",
#             "tiles": {0x366},
#             "height": 11, "block": 1, "upper": True,
#         },
#         "ground": [0x211],
#     },
#     {
#         # three crates one on another: the lid, then three fronts (24 rows)
#         # down into the cell below
#         "name": "crate_stack",
#         "components": {
#             "secondary": "gTileset_Slateport",
#             "tiles": {0x32E, 0x32F, 0x336, 0x337},
#             "height": 24, "upper": True,
#         },
#         "ground": [0x211],
#     },
#     # Fortree's tree houses, decks and rope bridges in the treetops
#     # (voxel_fortree.py): lifted 28 px over the forest floor, the console
#     # lifting whoever walks on them. The house at (10, 11) is the one at
#     # (8, 1) again.
#     {
#         "name": "fortree_treehouse",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (8, 1, 5, 6),
#         "owned": FORTREE_OWNED,
#         "repeat_at": [(8, 1), (10, 11)],
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": flat_art(lambda art: voxel_fortree.treehouse(art, 64, 32)),
#         "exact": voxel_fortree.treehouse_exact(64, 32),
#     },
#     {
#         # bridges east and west, a ladder
#         "name": "fortree_treehouse_c",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (23, 1, 5, 6),
#         "owned": FORTREE_OWNED,
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": flat_art(lambda art: voxel_fortree.treehouse(art, 64, 32)),
#         "exact": voxel_fortree.treehouse_exact(64, 32),
#     },
#     {
#         # bridges east and west, no ladder
#         "name": "fortree_treehouse_b",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (15, 1, 5, 5),
#         "owned": FORTREE_OWNED[:-1],
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": flat_art(lambda art: voxel_fortree.treehouse(art, 64)),
#         "exact": voxel_fortree.treehouse_exact(64),
#     },
#     {
#         # the deeper deck in the north-east, one row more of it
#         "name": "fortree_treehouse_d",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (30, 0, 5, 7),
#         "owned": FORTREE_OWNED_DEEP,
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": flat_art(lambda art: voxel_fortree.treehouse(art, 80, 32)),
#         "exact": voxel_fortree.treehouse_exact(80, 32),
#     },
#     {
#         # the east one: a bridge west, a ladder without its hook
#         "name": "fortree_treehouse_f",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (35, 11, 5, 6),
#         "owned": FORTREE_OWNED,
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": flat_art(lambda art: voxel_fortree.treehouse(art, 64, 32)),
#         "exact": voxel_fortree.treehouse_exact(64, 32),
#     },
#     # Wally's Journey (POL-55 / Q4): Route 119/120's wide shrubs, a leaning card of their drawing (voxel_fortree.shrub).
#     # One spec a shrub: what is drawn round them differs (tall grass, a tree's trunks), so no two match.
#     *[{
#         "name": "wj_shrub_%s_%d_%d" % (lay[7:].lower(), x, y),
#         "layout": lay,
#         "rect": (x, y, 3, 2),
#         "owned": [(i, j) for j in range(2) for i in range(3)],
#         "ground": [GRASS],
#         "parts_art": voxel_fortree.shrub(lay),
#         "exact": [(0, 0, 48, 32)],
#     } for lay, x, y in [("LAYOUT_ROUTE120", 25, 9), ("LAYOUT_ROUTE120", 30, 22), ("LAYOUT_ROUTE120", 37, 53),
#                         ("LAYOUT_ROUTE120", 4, 75), ("LAYOUT_ROUTE120", 28, 84), ("LAYOUT_ROUTE119", 33, 23),
#                         ("LAYOUT_ROUTE119", 30, 72), ("LAYOUT_ROUTE119", 3, 88), ("LAYOUT_ROUTE119", 6, 100)]
#        if hasattr(voxel_fortree, "shrub")],   # (its art function was never saved - the shipped models stay)
#     # Route 119's two wider ones, four cells (Brennan 2026-11-20 18:33: "the row of green shrubs ... still flat")
#     *[{
#         "name": "wj_shrub4_route119_%d_%d" % (x, y),
#         "layout": "LAYOUT_ROUTE119",
#         "rect": (x, y, 4, 2),
#         "owned": [(i, j) for j in range(2) for i in range(4)],
#         "ground": [GRASS],
#         "parts_art": voxel_fortree.shrub("LAYOUT_ROUTE119", 4),
#         "exact": [(0, 0, 64, 32)],
#     } for x, y in [(3, 14), (4, 1)] if hasattr(voxel_fortree, "shrub")],
#     {
#         # the tall palms, their trunks two cells (the other at (28, 6))
#         "name": "fortree_palm",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (12, 6, 3, 4),
#         "repeat_at": [(12, 6), (28, 6)],
#         "owned": [(i, j) for j in range(2) for i in range(3)] + [(1, 2), (1, 3)],
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": lambda art: voxel_fortree.palm(art, [(1, 2, 0x25C), (1, 3, 0x273)]),
#         "exact": [(0, 0, 48, 64)],
#     },
#     {
#         # the short ones, one cell of trunk (also at (14, 16) and (27, 17))
#         "name": "fortree_palm_short",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (1, 1, 3, 3),
#         "repeat_at": [(1, 1), (14, 16), (27, 17)],
#         "owned": [(i, j) for j in range(2) for i in range(3)] + [(1, 2)],
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": lambda art: voxel_fortree.palm(art, [(1, 2, 0x25C)], extra_trunk=1),
#         "exact": [(0, 0, 48, 48)],
#     },
#     {
#         "name": "fortree_bridge",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (13, 4, 1, 1),
#         "ground": FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": flat_art(voxel_fortree.bridge_cell),
#         "exact": [(0, 0, 16, 16)],
#     },
#     {
#         # over the path, which runs on under it
#         "name": "fortree_bridge_path",
#         "layout": "LAYOUT_FORTREE_CITY",
#         "rect": (30, 14, 1, 1),
#         "ground": [0x261] + FORTREE_GROUND,
#         "ground_fixed": True,
#         "parts_art": flat_art(voxel_fortree.bridge_cell),
#         "exact": [(0, 0, 16, 16)],
#     },
# ] + [
#     # Slateport market's goods: round things, each a dome off its own
#     # drawing like the rocks, on the paving's own cells
#     # a pot, turned smooth (ProjLathe): its foot, its belly, a neck under the
#     # lip round its dark mouth. As a Mound it was a lump in steps.
#     # Static: one mesh drawn at each of its places, not copied into the
#     # market's chunk at every one (it was, as a Mound, for its triangles).
#     {"name": "urn", "props": "urn", "clip_art": True, "ground": [0x211], "shape": "lathe", "static": True,
#      "lathe": {"cx": 8, "cz": 13, "squash": 0.7,
#                "profile": [(0, 6), (3.5, 8.5), (7, 7.5), (9, 5.1), (10, 5.5)]}},
# ] + [
#     # the baskets: an oval drawn round, its rim and goods on top, 5 rows of
#     # wicker in front. A smooth drum under its drawing (ProjLathe), cut to
#     # it: exact to its outline (a 24-sided cylinder missed it by a pixel)
#     {"name": name, "props": name, "ground": [0x211], "shape": "lathe", "clip_art": True,
#      "lathe": {"cx": 8, "cz": 11, "squash": 0.7, "seg": 16, "profile": [(0, 8.5), (5, 8.5)]}}
#     for name in ("basket_green", "basket_orange", "basket_red")
# ] + [
#     # a pile of fruit: a smooth dome under its drawing (ProjDome)
#     {"name": "fruit", "props": "fruit", "clip_art": True, "ground": [0x211], "shape": "dome", "static": True,
#      "dome": {"cx": 8.5, "cz": 9, "rx": 8.5, "rz": 7.5, "h": 7}},
#     {
#         # flowers in a low box: the box's front 3 rows, the flowers on its top
#         "name": "flower_crate",
#         "components": {
#             "secondary": "gTileset_Slateport",
#             "tiles": {0x20B, 0x28D, 0x213, 0x214},
#             "height": 3, "block": 1, "upper": True,
#         },
#         "ground": [0x211],
#     },
# ] + [
#     {
#         # The brown stack in the sea: a peak, taller than it is deep.
#         "name": "sea_stack",
#         "props": "sea_stack",
#         "ground": [0x170],
#         "rise": 1.6,
#         "step": 4,
#         # its grey shadow on the water
#         "ring": [(131, 131, 139)],
#     },
#     {
#         # The same stack in Fallarbor's beige (Routes 114 and 115): in the
#         # sea, and on Route 115's terraces as their mounds (the cells under
#         # it are the terrace's top, flat: voxel_terraces.py)
#         "name": "sea_stack_fallarbor",
#         "props": "sea_stack_fallarbor",
#         "ground": [0x170],
#         "rise": 1.6,
#         "step": 4,
#         "ring": [(131, 131, 139)],
#     },
#     {
#         # the boulder in Fallarbor's beige, on the mountain's top
#         "name": "sand_boulder_fallarbor",
#         "props": "sand_boulder_fallarbor",
#         "ground": [0x241],
#         "rise": 1.0,
#         "step": 2,
#     },
#     {
#         "name": "devon_corporation",
#         "layout": "LAYOUT_RUSTBORO_CITY",
#         "rect": (7, 7, 10, 9),
#         "ground": [0x2BB, 0x2C3, GRASS],
#         "parts": devon,
#         "exact": DEVON_EXACT,
#     },
#     {
#         "name": "rustboro_fountain",
#         "layout": "LAYOUT_RUSTBORO_CITY",
#         "rect": FOUNTAIN_RECT + (3, 3),
#         "ground": [0x2BB, 0x2C3, GRASS],
#         "parts_art": fountain,
#         # judged against its drawing, jet included (its texture keeps the
#         # jet on a band of its own)
#         "drawing": fountain_drawing,
#         "exact": [(0, 0, 48, 48)],
#     },
#     {
#         # Every town's Pokemon Center has this one ground floor.
#         "name": "pc1f",
#         "interior": {"layout": "LAYOUT_POKEMON_CENTER_1F", "ground": [0x202],
#                      "pieces": POKEMON_CENTER_1F, "open": CENTER_1F_OPEN},
#     },
#     {
#         "name": "pc2f",
#         "interior": {"layout": "LAYOUT_POKEMON_CENTER_2F", "ground": [0x202],
#                      "pieces": POKEMON_CENTER_2F, "open": CENTER_2F_OPEN},
#     },
#     {
#         # Every Poke Mart but the department store has this one room.
#         "name": "mart",
#         "interior": {"layout": "LAYOUT_MART", "ground": [0x201], "pieces": MART,
#                      "open": MART_OPEN,
#                      "shade": [0x202, 0x204, 0x206, 0x208, 0x20A]},
#     },
#     {
#         "name": "brendan_1f",
#         "interior": {"layout": "LAYOUT_LITTLEROOT_TOWN_BRENDANS_HOUSE_1F", "ground": [0x201],
#                      "pieces": brendan_1f()},
#     },
#     {
#         "name": "brendan_2f",
#         "interior": {"layout": "LAYOUT_LITTLEROOT_TOWN_BRENDANS_HOUSE_2F", "ground": [0x201],
#                      "pieces": brendan_2f()},
#     },
#     {
#         "name": "may_1f",
#         "interior": {"layout": "LAYOUT_LITTLEROOT_TOWN_MAYS_HOUSE_1F", "ground": [0x201],
#                      "pieces": may_1f()},
#     },
#     {
#         "name": "may_2f",
#         "interior": {"layout": "LAYOUT_LITTLEROOT_TOWN_MAYS_HOUSE_2F", "ground": [0x201],
#                      "pieces": may_2f()},
#     },
#     {
#         "name": "lab",
#         "interior": {"layout": "LAYOUT_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB", "ground": [0x202],
#                      "pieces": lab()},
#     },
#     {
#         # after the starter: the boxes by the machine give way to a table.
#         # The rest of the furniture is the lab's, tile for tile, and stands
#         # here as it is, its back wall too; the side walls are its own.
#         "name": "lab_table",
#         "interior": {"layout": "LAYOUT_LITTLEROOT_TOWN_PROFESSOR_BIRCHS_LAB_WITH_TABLE",
#                      "ground": [0x202],
#                      "pieces": [piece("table", [(128, 64, 176, 89)], 8, leave=LAB_SHADOW,
#                                       solid=True)]
#                      + [pc for pc in lab() if pc["name"] in ("side_w", "side_e")]},
#     },
#     {
#         "name": "lavaridge_pc1f",
#         "interior": {"layout": "LAYOUT_LAVARIDGE_TOWN_POKEMON_CENTER_1F", "ground": [0x202],
#                      "pieces": LAVARIDGE_CENTER_1F, "open": CENTER_1F_OPEN},
#     },
#     {
#         # Oldale's first house, and eight more maps'
#         "name": "house1",
#         "interior": {"layout": "LAYOUT_HOUSE1", "ground": [0x223], "pieces": house1()},
#     },
#     {
#         # Oldale's second house, and eleven more maps'
#         "name": "house2",
#         "interior": {"layout": "LAYOUT_HOUSE2", "ground": [0x223], "pieces": house2()},
#     },
#     {
#         # Petalburg's second house, and two more maps'
#         "name": "house_with_bed",
#         "interior": {"layout": "LAYOUT_HOUSE_WITH_BED", "ground": [0x223], "pieces": own_shell(house_with_bed())},
#     },
# ] + [
#     {
#         "name": layout[len("LAYOUT_"):].lower(),
#         "interior": {"layout": layout, "ground": [ground],
#                      "pieces": own_shell(PLAIN_FURNITURE.get(layout, list)()
#                                          + plain_room(width, height, plain_x, sides))},
#     }
#     for layout, width, height, ground, plain_x, sides in PLAIN_ROOMS
# ] + [
#     {
#         # Mr. Briney's house, by the dock on Route 104
#         "name": "briney_room",
#         "interior": {"layout": "LAYOUT_ROUTE104_MR_BRINEYS_HOUSE", "ground": [0x229],
#                      "pieces": own_shell(briney_room())},
#     },
# ] + [
#     {
#         "name": layout[len("LAYOUT_"):].lower(),
#         "interior": {"layout": layout, "ground": [ground],
#                      "pieces": own_shell(PLAIN_FURNITURE.get(layout, list)()
#                                          + stair_room(width, height, plain_x, doors, *extra))},
#     }
#     for layout, width, height, ground, plain_x, doors, *extra in STAIR_ROOMS
# ] + [
#     {
#         # Rustboro's Pokemon school
#         "name": "school_room",
#         "interior": {"layout": "LAYOUT_RUSTBORO_CITY_POKEMON_SCHOOL", "ground": [0x201],
#                      "pieces": own_shell(school_room())},
#     },
#     {
#         # The Pretty Petal flower shop on Route 104
#         "name": "flower_shop_room",
#         "interior": {"layout": "LAYOUT_ROUTE104_PRETTY_PETAL_FLOWER_SHOP", "ground": [0x201],
#                      "pieces": own_shell(flower_shop_room())},
#     },
#     {
#         # Rustboro's gym: Roxanne's maze. Before the other gyms: a room stands
#         # only the pieces of the rooms modelled before it (reuse_pieces), and
#         # the statues every gym has by its door are modelled here
#         "name": "rustboro_gym",
#         "interior": {"layout": "LAYOUT_RUSTBORO_CITY_GYM", "ground": [0x201],
#                      "shade": [0x202, 0x203, 0x204, 0x216, 0x22f, 0x237],
#                      "pieces": rustboro_gym()},
#     },
#     {
#         # Dewford's gym: Brawly's maze
#         "name": "dewford_gym",
#         "interior": {"layout": "LAYOUT_DEWFORD_TOWN_GYM", "ground": [0x210],
#                      "shade": DEWFORD_GYM_FLOOR, "pieces": own_shell(dewford_gym())},
#     },
#     {
#         # Petalburg's gym: Norman's rooms
#         "name": "petalburg_gym",
#         "interior": {"layout": "LAYOUT_PETALBURG_CITY_GYM", "ground": [0x201, 0x22B],
#                      "shade": [0x209, 0x212, 0x213, 0x214, 0x22A, 0x232,
#                                0x216, 0x22C],
#                      "pieces": own_shell(petalburg_gym())},
#     },
#     {
#         # its doors at frame 1 of their sliding open
#         "name": "petalburg_gym_door1",
#         "interior": {"layout": "LAYOUT_PETALBURG_CITY_GYM", "ground": [0x201, 0x22B],
#                      "shade": [0x209, 0x212, 0x213, 0x214, 0x22A, 0x232,
#                                0x216, 0x22C],
#                      "draw": petalburg_door_draw(1), "pieces": petalburg_gym_doors(1)},
#     },
#     {
#         # its doors at frame 2 of their sliding open
#         "name": "petalburg_gym_door2",
#         "interior": {"layout": "LAYOUT_PETALBURG_CITY_GYM", "ground": [0x201, 0x22B],
#                      "shade": [0x209, 0x212, 0x213, 0x214, 0x22A, 0x232,
#                                0x216, 0x22C],
#                      "draw": petalburg_door_draw(2), "pieces": petalburg_gym_doors(2)},
#     },
#     {
#         # its doors at frame 3 of their sliding open
#         "name": "petalburg_gym_door3",
#         "interior": {"layout": "LAYOUT_PETALBURG_CITY_GYM", "ground": [0x201, 0x22B],
#                      "shade": [0x209, 0x212, 0x213, 0x214, 0x22A, 0x232,
#                                0x216, 0x22C],
#                      "draw": petalburg_door_draw(3), "pieces": petalburg_gym_doors(3)},
#     },
#     {
#         # its doors at frame 4 of their sliding open
#         "name": "petalburg_gym_door4",
#         "interior": {"layout": "LAYOUT_PETALBURG_CITY_GYM", "ground": [0x201, 0x22B],
#                      "shade": [0x209, 0x212, 0x213, 0x214, 0x22A, 0x232,
#                                0x216, 0x22C],
#                      "draw": petalburg_door_draw(4), "pieces": petalburg_gym_doors(4)},
#     },
#     {
#         # the contest stage: its pieces stand on every stage drawn again,
#         # in the five coloured halls and three times in Lilycove's
#         "name": "contest_stage",
#         "interior": {"layout": "LAYOUT_CONTEST_HALL", "ground": [0x271, 0x225],
#                      "pieces": own_shell(contest_stage())},
#     },
#     {
#         # Lilycove's contest lobby: the reception, the Berry Blenders
#         "name": "contest_lobby",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_CONTEST_LOBBY", "ground": [0x260],
#                      "pieces": own_shell(contest_lobby())},
#     },
#     {
#         # Lilycove's contest hall: its walls and palms (its stages stand the
#         # contest stage's pieces)
#         "name": "lilycove_contest_room",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_CONTEST_HALL", "ground": [0x260],
#                      "pieces": own_shell(lilycove_contest_room())},
#     },
#     {
#         # Lilycove's Department Store, 1F
#         "name": "dept_store_1f",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_1F", "ground": [0x268],
#                      "pieces": own_shell(dept_store_1f())},
#     },
#     {
#         "name": "dept_store_2f",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_2F", "ground": [0x201],
#                      "pieces": own_shell(dept_store_2f())},
#     },
#     {
#         "name": "dept_store_3f",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_3F", "ground": [0x201],
#                      "pieces": own_shell(dept_store_3f())},
#     },
#     {
#         "name": "dept_store_4f",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_4F", "ground": [0x201],
#                      "pieces": own_shell(dept_store_4f())},
#     },
#     {
#         "name": "dept_store_5f",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_5F", "ground": [0x2f2],
#                      "pieces": own_shell(dept_store_5f())},
#     },
#     {
#         "name": "dept_store_elevator",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_ELEVATOR", "ground": [0x265],
#                      "pieces": own_shell(dept_store_elevator())},
#     },
#     {
#         "name": "dept_store_rooftop",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_DEPARTMENT_STORE_ROOFTOP", "ground": [0x24a],
#                      "pieces": dept_store_rooftop()},
#     },
#     {
#         # Lilycove's museum, 1F
#         "name": "museum_1f",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_LILYCOVE_MUSEUM_1F", "ground": [0x202],
#                      "pieces": own_shell(museum_1f())},
#     },
#     {
#         "name": "museum_2f",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_LILYCOVE_MUSEUM_2F", "ground": [0x268],
#                      "pieces": own_shell(museum_2f())},
#     },
#     {
#         # Lilycove's Pokemon Trainer Fan Club
#         "name": "trainer_fan_club",
#         "interior": {"layout": "LAYOUT_LILYCOVE_CITY_POKEMON_TRAINER_FAN_CLUB", "ground": [0x223],
#                      "pieces": own_shell(trainer_fan_club())},
#     },
#     {
#         # Lanette's house, Route 114
#         "name": "lanettes_house",
#         "interior": {"layout": "LAYOUT_ROUTE114_LANETTES_HOUSE", "ground": [0x202],
#                      "pieces": own_shell(lanettes_house())},
#     },
#     {
#         # the Pokemon Day Care, Route 117
#         "name": "day_care",
#         "interior": {"layout": "LAYOUT_ROUTE117_POKEMON_DAY_CARE", "ground": [0x201],
#                      "pieces": own_shell(day_care())},
#     },
#     {
#         # the Seashore House, Route 109
#         "name": "seashore_house",
#         "interior": {"layout": "LAYOUT_ROUTE109_SEASHORE_HOUSE", "ground": [0x225],
#                      "pieces": own_shell(seashore_house())},
#     },
#     {
#         # Devon Corporation, 1F
#         "name": "devon_corp_1f",
#         "interior": {"layout": "LAYOUT_RUSTBORO_CITY_DEVON_CORP_1F", "ground": [0x380],
#                      "pieces": own_shell(devon_corp_1f())},
#     },
#     {
#         # the Battle Tents' lobby (Slateport, Verdanturf, Fallarbor)
#         "name": "tent_lobby",
#         "interior": {"layout": "LAYOUT_BATTLE_TENT_LOBBY", "ground": [0x210],
#                      "pieces": own_shell(tent_lobby())},
#     },
#     {
#         "name": "tent_corridor",
#         "interior": {"layout": "LAYOUT_BATTLE_TENT_CORRIDOR", "ground": [0x23b],
#                      "pieces": own_shell(tent_room(80, 128))},
#     },
#     {
#         # Slateport's and Fallarbor's battle room
#         "name": "tent_battle_room",
#         "interior": {"layout": "LAYOUT_BATTLE_TENT_BATTLE_ROOM", "ground": [0x210],
#                      "pieces": own_shell(tent_room(160, 144))},
#     },
#     {
#         "name": "verdanturf_tent_battle_room",
#         "interior": {"layout": "LAYOUT_VERDANTURF_TOWN_BATTLE_TENT_BATTLE_ROOM", "ground": [0x1],
#                      "pieces": own_shell(tent_room(208, 144))},
#     },
#     {
#         # Slateport's Pokemon Fan Club
#         "name": "slateport_fan_club",
#         "interior": {"layout": "LAYOUT_SLATEPORT_CITY_POKEMON_FAN_CLUB", "ground": [0x201],
#                      "pieces": own_shell(slateport_fan_club())},
#     },
#     {
#         # the Harbor, Slateport's and Lilycove's
#         "name": "harbor",
#         "interior": {"layout": "LAYOUT_HARBOR", "ground": [0x202],
#                      "pieces": own_shell(harbor())},
#     },
#     {
#         # Wally's Journey PC: Birth Island's / Navel Rock's harbour (island_harbor)
#         "name": "island_harbor",
#         "interior": {"layout": "LAYOUT_ISLAND_HARBOR", "ground": [0x3a1, 0x3a0],
#                      "pieces": own_shell(island_harbor())},
#     },
#     {
#         # Stern's Shipyard, Slateport, 1F
#         "name": "shipyard_1f",
#         "interior": {"layout": "LAYOUT_SLATEPORT_CITY_STERNS_SHIPYARD_1F", "ground": [0x229],
#                      "pieces": own_shell(shipyard_1f())},
#     },
#     {
#         "name": "shipyard_2f",
#         "interior": {"layout": "LAYOUT_SLATEPORT_CITY_STERNS_SHIPYARD_2F", "ground": [0x202],
#                      "pieces": own_shell(shipyard_2f()), "pit": SHIPYARD_PIT},
#     },
#     {
#         "name": "herb_shop",
#         "interior": {"layout": "LAYOUT_LAVARIDGE_TOWN_HERB_SHOP", "ground": [0x268],
#                      "pieces": own_shell(herb_shop())},
#     },
#     {
#         # the Seaside Cycling Road's entrances, south and north
#         "name": "cycling_gate_room",
#         "interior": {"layout": "LAYOUT_ROUTE110_SEASIDE_CYCLING_ROAD_ENTRANCE", "ground": [0x268],
#                      "pieces": own_shell(cycling_gate())},
#     },
#     {
#         "name": "safari_rest_house",
#         "interior": {"layout": "LAYOUT_SAFARI_ZONE_REST_HOUSE", "ground": [0x223],
#                      "pieces": own_shell(safari_rest_house())},
#     },
#     {
#         "name": "institute_1f",
#         "interior": {"layout": "LAYOUT_ROUTE119_WEATHER_INSTITUTE_1F", "ground": [0x252],
#                      "pieces": own_shell(institute_1f())},
#     },
#     {
#         "name": "institute_2f",
#         "interior": {"layout": "LAYOUT_ROUTE119_WEATHER_INSTITUTE_2F", "ground": [0x252],
#                      "pieces": own_shell(institute_2f())},
#     },
#     {
#         "name": "safari_entrance",
#         "interior": {"layout": "LAYOUT_ROUTE121_SAFARI_ZONE_ENTRANCE", "ground": [0x268],
#                      "pieces": own_shell(safari_entrance())},
#     },
#     {
#         # the Cable Car Station, Route 112's and Mt. Chimney's
#         "name": "cable_car_room",
#         "interior": {"layout": "LAYOUT_CABLE_CAR_STATION", "ground": [0x2f0],
#                      "pieces": own_shell(cable_car_station())},
#     },
#     {
#         "name": "bike_shop",
#         "interior": {"layout": "LAYOUT_MAUVILLE_CITY_BIKE_SHOP", "ground": [0x23f],
#                      "pieces": own_shell(bike_shop())},
#     },
#     {
#         "name": "game_corner_room",
#         "interior": {"layout": "LAYOUT_MAUVILLE_CITY_GAME_CORNER", "ground": [0x202],
#                      "pieces": own_shell(mauville_game_corner())},
#     },
#     {
#         "name": "mossdeep_game_corner_1f",
#         "interior": {"layout": "LAYOUT_MOSSDEEP_CITY_GAME_CORNER_1F", "ground": [0x20a],
#                      "pieces": own_shell(mossdeep_game_corner_1f())},
#     },
#     {
#         "name": "mossdeep_game_corner_b1f",
#         "interior": {"layout": "LAYOUT_MOSSDEEP_CITY_GAME_CORNER_B1F", "ground": [0x223],
#                      "pieces": own_shell(room_shell(192, 144, foot=31))},
#     },
#     {
#         "name": "mystery_events_house_1f",
#         "interior": {"layout": "LAYOUT_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_1F",
#                      "ground": [0x235], "pieces": own_shell(mystery_events_house_1f())},
#     },
#     {
#         # while a Frontier trainer is visiting, the map's script opens the
#         # stairs down (setmaplayoutindex): the plants stand either side of
#         # them, not in front. Its back wall is drawn round the open stairs,
#         # so it is its own; the rest is 1F's, found again
#         "name": "mystery_events_house_1f_open",
#         "interior": {"layout": "LAYOUT_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_1F_STAIRS_UNBLOCKED",
#                      "ground": [0x235], "pieces": own_shell(room_shell(176, 128))},
#     },
#     {
#         "name": "mystery_events_house_b1f",
#         "interior": {"layout": "LAYOUT_SOOTOPOLIS_CITY_MYSTERY_EVENTS_HOUSE_B1F",
#                      "ground": [0x235], "pieces": own_shell(room_shell(192, 144, foot=31))},
#     },
#     {
#         "name": "sidneys_room",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_SIDNEYS_ROOM", "ground": [0x22c],
#                      "pieces": own_shell(elite_four_room(("c59462", "cda473")))},
#     },
#     {
#         "name": "phoebes_room",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_PHOEBES_ROOM", "ground": [0x25c],
#                      "pieces": own_shell(elite_four_room(("a47bac", "b48bbd")))},
#     },
#     {
#         "name": "glacias_room",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_GLACIAS_ROOM", "ground": [0x28c],
#                      "pieces": own_shell(elite_four_room(("bdc5ff", "cdd5ff")))},
#     },
#     {
#         "name": "drakes_room",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_DRAKES_ROOM", "ground": [0x2bc],
#                      "pieces": own_shell(elite_four_room(("e67341", "ff7341")))},
#     },
#     {
#         "name": "league_1f",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_POKEMON_LEAGUE_1F", "ground": [0x240],
#                      "pieces": own_shell(league_1f()), "open": LEAGUE_1F_OPEN},
#     },
#     {
#         # the four halls between the Elite Four's rooms
#         "name": "league_hall",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_SHORT_HALL", "ground": [0x2d1],
#                      "pieces": own_shell(league_hall(208))},
#     },
#     {
#         "name": "league_hall4",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_HALL4", "ground": [0x2d1],
#                      "pieces": own_shell(league_hall(544, rail=208))},
#     },
#     {
#         "name": "hall_of_fame",
#         "interior": {"layout": "LAYOUT_EVER_GRANDE_CITY_HALL_OF_FAME", "ground": [0x2f6],
#                      "pieces": own_shell(hall_of_fame())},
#     },
#     {
#         "name": "mauville_gym",
#         "interior": {"layout": "LAYOUT_MAUVILLE_CITY_GYM", "ground": [0x20a],
#                      "pieces": own_shell(mauville_gym()),
#                      # the entrance hall's dark stands as a block, its rims
#                      # at its top's north edge (block_hall_w/e, `flat`): the
#                      # GBA draws them at the floor's level, a block's height
#                      # south of where they stand
#                      "redrawn": [((0, 248, 32, 336), "the hall's dark, west"),
#                                  ((128, 248, 160, 336), "the hall's dark, east")]},
#     },
#     {
#         # its red beams, read off the room in the barriers' other state
#         "name": "mauville_gym_alt",
#         "interior": {"layout": "LAYOUT_MAUVILLE_CITY_GYM", "ground": [0x20a],
#                      "draw": MAUVILLE_GYM_ALT, "pieces": mauville_gym_alt()},
#     },
#     {
#         "name": "new_mauville_inside",
#         "interior": {"layout": "LAYOUT_NEW_MAUVILLE_INSIDE", "ground": [0x210],
#                      "pieces": own_shell(new_mauville_inside())},
#     },
#     {
#         "name": "new_mauville_inside_alt",
#         "interior": {"layout": "LAYOUT_NEW_MAUVILLE_INSIDE", "ground": [0x210],
#                      "draw": NEW_MAUVILLE_HIDDEN, "pieces": new_mauville_inside_alt()},
#     },
#     {
#         "name": "mossdeep_gym",
#         "interior": {"layout": "LAYOUT_MOSSDEEP_CITY_GYM", "ground": [0x20a],
#                      "pieces": own_shell(mossdeep_gym())},
#     },
#     {
#         "name": "fortree_gym",
#         "interior": {"layout": "LAYOUT_FORTREE_CITY_GYM", "ground": [0x202],
#                      "pieces": own_shell(fortree_gym())},
#     },
#     {
#         "name": "lavaridge_gym_1f",
#         "interior": {"layout": "LAYOUT_LAVARIDGE_TOWN_GYM_1F", "ground": [0x208],
#                      "shade": ["624a41"],
#                      "pieces": own_shell(lavaridge_gym(LAVARIDGE_GYM_1F_RUNS,
#                                                        LAVARIDGE_GYM_1F_CURBS,
#                                                        LAVARIDGE_GYM_1F_SIDES))},
#     },
#     {
#         "name": "lavaridge_gym_b1f",
#         "interior": {"layout": "LAYOUT_LAVARIDGE_TOWN_GYM_B1F", "ground": [0x208],
#                      "shade": ["624a41"],
#                      "pieces": own_shell(lavaridge_gym(LAVARIDGE_GYM_B1F_RUNS,
#                                                        LAVARIDGE_GYM_B1F_CURBS,
#                                                        LAVARIDGE_GYM_B1F_SIDES))},
#     },
#     {
#         "name": "sootopolis_gym_1f",
#         "interior": {"layout": "LAYOUT_SOOTOPOLIS_CITY_GYM_1F", "ground": [0x20d],
#                      "pieces": own_shell(sootopolis_gym_1f())},
#     },
#     {
#         "name": "sootopolis_gym_b1f",
#         "interior": {"layout": "LAYOUT_SOOTOPOLIS_CITY_GYM_B1F", "ground": [0x211],
#                      "pieces": own_shell(sootopolis_gym_b1f())},
#     },
#     {
#         "name": "scotts_house",
#         "interior": {"layout": "LAYOUT_BATTLE_FRONTIER_SCOTTS_HOUSE", "ground": [0x3c9],
#                      "pieces": own_shell(room_shell(96, 128)),
#                      "open": front_corners(96, 128)},
#     },
#     {
#         # the lounges: two and seven of them
#         "name": "frontier_lounge1",
#         "interior": {"layout": "LAYOUT_BATTLE_FRONTIER_LOUNGE1", "ground": [0x3c8],
#                      "pieces": own_shell(room_shell(208, 128)),
#                      "open": front_corners(208, 128)},
#     },
#     {
#         "name": "frontier_lounge2",
#         "interior": {"layout": "LAYOUT_BATTLE_FRONTIER_LOUNGE2", "ground": [0x3c8],
#                      "pieces": own_shell(room_shell(144, 160)),
#                      "open": front_corners(144, 160)},
#     },
#     {
#         # the Battle Frontier's lobbies
#         "name": "frontier_arena_lobby",
#         "interior": {"layout": FRONTIER_LOBBIES["arena"][0], "ground": [FRONTIER_LOBBIES["arena"][4]],
#                      "pieces": own_shell(frontier_lobby("arena"))},
#     },
#     {
#         "name": "frontier_dome_lobby",
#         "interior": {"layout": FRONTIER_LOBBIES["dome"][0], "ground": [FRONTIER_LOBBIES["dome"][4]],
#                      "pieces": own_shell(frontier_lobby("dome"))},
#     },
#     {
#         "name": "frontier_factory_lobby",
#         "interior": {"layout": FRONTIER_LOBBIES["factory"][0], "ground": [FRONTIER_LOBBIES["factory"][4]],
#                      "pieces": own_shell(frontier_lobby("factory"))},
#     },
#     {
#         "name": "frontier_palace_lobby",
#         "interior": {"layout": FRONTIER_LOBBIES["palace"][0], "ground": [FRONTIER_LOBBIES["palace"][4]],
#                      "pieces": own_shell(frontier_lobby("palace"))},
#     },
#     {
#         "name": "frontier_pike_lobby",
#         "interior": {"layout": FRONTIER_LOBBIES["pike"][0], "ground": [FRONTIER_LOBBIES["pike"][4]],
#                      "pieces": own_shell(frontier_lobby("pike"))},
#     },
#     {
#         "name": "frontier_pyramid_lobby",
#         "interior": {"layout": FRONTIER_LOBBIES["pyramid"][0], "ground": [FRONTIER_LOBBIES["pyramid"][4]],
#                      "pieces": own_shell(frontier_lobby("pyramid"))},
#     },
#     {
#         "name": "frontier_tower_lobby",
#         "interior": {"layout": FRONTIER_LOBBIES["tower"][0], "ground": [FRONTIER_LOBBIES["tower"][4]],
#                      "pieces": own_shell(frontier_lobby("tower"))},
#     },
#     {
#         "name": "treasure_house",
#         "interior": {"layout": "LAYOUT_ROUTE124_DIVING_TREASURE_HUNTERS_HOUSE", "ground": [0x223],
#                      "pieces": own_shell(room_shell(160, 144))},
#     },
# ] + [
#     {
#         # the coloured stages: the same room, its stairs and emblem in the
#         # contest's colour (walked on, drawn flat). The cushions and the case
#         # stand as reused; the back wall, the room's own, is laid again
#         "name": "contest_stage_" + kind,
#         "interior": {"layout": "LAYOUT_CONTEST_HALL_" + kind.upper(), "ground": [0x271, 0x225],
#                      "pieces": own_shell(contest_stage()[-1:])},
#     }
#     for kind in ("beauty", "cool", "cute", "smart", "tough")
# ]
# 
# 
# # The Trick House's puzzle rooms (Route 110): the back wall, its scroll's
# # cell (13,1) left out of it - solving a puzzle lays the stairs down there
# # (setmetatile), so it stays drawn, under a lintel - and the maze's
# # partitions, a piece to each rectangle of their cells. Each map below is
# # the room from row 2 down: '#' a partition's cell, 'o' a cell the room's
# # script changes (a barrier, a button, a door, an arrow), which stays drawn
# # and stands in no piece's rectangle, nor in a side wall's.
# TRICK_SIDE = (16, 0, 32, 32)
# TRICK_PUZZLES = {
#     # cream partitions on wooden fronts, 12 px
#     1: (12, """
# ############...
# ..#...#.#..#...
# ...........#...
# ..#...#.#..#...
# .############.#
# ....#......#...
# .#.............
# .#..#..##..#...
# ###.##....#####
# ..#..#..#..#...
# .....#..#......
# ..#..#..#..#...
# ..############.
# ....#.#....#...
# ...##..........
# ....#......#...
# #############.#
# ....#....#.....
# ...............
# ...............
# """),
#     # gold strips, 6 px
#     2: (6, """
# .........#.....
# ...####..#.....
# o..#.....#.####
# ####.###...#..o
# .....o.#####...
# .#...#.........
# .#..#########..
# .#..#.......#..
# .#..#.###...#..
# .##.#.#o#.####.
# ..#.#.#.#.#o.#o
# #o#.#...#.#..#.
# ..#######.#..##
# .......o..#..##
# .#.#########...
# .#....#..#.##..
# .#....#..#.....
# .#.#.....#..##.
# ...#######.....
# ...............
# """),
#     # cream partitions on wooden fronts round the barriers, 12 px
#     3: (12, """
# #..#..#.o#..#..
# #oo#..#..#..#oo
# #oo#..o..o..#oo
# ......o..o..o..
# #oo#oo#..#oo#..
# #ooooo#..#ooo..
# ...o.....#..o..
# #oo####oo#..#oo
# #oo####oo#..#oo
# ...o...........
# #oo#oo#..#oo#..
# #ooooo#..#oo#..
# #..oo.......#..
# ####oo####..#oo
# ###ooo###o..#oo
# ...o..#..o.....
# #..#oo#..#oo#..
# #..#oo#..#oo#..
# ...............
# ...............
# """),
#     # gold strips, 6 px
#     4: (6, """
# ....##.....#...
# .....#....##...
# ..##.##.#.#....
# ...#....#.#..##
# ...#....#.##.#.
# ###.....#......
# .....#..#......
# .....#...######
# .....#.........
# ..########.....
# ..#....#....###
# .##..#...#..#.#
# .#...#####.##..
# .#...#......#..
# .###.....#.....
# .#...#.........
# .##############
# ...............
# ...............
# ...............
# """),
#     # gold strips, 6 px
#     6: (6, """
# ##...#......#..
# #....#..#...#..
# #.......#.#.##.
# .....#..#.#.#..
# ...###......#..
# ...#.....#..#.#
# .....###.#..#..
# ......#....##..
# #.#.#.#...#....
# ###.#.#...#....
# ....#..##.##...
# ....##..#..#...
# ###..#..#.###.#
# #....#......#.#
# #.#..#..#......
# ..#..##........
# .........##.#..
# ............#..
# ....##....###..
# ....#....##....
# """),
#     # gold strips, 6 px
#     7: (6, """
# #..#..#.......#
# #..#..#.....###
# #..#o.##o####.#
# #..#.##o#...#.#
# #.....o.###.#.#
# ###..#......#.#
# ....#######.#.#
# .####.......#.#
# .#...o.###..#.#
# .#.#####.##.o.#
# ##.#..#o..#.###
# ...#..##.##.o.#
# ...#######....#
# ............#.#
# ###########.o.#
# #.....##..#.#o#
# ###..###..#...#
# ..####......#.#
# ....##.#..#.#.#
# .......#..#####
# """),
# }
# 
# 
# def trick_house_puzzle(n):
#     height, text = TRICK_PUZZLES[n]
#     rows = text.split()
#     cells = [(x, y + 2) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "#"]
#     return rect_pieces("partition", runs_of(cells), height) + trick_house_shell(
#         {(x, y + 2) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "o"})
# 
# 
# # the eighth's jars on its ice, one to each cell, to a pixel short of its
# # foot (the floor's own line there, grey as the jars are, runs under them):
# # the floor round them the ice's and the tatami's (not their dark outline,
# # the jars' too)
# TRICK_JAR_FLOOR = ("c59439", "d5a44a", "e6c562", "ffe67b", "fff6bd", "6a8b31", "83ac4a", "a4cd6a",
#                    "c5ffac")
# TRICK_JARS = """
# ...#..........#
# ..###.#########
# ....#.#........
# .#.............
# .......#......#
# .........#.....
# .............#.
# ...##..#####.#.
# #.#######.#..#.
# .#....##.......
# ....#.....#....
# ....#.....#....
# ....#.....#....
# ....#.....#....
# .#........#....
# ..........#....
# ..........#....
# ..###.#...#....
# ..###.#...#....
# ..##..#........
# """
# 
# 
# def trick_house_puzzle8():
#     return [piece("jar_%d_%d" % (x, y + 2), [(x * 16 + 2, y * 16 + 33, x * 16 + 14, y * 16 + 47)], 9,
#                   round="lathe", leave=TRICK_JAR_FLOOR)
#             for y, row in enumerate(TRICK_JARS.split()) for x, c in enumerate(row)
#             if c == "#"] + trick_house_shell()
# 
# 
# def trick_house_corridor():
#     """The corridor (240 x 384) runs as an L through the dark: its three
#     walls, each facing the stretch of it below, stand; the dark round it is
#     beyond the room."""
#     side = (64, 0, 80, 32)
#     return [
#         piece("wall", [(48, 0, 240, 32)], 32, fill=16, foot=32, side=side),
#         piece("wall_mid", [(0, 96, 48, 128)], 32, fill=16, foot=128, side=side),
#         piece("wall_low", [(48, 320, 96, 352)], 32, fill=16, foot=352, side=side),
#     ]
# 
# 
# def trick_house_shell(drawn=frozenset()):
#     """A puzzle room's walls (240 x 352): the back wall round its scroll's
#     cell, a lintel over it, and the side walls in stretches round the cells
#     the room's script changes along them (a stretch ends a pixel short of
#     the next cell, or its rectangle would take it)."""
#     side = TRICK_SIDE
#     out = [
#         piece("wall_w", [(0, 0, 208, 32)], 32, fill=16, foot=32, side=side),
#         piece("wall_e", [(224, 0, 240, 32)], 32, fill=16, foot=32, side=side),
#         piece("wall_lintel", [(208, 0, 224, 16)], 32, fill=16, foot=32, side=side),
#     ]
#     for name, x, col in (("side_w", 0, 0), ("side_e", 240, 14)):
#         rows = [y for y in range(2, 22) if (col, y) not in drawn]
#         for (_, y0, y1) in runs_of([(col, y) for y in rows]):
#             a, b = (x, y0 * 16), (x, (y1 + 1) * 16 - (1 if y1 < 21 else 0))
#             out.append(piece("%s_%d" % (name, y0), [], 32, side=side,
#                              walls=[(b, a) if col == 0 else (a, b)]))
#     return out
# 
# 
# # the Battle Frontier's battle rooms and corridors
# SPECS += [{"name": room[0], "interior": dict({"layout": room[1], "ground": [room[2]],
#                                               "pieces": own_shell(room[3]())},
#                                              **(room[4] if len(room) > 4 else {}))}
#           for room in FRONTIER_ROOMS]
# 
# 
# # the Trick House's puzzle rooms; the fifth's dark is beyond the room, round
# # the paths drawn in it: its walls alone
# SPECS += [{"name": "trick_house_puzzle%d" % n,
#            "interior": {"layout": "LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE%d" % n, "ground": [0x208],
#                         "pieces": own_shell(trick_house_puzzle(n) if n in TRICK_PUZZLES
#                                             else trick_house_shell())}}
#           for n in (1, 2, 3, 4, 5, 6, 7)] + [
#     {"name": "trick_house_puzzle8",
#      "interior": {"layout": "LAYOUT_ROUTE110_TRICK_HOUSE_PUZZLE8", "ground": [0x26b],
#                   "pieces": own_shell(trick_house_puzzle8())}},
#     {"name": "trick_house_corridor",
#      "interior": {"layout": "LAYOUT_ROUTE110_TRICK_HOUSE_CORRIDOR", "ground": [0x229],
#                   "pieces": own_shell(trick_house_corridor())}},
# ]
# 
# 
# # The link rooms (the Colosseums, the Trade Center, the Record Corner, the
# # Union Room): a back wall, and side walls on the inner edge of the rims
# # down their sides, the rims behind them; the rim across the front, with
# # its doorway, is the front wall the GBA's camera looks over, and stays
# # drawn. And the truck the game starts in.
# 
# def link_room(w, h, foot, x0, x1, z1, top=0):
#     """A link room: its back wall (x0 to x1, standing on `foot`) and its
#     side walls along x0 and x1 from it to z1, the front rim's edge."""
#     side = (x0 + 16, top, x0 + 32, foot)
#     return [
#         piece("wall", [(x0 - 16 if x0 else 0, top, x1 + 16 if x1 < w else w, foot)], foot - top,
#               fill=16, foot=foot, side=side),
#         piece("side_w", [], foot - top, side=side, walls=[((x0, z1), (x0, foot))]),
#         piece("side_e", [], foot - top, side=side, walls=[((x1, foot), (x1, z1))]),
#     ]
# 
# 
# def record_corner():
#     # the record mixer: its table and the four seats at its corners
#     return [
#         piece("seat_nw", [(112, 53, 128, 79)], 14),
#         piece("seat_sw", [(112, 85, 128, 111)], 14),
#         piece("seat_ne", [(192, 53, 208, 79)], 14),
#         piece("seat_se", [(192, 85, 208, 111)], 14),
#         piece("table", [(128, 67, 192, 112)], 12),
#     ] + link_room(320, 160, 32, 64, 256, 144)
# 
# 
# def inside_of_truck():
#     # the boxes stacked round it, along its back (hanging half a cell over
#     # the floor in front of it), its west side and its front, and the vent
#     # over its door; the door (4,1-3), which opens when the game starts,
#     # stays drawn, in no piece's rectangle
#     return [
#         piece("boxes_w", [(0, 0, 16, 80)], 24),
#         piece("boxes_n", [(16, 0, 64, 24)], 16),
#         piece("vent", [(64, 0, 80, 16)], 12),
#         piece("boxes_s", [(16, 48, 48, 80)], 24),
#         piece("boxes_se", [(48, 64, 80, 80)], 12),
#     ]
# 
# 
# LINK_ROOMS = [
#     ("battle_colosseum_2p", "LAYOUT_BATTLE_COLOSSEUM_2P", 0x255,
#      lambda: link_room(224, 144, 48, 16, 208, 128)),
#     ("battle_colosseum_4p", "LAYOUT_BATTLE_COLOSSEUM_4P", 0x255,
#      lambda: link_room(224, 144, 48, 16, 208, 128)),
#     # the trading machine between its two chairs, which stay drawn
#     ("trade_center", "LAYOUT_TRADE_CENTER", 0x208,
#      lambda: [piece("machine", [(82, 68, 110, 104)], 16)] + link_room(192, 144, 48, 16, 176, 128)),
#     ("record_corner", "LAYOUT_RECORD_CORNER", 0x2c4, record_corner),
#     ("union_room", "LAYOUT_UNION_ROOM", 0x213, lambda: link_room(240, 192, 32, 0, 240, 176)),
#     ("inside_of_truck", "LAYOUT_INSIDE_OF_TRUCK", 0x20a, inside_of_truck),
# ]
# SPECS += [{"name": n, "interior": {"layout": lid, "ground": [g], "pieces": own_shell(f())}}
#           for (n, lid, g, f) in LINK_ROOMS]
# 
# 
# # The S.S. Tidal: the corridor round its block of cabins, the cargo on its
# # lower deck and the cabins; and Trainer Hill's entrance.
# 
# def ss_tidal_corridor():
#     side = (64, 0, 80, 32)
#     return [
#         # the cabins' block: its roof white, its face to the south their
#         # doors, 26 px
#         piece("block", [(48, 57, 240, 159)], 26, solid=True, side=(48, 132, 64, 158)),
#         piece("wall", [(16, 0, 288, 32)], 32, fill=16, foot=32, side=side),
#         # the corridor runs on east, past the room's edge; the dark down its
#         # west side is beyond it
#         piece("side_w", [], 32, side=side, walls=[((16, 192), (16, 32))]),
#     ]
# 
# 
# def kw_pieces(prefix, cells, height, extra):
#     """rect_pieces(prefix, runs_of(cells), height) with each piece's own
#     keywords besides: `extra` {name: {keyword: value}}."""
#     return [piece(name, [(x0, y0, x1, y1)], min(height, y1 - y0 - 4), **extra.get(name, {}))
#             for (x0, y0, x1, y1) in run_rects(runs_of(cells))
#             for name in ["%s_%d_%d" % (prefix, x0 // 16, y0 // 16)]]
# 
# 
# def crate_stacks(cells):
#     """The lower deck's cargo, a piece to each rectangle of its cells: the
#     crates' tops drawn a cell above them, their fronts 16 px. The stacks
#     against the back wall have their sides dressed with their front's grey
#     (projected, they would be their dark outline)."""
#     return [piece("crates_%d_%d" % (x0 // 16, y0 // 16), [(x0, y0 - 16, x1, y1)], 16,
#                   **({"solid": True, "side": (x0 + 4, y1 - 14, x0 + 10, y1 - 8)} if y0 == 32 else {}))
#             for (x0, y0, x1, y1) in run_rects(runs_of(cells))]
# 
# 
# SS_TIDAL_CARGO = cell_runs((2, 2, 3), (3, 2, 3), (6, 2, 3), (7, 2, 3), (10, 2, 3), (11, 2, 3),
#                            (12, 2, 3), (1, 6, 7), (2, 6, 7), (3, 6, 7), (4, 6, 7), (5, 6, 7),
#                            (6, 6, 7), (8, 6, 7), (9, 6, 7), (11, 6, 7), (12, 6, 7), (13, 6, 7),
#                            (1, 11, 12), (2, 11, 12), (3, 11, 12), (4, 11, 12), (5, 11, 12),
#                            (6, 11, 12), (8, 11, 11), (9, 11, 11), (11, 11, 11), (12, 11, 11),
#                            (15, 10, 12), (16, 10, 12))
# 
# # the cabins, four above (entered through their back walls) and four below
# # (entered from the front), the dark between them beyond the rooms: each
# # its back wall, its side walls and its furniture - the beds, the tables and
# # chairs - a piece to each rectangle of their cells, 12 px
# SS_TIDAL_CABIN_X = (1, 10, 19, 28)
# # the beds whose sides would be their dark outline, projected: dressed with a
# # plain patch of their blanket instead; and a bin on the carpet, the carpet
# # round it left
# SS_TIDAL_BLANKET = {"n0_1_2": (29, 41), "n0_6_2": (102, 41), "n1_10_2": (173, 41),
#                     "n1_15_2": (246, 41), "n2_19_2": (317, 41), "n3_33_2": (534, 41),
#                     "s0_1_11": (29, 185), "s0_6_11": (102, 185), "s2_24_11": (390, 185)}
# SS_TIDAL_FURNITURE_KW = dict(
#     {"furniture_" + k: {"solid": True, "side": (x, y, x + 6, y + 6)}
#      for k, (x, y) in SS_TIDAL_BLANKET.items()},
#     furniture_n1_10_5={"leave": ("de7b52", "bd5a41", "bd7341", "dea462")})
# SS_TIDAL_FURNITURE = {
#     "n0": "1,2 2,2 6,2 7,2 1,3 2,3 6,3 7,3 5,6 6,6 5,7 6,7 7,7",
#     "s0": "1,11 2,11 6,11 7,11 1,12 2,12 6,12 7,12",
#     "n1": "10,2 11,2 15,2 16,2 10,3 11,3 15,3 16,3 10,5 13,5 14,5 13,6 14,6",
#     "s1": "15,11 16,11 11,12 12,12 15,12 16,12 11,13 12,13 16,13",
#     "n2": "19,2 20,2 19,3 20,3 22,5 23,5 22,6 23,6 23,7",
#     "s2": "19,11 20,11 24,11 25,11 19,12 20,12 24,12 25,12",
#     "n3": "28,2 29,2 33,2 34,2 28,3 29,3 33,3 34,3 28,4 33,6 34,6 33,7 34,7",
#     "s3": "28,11 29,11 28,12 29,12 31,12 32,12 33,12 34,12 28,13 31,13 32,13 33,13 34,13",
# }
# 
# 
# def ss_tidal_rooms():
#     out = []
#     for i, cx in enumerate(SS_TIDAL_CABIN_X):
#         x0, x1 = cx * 16, (cx + 7) * 16
#         for row, top, foot, end in (("n", 0, 32, 128), ("s", 144, 176, 272)):
#             name = "%s%d" % (row, i)
#             cells = [tuple(int(v) for v in c.split(",")) for c in SS_TIDAL_FURNITURE[name].split()]
#             side = (x0, top, x0 + 16, foot)
#             out += kw_pieces("furniture_" + name, cells, 12, SS_TIDAL_FURNITURE_KW)
#             out += [
#                 piece("wall_" + name, [(x0, top, x1, foot)], 32, fill=16, foot=foot, side=side),
#                 piece("side_%s_w" % name, [], 32, side=side, walls=[((x0, end), (x0, foot))]),
#                 piece("side_%s_e" % name, [], 32, side=side, walls=[((x1, foot), (x1, end))]),
#             ]
#     return out
# 
# 
# # Trainer Hill's entrance: a passage up to the elevator between the arms of
# # two counters, which run along the lobby's short back wall, a back counter
# # and a front one, the receptionists between them; the dark either side of
# # the passage is beyond the room. The front counter's flap (17,10), which
# # its script opens, stays drawn
# TRAINER_HILL_COUNTERS = (
#     cell_runs((7, 4, 4), (8, 4, 10), (10, 4, 9), (11, 4, 4))
#     + [(x, 8) for x in range(0, 19) if x not in (8, 9, 10, 11)] + [(11, 8), (11, 9), (11, 10)]
#     + [(x, 9) for x in (0, 1, 2, 3, 6, 7, 15)]
#     + [(x, 10) for x in (0, 1, 2, 3, 4, 5, 6, 7, 12, 13, 14, 15, 16, 18)])
# 
# 
# def trainer_hill_entrance():
#     shaft = (128, 0, 144, 32)
#     # Wally's Journey (POL-5, Brennan: "the back wall looks crunched and cut off like the back wall is
#     # down too far"): the lobby's back wall is drawn rows 112-143 (its green panels down to the floor
#     # behind the counters: its panels end on row 131, the counters' tops start on 133), not 112-127 -
#     # it stands 20 tall on row 132 (was 16 on row 128: the panels' last rows lay on the floor)
#     lobby = (48, 112, 64, 132)
#     # the west arm's sides dressed with its own teal (projected, its dark
#     # outline)
#     # Wally's Journey (POL-5, Brennan: "the top of the healing station ... looks crunched"): the
#     # healing machine sits in the west counter (x 31-63, rows 128-157), drawn as its tray seen from
#     # above; it was painted flat on the counter's top. A box 6 tall on the counter (12), its tray its
#     # top, its front the band over the counter's front edge (rows 151-157).
#     healer = [piece("healer", [(31, 128, 64, 158)], 6, base=12, foot=158, leave=("62c5b4",))]
#     # (Wally's Journey, Project QA - Change 13: Brennan "tops are cut off" on the stools by the south wall - their
#     # cushions are drawn from row 237, 3 px into the cell above, past their cells. Each run from 237, the floor's
#     # yellow left. TRAINER_HILL_OLD_STOOLS=1: as before)
#     if os.environ.get("TRAINER_HILL_OLD_STOOLS"):
#         stools = rect_pieces("benches", runs_of(cell_runs((1, 15, 15), (2, 15, 15), (3, 15, 15), (15, 15, 15),
#                                                           (16, 15, 15), (17, 15, 15))), 12)
#     else:
#         stools = [piece("benches_w", [(16, 237, 64, 256)], 12, leave=("ffee94",)),
#                   piece("benches_e", [(240, 237, 288, 256)], 12, leave=("ffee94",))]
#     return healer + kw_pieces("counter", TRAINER_HILL_COUNTERS, 12,
#                      {"counter_8_4": {"solid": True, "side": (128, 64, 134, 70)}}) + stools + [
#         piece("wall", [(112, 0, 192, 32)], 32, fill=16, foot=32, side=shaft),
#         piece("side_shaft_w", [], 32, side=shaft, walls=[((112, 112), (112, 32))]),
#         piece("side_shaft_e", [], 32, side=shaft, walls=[((192, 32), (192, 112))]),
#         piece("wall_w", [(0, 112, 112, 132)], 20, fill=8, foot=132, side=lobby),
#         piece("wall_e", [(192, 112, 304, 132)], 20, fill=8, foot=132, side=lobby),
#         piece("side_w", [], 20, side=lobby, walls=[((0, 272), (0, 132))]),
#         piece("side_e", [], 20, side=lobby, walls=[((304, 132), (304, 272))]),
#     ]
# 
# 
# SPECS += [{"name": n, "interior": {"layout": lid, "ground": [g], "pieces": own_shell(f())}}
#           for (n, lid, g, f) in (
#               ("ss_tidal_corridor", "LAYOUT_SS_TIDAL_CORRIDOR", 0x2ba, ss_tidal_corridor),
#               ("ss_tidal_lower_deck", "LAYOUT_SS_TIDAL_LOWER_DECK", 0x20d,
#                # (Wally's Journey, Project QA - Change 13: Brennan "trashcans need to be 3D" - turned bins)
#                lambda: ([] if os.environ.get("WJ_TIDAL_FLAT_BINS") else
#                         [piece("bin_%d" % x0, [(x0, y0, x0 + 12, y0 + 15)], 10,
#                                leave=("4a4a62", "6a6a73", "7b5231", "838352", "8b8b94", "946a39", "9c9c73"),
#                                round="lathe") for (x0, y0) in ((2, 32), (146, 32), (2, 192))])
#                        + crate_stacks(SS_TIDAL_CARGO) + room_shell(272, 208, 32)),
#               ("ss_tidal_rooms", "LAYOUT_SS_TIDAL_ROOMS", 0x238, ss_tidal_rooms),
#               # (named apart from Route 111's building of the same name)
#               ("trainer_hill_entrance_room", "LAYOUT_TRAINER_HILL_ENTRANCE", 0x331,
#                trainer_hill_entrance))]
# 
# 
# # The Sky Pillar (#179). Outside, the foot of the tower (80 x 96; the rest
# # of it is above the map's top edge): its middle stands 9 px before its
# # corner posts (x 0-6 and 74-80, their feet on row 86, sand drawn under
# # them), the door in the middle's foot, its last row 95. As deep as it is wide and as tall as the Battle
# # Tower, its sides and roof laid with the brick beside its windows.
# SPECS += [{
#     "name": "sky_pillar_tower",
#     "layout": "LAYOUT_SKY_PILLAR_OUTSIDE",
#     "rect": (12, 0, 5, 6),
#     "ground": [0x121, 0x2b7, 0x2ba],
#     # under the corner posts, beside the middle's foot, the tiles draw sand
#     "keep": [(0, 0, 80, 86), (6, 86, 74, 96)],
#     "parts_art": flat(lambda: [
#         PlanPrism("tower", [(0, 16), (80, 16), (80, 86), (74, 86), (74, 96), (6, 96), (6, 86),
#                             (0, 86)], 0, 320, (8, 16, 96), top=Tile(8, 8, 16, 24))]),
#     "exact": [(0, 0, 80, 96)],
# }]
# 
# 
# # Its floors (224 x 224): the back wall, the stairs' doorways painted on it,
# # and the rubble, a mound to each cell (round="dome") shaped as the ellipse
# # in its cell, a pixel short of its foot (taken in, the mound's base showed
# # a row below it) - its rocks are drawn in the floor's own greys, so no
# # colour tells the floor round them. The shaft in the middle (looked down into, its
# # far wall lit) and the cracked floor of 2F and 4F, which the player falls
# # through, stay drawn. Each rubble tile is modelled once, in the first floor
# # that has it, and found again in the others (reuse_pieces): `o` the
# # boulder (0x20f), `x` the stones (0x21f), `O` the boulder under the back
# # wall (0x207). `X`, the stones there (0x217), is the stones' piece found
# # again by its pixels: one of its own would be left the floor round them.
# # Until Rayquaza has left for Sootopolis (VAR_SKY_PILLAR_STATE below 2) the
# # game swaps in the `_CLEAN` layouts: less rubble, and 2F's and 4F's floors
# # whole - their walls, and the rubble they keep found again.
# SKY_PILLAR_RUBBLE = {
#     "1F": """
# .......O....O.
# ...x....ox....
# ....x.........
# ..............
# ..o...........
# ox........o..x
# o..........ox.
# .............x
# ...o.........o
# ..x......o....
# ..............
# x............o
# """,
#     "2F": """
# ........X.....
# .....x.oo.....
# ......o...x...
# ..............
# xx............
# .............x
# ..............
# ..............
# ..............
# ...x.....x....
# ..x...........
# .............x
# """,
#     "3F": """
# ....X.....X...
# .....x...o....
# .x...o..x.....
# x.............
# ...o......x...
# ..x...........
# ..x..........o
# ..........o...
# ...........x..
# o....x...x....
# .o............
# .......x....o.
# """,
#     "4F": """
# ........O.....
# ..oxxxoxxo...o
# Xx........o...
# .o............
# ..............
# ..x.........o.
# ..o..........o
# x.o...........
# x.............
# .....o...o....
# ..o...........
# .......o......
# """,
#     "5F": """
# .....O...X....
# ..o.....x.....
# ...........o..
# x..........o..
# .x...........x
# ..............
# ..............
# ..o.........x.
# ...........x..
# o.............
# .........x..o.
# .o...x........
# """,
# }
# SKY_PILLAR_FLOORS = ("1F", "2F", "3F", "4F", "5F")
# 
# 
# def sky_pillar_floor(floor=None):
#     """A floor's walls, and its rubble of the tiles no floor before it has."""
#     seen = set()
#     for f in SKY_PILLAR_FLOORS[:SKY_PILLAR_FLOORS.index(floor)] if floor else ():
#         seen |= set(SKY_PILLAR_RUBBLE[f]) - set(".\n")
#     out = []
#     for y, row in enumerate(SKY_PILLAR_RUBBLE[floor].split() if floor else ()):
#         for x, c in enumerate(row):
#             if c in "oxO" and c not in seen:
#                 out.append(piece("rubble_%d_%d" % (x, y + 2), [("ellipse", x * 16 + 8, y * 16 + 39.5, 8, 7.5)],
#                                  9, round="dome"))
#     return out + room_shell(224, 224, side=(0, 0, 16, 32))
# 
# 
# SKY_PILLAR_GROUND = {"1F": 0x2bd, "2F": 0x234, "3F": 0x2bd, "4F": 0x234, "5F": 0x2bd}
# SPECS += [{"name": "sky_pillar_%s%s" % (f.lower(), clean.lower()),
#            "interior": {"layout": "LAYOUT_SKY_PILLAR_%s%s" % (f, clean),
#                         "ground": [SKY_PILLAR_GROUND[f]],
#                         "pieces": own_shell(sky_pillar_floor(None if clean else f))}}
#           for f in SKY_PILLAR_FLOORS for clean in ("", "_CLEAN")]
# 
# 
# # The Abandoned Ship (#179): the S.S. Tidal's twin, wrecked. Its cabins are
# # the Tidal's, cabin for cabin - the beds, tables and bins are the Tidal's
# # pieces found again (reuse_pieces); the chairs, not blocked, stay drawn as
# # they do there - and so is the block of cabins down its corridors. What the wreck adds: passages broken through between
# # cabins, a door burst open, and breaches in the walls and floor (blocked,
# # drawn dark), which stay drawn.
# 
# def ship_cabin(name, x0, top, foot, end, gap=None, side_gaps=(), cells=7):
#     """A cabin `cells` wide from x0: its back wall from `top`, standing on
#     `foot` (round a passage broken through it: `gap`, (x0, x1)), and its side
#     walls from it to `end`, open where a passage runs through them
#     (`side_gaps`, [(side, z0, z1)])."""
#     x1 = x0 + 16 * cells
#     side = (x0, top, x0 + 16, foot)
#     out = []
#     for i, (a, b) in enumerate([(x0, gap[0]), (gap[1], x1)] if gap else [(x0, x1)]):
#         out.append(piece("wall_%s%s" % (name, "_%d" % i if gap else ""), [(a, top, b, foot)], 32,
#                          fill=16, foot=foot, side=side))
#     for s, x in (("w", x0), ("e", x1)):
#         cuts = sorted((z0, z1) for (t, z0, z1) in side_gaps if t == s)
#         runs, z = [], foot
#         for z0, z1 in cuts:
#             runs.append((z, z0)); z = z1
#         runs.append((z, end))
#         for i, (a, b) in enumerate(runs):
#             out.append(piece("side_%s_%s%s" % (name, s, "_%d" % i if len(runs) > 1 else ""), [], 32, side=side,
#                              walls=[((x, b), (x, a)) if s == "w" else ((x, a), (x, b))]))
#     return out
# 
# 
# def ship_corridors_1f():
#     """Two corridors either side of the dark between them, each round its
#     block of cabins (the Tidal's: 26 px, its roof white, its doors - one of
#     them burst - on its south face, painted on). By the back wall, a door to
#     the stairs, walked into (drawn), and a stand of bottles."""
#     side = (16, 0, 32, 32)
#     return [
#         piece("block_w", [(32, 57, 80, 159)], 26, solid=True, side=(32, 132, 48, 158)),
#         piece("block_e", [(160, 57, 256, 159)], 26, solid=True, side=(160, 132, 176, 158)),
#         piece("wall_w", [(0, 0, 112, 32)], 32, fill=16, foot=32, side=side),
#         piece("wall_e", [(128, 0, 288, 32)], 32, fill=16, foot=32, side=side),
#         piece("side_div_w", [], 32, side=side, walls=[((112, 32), (112, 192))]),
#         piece("side_div_e", [], 32, side=side, walls=[((128, 192), (128, 32))]),
#         piece("bottles", [(96, 35, 112, 53)], 12),
#         piece("bottles_e", [(272, 35, 288, 53)], 12),
#     ]
# 
# 
# def ship_rooms_1f():
#     """Four cabins: a passage broken between the two below (row 13), and one
#     down from the north-east cabin through the south-east one's back wall."""
#     return (ship_cabin("n0", 16, 0, 32, 128) + ship_cabin("n1", 160, 0, 32, 128)
#             + ship_cabin("s0", 16, 144, 176, 272, side_gaps=[("e", 208, 224)])
#             + ship_cabin("s1", 160, 144, 176, 272, gap=(208, 224), side_gaps=[("w", 208, 224)]))
# 
# 
# def ship_rooms2_1f():
#     """Two cabins, a passage broken down from the north one through the
#     south one's back wall."""
#     return ship_cabin("n0", 16, 0, 32, 128) + ship_cabin("s0", 16, 144, 176, 272, gap=(64, 80))
# 
# 
# def ship_corridors_b1f():
#     """Below: two blocks of cabins running off the map's top edge, their
#     doors on their south faces - the north-west one's burst open, painted on,
#     and the north-east one's (11,4) left drawn, its script changing it, a
#     lintel over it - and the back wall beside the stairs, which stay drawn.
#     Across the south, a third block's roof, its front past the map's edge:
#     its cabins' doors are on its back edge, walked onto, as 1F's are."""
#     side = (0, 0, 16, 32)
#     return [
#         piece("block_nw", [(32, 0, 128, 79)], 26, solid=True, side=(32, 54, 48, 78)),
#         piece("block_ne_w", [(160, 0, 176, 79)], 26, solid=True, side=(160, 54, 176, 78)),
#         piece("block_ne_lintel", [(176, 0, 192, 64)], 26, solid=True, foot=79, side=(160, 54, 176, 78)),
#         piece("block_ne_e", [(192, 0, 208, 79)], 26, solid=True, side=(160, 54, 176, 78)),
#         piece("block_s", [(64, 121, 208, 160)], 26, solid=True, side=(64, 121, 80, 147)),
#         piece("wall_w", [(0, 0, 32, 32)], 32, fill=16, foot=32, side=side),
#         piece("wall_mid", [(128, 0, 160, 32)], 32, fill=16, foot=32, side=side),
#     ]
# 
# 
# def ship_hidden_corridors():
#     """The hidden floor's corridor round its block of cabins (one row higher
#     than 1F's: its face rows 7-8). Its script changes the doors' bottoms at
#     (3,8) and (6,8) and the indents on its back edge at (3,3) and (9,3):
#     those cells are in no piece, a lintel over each door, the columns under
#     the indents a row shorter. The flooded corner stays drawn."""
#     side = (16, 0, 32, 32)
#     face = (32, 117, 48, 142)
#     return [piece("block_%d" % (x0 // 16), [(x0, y0, x1, y1)], 26, solid=True, side=face,
#                   **({"foot": 143} if y1 < 143 else {}))
#             for (x0, y0, x1, y1) in ((32, 57, 48, 143), (48, 64, 64, 128), (64, 57, 96, 143),
#                                      (96, 57, 112, 128), (112, 57, 144, 143), (144, 64, 160, 143),
#                                      (160, 57, 176, 143))] + [
#         piece("wall", [(0, 0, 208, 32)], 32, fill=16, foot=32, side=side),
#     ]
# 
# 
# def ship_hidden_rooms():
#     """Six cabins, wider than the others (12 and 13 cells), the dark between
#     them beyond the rooms; a passage broken between the north-middle and
#     north-east cabins (row 3). Their writing desks, each with its chair
#     tucked in, are the Tidal's: its east column is the Tidal's piece found
#     again, its west column (taller there in the Tidal's cabin) their own."""
#     out = [piece("desk_%d_%d" % (x, y), [(x * 16, y * 16 + 2, x * 16 + 16, y * 16 + 31)], 10)
#            for (x, y) in ((22, 2), (40, 2), (40, 10))]
#     for i, (x0, n) in enumerate(((16, 12), (240, 13), (480, 13))):
#         gaps_n = [("e", 48, 64)] if i == 1 else [("w", 48, 64)] if i == 2 else []
#         out += ship_cabin("n%d" % i, x0, 0, 32, 112, side_gaps=gaps_n, cells=n)
#         out += ship_cabin("s%d" % i, x0, 128, 160, 240, cells=n)
#     return out
# 
# 
# # the deck's own greens and the shadows on it, seen between a railing's bars
# SHIP_DECK_SEE = ("acb494", "839473", "dedec5", "6a7b41")
# 
# 
# def ship_deck():
#     """The deck: its railings (the bars seen through, named as its edges -
#     the harbor's and the shipyard's railings share their tiles, and a deck
#     rail found there would take their pixels), the post at (7,4) - the
#     shipyard's pilaster with another top; the others, and the side rails,
#     are the shipyard's and the harbor's, found again - and the tall orange
#     stacks (the Aqua Hideout's cargo, drawn alike: two tubes to a cell,
#     banded at their feet), boxes 8 px deep with their drawing on them, the
#     two in the north-west running off the map's top edge. Its levels - the
#     hull, the cabins' fronts and the bridge, the stairs between them - stay
#     drawn: what stands on them is terrain."""
#     see = SHIP_DECK_SEE
#     rails = (("low_w", (0, 192, 208, 208)), ("low_e", (240, 192, 368, 208)),
#              ("mid_w", (48, 112, 160, 128)), ("mid_e", (192, 112, 224, 128)),
#              ("isle_n", (0, 48, 32, 64)), ("isle_s", (0, 112, 32, 128)),
#              ("bridge", (112, 48, 224, 64)), ("top", (144, 16, 192, 32)), ("east", (224, 80, 368, 96)))
#     stacks = ((80, 0, 96, 64, 56), (96, 0, 112, 80, 72), (256, 32, 272, 80, 40),
#               (272, 16, 288, 80, 56), (320, 32, 336, 80, 40))
#     return ([piece("edge_rail_" + n, [r], 12, through=True, leave=see) for n, r in rails]
#             + [piece("pilaster_7_4", [(112, 64, 128, 99)], 35, back=96, leave=see)]
#             + [piece("stack_%d" % (x0 // 16), [(x0, y0, x1, y1)], h)
#                for (x0, y0, x1, y1, h) in stacks])
# 
# 
# ABANDONED_SHIP_ROOMS = [
#     ("abandoned_ship_corridors_1f", "LAYOUT_ABANDONED_SHIP_CORRIDORS_1F", 0x203, ship_corridors_1f),
#     ("abandoned_ship_rooms_1f", "LAYOUT_ABANDONED_SHIP_ROOMS_1F", 0x238, ship_rooms_1f),
#     ("abandoned_ship_rooms2_1f", "LAYOUT_ABANDONED_SHIP_ROOMS2_1F", 0x238, ship_rooms2_1f),
#     ("abandoned_ship_corridors_b1f", "LAYOUT_ABANDONED_SHIP_CORRIDORS_B1F", 0x202, ship_corridors_b1f),
#     # three cabins in a row, the middle one's floor broken through to the
#     # water below (drawn)
#     ("abandoned_ship_rooms_b1f", "LAYOUT_ABANDONED_SHIP_ROOMS_B1F", 0x238,
#      lambda: sum((ship_cabin("c%d" % i, x0, 0, 32, 128) for i, x0 in enumerate((16, 160, 304))), [])),
#     # two cabins, a passage broken between them (row 4)
#     ("abandoned_ship_rooms2_b1f", "LAYOUT_ABANDONED_SHIP_ROOMS2_B1F", 0x238,
#      lambda: ship_cabin("w", 16, 0, 32, 128, side_gaps=[("e", 64, 80)])
#      + ship_cabin("e", 160, 0, 32, 128, side_gaps=[("w", 64, 80)])),
#     ("abandoned_ship_room_b1f", "LAYOUT_ABANDONED_SHIP_ROOM_B1F", 0x238,
#      lambda: ship_cabin("c", 16, 0, 32, 128)),
#     ("abandoned_ship_hidden_floor_corridors", "LAYOUT_ABANDONED_SHIP_HIDDEN_FLOOR_CORRIDORS", 0x202,
#      ship_hidden_corridors),
#     ("abandoned_ship_hidden_floor_rooms", "LAYOUT_ABANDONED_SHIP_HIDDEN_FLOOR_ROOMS", 0x238,
#      ship_hidden_rooms),
#     # the captain's office, in Stern's Shipyard's tiles: its model ship on
#     # its desk and its blueprint table are the shipyard's, found again; its
#     # back wall (the machines along it painted on) and the locker by the west
#     # wall its own
#     ("abandoned_ship_captains_office", "LAYOUT_ABANDONED_SHIP_CAPTAINS_OFFICE", 0x202,
#      lambda: [piece("locker", [(0, 47, 16, 80)], 20),
#               piece("wall", [(0, 0, 144, 32)], 32, fill=16, foot=32, side=(32, 0, 48, 32))]),
#     ("abandoned_ship_deck", "LAYOUT_ABANDONED_SHIP_DECK", 0x228, ship_deck),
#     # the flooded rooms the player dives to: their back walls (Underwater 2's
#     # hole through to Underwater 1 painted on); the breaches stay drawn
#     ("abandoned_ship_underwater1", "LAYOUT_ABANDONED_SHIP_UNDERWATER1", 0x2c9,
#      lambda: [piece("wall", [(0, 0, 128, 32)], 32, fill=16, foot=32, side=(16, 0, 32, 32))]),
#     ("abandoned_ship_underwater2", "LAYOUT_ABANDONED_SHIP_UNDERWATER2", 0x2cf,
#      lambda: [piece("wall", [(0, 0, 336, 32)], 32, fill=16, foot=32, side=(16, 0, 32, 32))]),
# ]
# SPECS += [{"name": n, "interior": {"layout": lid, "ground": [g], "pieces": own_shell(f())}}
#           for (n, lid, g, f) in ABANDONED_SHIP_ROOMS]
# 
# 
# 
# # The Aqua Hideout (#179), in the Facility tiles of Stern's Shipyard and the
# # harbor: its machines, desks, capsules, bins and crates are theirs, found
# # again (reuse_pieces). Its own: the partitions between its rooms - their
# # white tops and grey faces, 23 px, a piece to each rectangle of them, the
# # floor cut away round them (`leave`, as Sootopolis's gym) - the back walls,
# # the same partition with its top above the map's edge, and the railings
# # round its pools and channels: the long ones a cell deep, the side ones
# # half a cell, the floor and the water seen between their bars. The water,
# # its rock banks and the steps down into it stay drawn. Each floor's map:
# # `#` partition, `-` a long railing, `[` and `]` the west and east side
# # railings.
# 
# AQUA_TANKS = {"1F": ((2, 16), (24, 19), (2, 23), (24, 24)), "B2F": ((17, 7), (21, 8), (25, 8), (28, 8))}
# AQUA_FLOOR = ("acb494", "839473", "dedec5", "6a7b41", "8bb4ac", "a4cdbd", "9c8b94", "628b83", "739c8b")
# AQUA_SEE = AQUA_FLOOR + ("526ad5", "29418b", "39529c", "6a83d5", "acc5e6", "8ba4de")
# AQUA_MAPS = {
#     "1F": """
# .....######################.
# .....#################.####.
# .#####....................#.
# .#####....................#.
# .#........................#.
# .#......------------......#.
# .#......[..........]......#.
# .#......[..........]......#.
# .#......------------......#.
# .#........................#.
# .#........................#.
# .#...--------..--------...#.
# .#...[................]...#.
# .#...[................]...#.
# .#...[................]...#.
# .#...[................]...#.
# .#...-................-...#.
# .#........................#.
# .#........................#.
# .#...-................-...#.
# .#...[................]...#.
# .#...[................]...#.
# .#...[................]...#.
# .#...[................]...#.
# .#...-................-...#.
# .#........................#.
# .#........................#.
# .#........................#.
# .#........................#.
# ............................
# """,
#     "B1F": """
# .......###########################......###########
# .......#####.#####.##########.####......###########
# ########......#..........#.......#......#.........#
# ###.####......#..........#.......#......#.........#
# #.............#..........#.......#......#.........#
# #.............#..........#.......#......#.........#
# #.............####################......#---------#
# #.............####################......#[.......]#
# #.............#..........#.......#......#---------#
# #.............#..........#.......#......#.........#
# #.............#..........#.......#......#---------#
# #.............#..........#.......#......#[.......]#
# ##########################.......#......#---------#
# ##########################.......#......#.........#
# #........................#########......#---------#
# #........................#########......#[.......]#
# #---------------.................#......#---------#
# #[.............].................#......#.........#
# #[.............].................#......#.........#
# #---------------.................#......###########
# #................................#......###########
# #................................#.................
# ##################################.................
# ##################################.................
# """,
#     "B2F": """
# ......########################...#
# ......######.#####.###############
# #######.......#..................#
# ###.###.......#..................#
# #.....#.......#..................#
# #.....#.......#..................#
# #.....#.......#..................#
# #.....#.......#..................#
# #.....#.......#..................#
# #.....#.......#..................#
# ###############..................#
# ###############..................#
# #.............#..................#
# #.............#..................#
# #.............#.........##########
# #-------------#.........##########
# #..............---------.........#
# #......................].........#
# #......................-.........#
# #................................#
# #......................-.........#
# #......................].........#
# #......................-##########
# #-----------------------##########
# """,
# }
# 
# 
# def aqua_hideout(floor):
#     rows = AQUA_MAPS[floor].strip("\n").split("\n")
#     at = lambda ch: [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == ch]
#     out = rect_pieces("partition", runs_of(at("#")), 23, leave=AQUA_FLOOR)
#     longs = run_rects(runs_of(at("-")))
#     # a side railing's long faces, which the drawing never shows: the bars of
#     # the floor's first long railing
#     x0, y0 = longs[0][0], longs[0][1]
#     bars = (x0 + 2, y0, x0 + 14, y0 + 8)
#     out += [piece("edge_rail_%d_%d" % (a // 16, b // 16), [(a, b, c, d)], 12, through=True, leave=AQUA_SEE)
#             for (a, b, c, d) in longs]
#     # a west side railing two cells long or more is the harbor's or the
#     # shipyard's, found again (theirs share its tiles): those single cells
#     # long are the floor's own, and the east ones (mirrored) all are
#     for ch, dx in (("[", 0), ("]", 8)):
#         out += [piece("edge_rail_%s_%d_%d" % ("w" if ch == "[" else "e", a // 16, b // 16),
#                       [(a + dx, b, a + dx + 8, d)], 12, through=True, leave=AQUA_SEE, side=bars)
#                 for (a, b, c, d) in run_rects(runs_of(at(ch))) if ch == "]" or d - b == 16]
#     # the tanks with pipes and a control panel along the walls, each floor's
#     # own (named as blocks: drawn alike, found from one floor in the other
#     # they would stand twice)
#     # (Wally's Journey, Project QA - Change 13: Brennan "fix model" on the tanks - their sides a stretch of the
#     # front's dark outline pulled across; now their casing. AQUA_OLD_PROPS=1: as before)
#     old = bool(os.environ.get("AQUA_OLD_PROPS"))
#     out += [piece("block_tank_%d_%d" % (x, y), [(x * 16, y * 16, x * 16 + 32, y * 16 + 32)], 20,
#                   leave=AQUA_FLOOR, **({} if old else {"side": "plain"}))
#             for (x, y) in AQUA_TANKS.get(floor, ())]
#     if not old:
#         out += aqua_props(floor)
#     return out
# 
# 
# # Wally's Journey, Project QA - Change 13 (Brennan's red boxes on the Aqua Hideout: "needs to be 3D" on the orange
# # containers, the computers along the walls, the stools, the bins, the chairs, the glass cases, the TV and its table,
# # the sofa and the boat model - all lay flat on the floor, painted). Each its own box (side "plain"), found by its
# # pixels inside the cells of its kind; the containers each 8 px wide column, one box to each run ending at its
# # vents (its front, 8 px). (metatiles, height, extra leave colours)
# AQUA_PROP_KINDS = [
#     ({0x230, 0x231, 0x232, 0x238, 0x239, 0x23a}, 16, ("8b94a4", "dedede", "6a7b7b")),   # computers at the walls
#     ({0x21d}, 5, ()),                                    # stools
#     ({0x205}, 12, ()),                                   # bins
#     ({0x3e8, 0x3e9}, 10, ()),                            # chairs
#     ({0x3e3, 0x3ea}, 14, ("8b94a4",)),                   # glass cases
#     ({0x3f3, 0x3f4, 0x3c3, 0x3c5, 0x3fb, 0x3fc}, 8, ()),  # the TV on its table
#     ({0x3f5, 0x3fd, 0x3fa}, 9, ()),                      # the sofa
#     ({0x216, 0x217, 0x20e, 0x20f}, 7, ("8b94a4", "dedede", "6a7b7b")),  # the boat model
# ]
# AQUA_CONTAINERS = {0x21f, 0x227, 0x22f, 0x237}
# 
# 
# def aqua_props(floor):
#     lay = LayoutArt("LAYOUT_AQUA_HIDEOUT_%s" % floor)
#     cache = {}
# 
#     def px(x, y):
#         m = lay.metatile(x // 16, y // 16)
#         if m not in cache:
#             cache[m] = lay.cell_image(m).convert("RGB").load()
#         return "%02x%02x%02x" % cache[m][x % 16, y % 16]
#     out = []
#     for k, (ms, h, more) in enumerate(AQUA_PROP_KINDS):
#         leave = set(AQUA_FLOOR) | set(more)
#         own = {(x, y) for cy in range(lay.h) for cx in range(lay.w) if lay.metatile(cx, cy) in ms
#                for y in range(cy * 16, cy * 16 + 16) for x in range(cx * 16, cx * 16 + 16)
#                if px(x, y) not in leave}
#         done = set()
#         for st in sorted(own, key=lambda q: (q[1], q[0])):
#             if st in done:
#                 continue
#             comp, todo = [], [st]
#             done.add(st)
#             while todo:
#                 q = todo.pop()
#                 comp.append(q)
#                 for nq in ((q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)):
#                     if nq in own and nq not in done:
#                         done.add(nq)
#                         todo.append(nq)
#             if len(comp) < 20:
#                 continue
#             x0 = min(q[0] for q in comp); x1 = max(q[0] for q in comp) + 1
#             y0 = min(q[1] for q in comp); y1 = max(q[1] for q in comp) + 1
#             out.append(piece("prop_aq%d_%d_%d" % (k, x0, y0), [(x0, y0, x1, y1)], min(h, y1 - y0 - 2),
#                              leave=tuple(leave), side="plain"))
#     # the containers: each 8 px column, cut after each block of vents
#     cols = {}
#     for cy in range(lay.h):
#         for cx in range(lay.w):
#             if lay.metatile(cx, cy) in AQUA_CONTAINERS:
#                 for half in (0, 1):
#                     cols.setdefault(cx * 2 + half, set()).add(cy)
#     for hx, cys in sorted(cols.items()):
#         x0 = hx * 8
#         ys = [y for cy in sorted(cys) for y in range(cy * 16, cy * 16 + 16)
#               if any(px(x, y) not in AQUA_FLOOR for x in range(x0 + 2, x0 + 6))]
#         if not ys:
#             continue
#         # runs of drawn rows
#         runs, a, b = [], ys[0], ys[0]
#         for y in ys[1:]:
#             if y == b + 1:
#                 b = y
#             else:
#                 runs.append((a, b + 1)); a = b = y
#         runs.append((a, b + 1))
#         for (ra, rb) in runs:
#             vents = [y for y in range(ra, rb) if px(x0 + 3, y) == "835a31"]
#             ends, start = [], ra
#             k = 0
#             while k < len(vents):
#                 j = k
#                 while j + 1 < len(vents) and vents[j + 1] - vents[j] <= 4:
#                     j += 1
#                 ends.append(min(rb, vents[j] + 2))
#                 k = j + 1
#             if not ends or ends[-1] < rb - 3:
#                 ends.append(rb)
#             for e in ends:
#                 if e - start >= 10:
#                     out.append(piece("prop_box_%d_%d" % (x0, start), [(x0, start, x0 + 8, e)], 8,
#                                      leave=AQUA_FLOOR, side="plain"))
#                 start = e
#     return out
# 
# 
# SPECS += [{"name": "aqua_hideout_%s" % f.lower(),
#            "interior": {"layout": "LAYOUT_AQUA_HIDEOUT_%s" % f, "ground": [0x228],
#                         "pieces": own_shell(aqua_hideout(f))}}
#           for f in ("1F", "B1F", "B2F")]
# 
# 
# # The Magma Hideout (#179): a cave, its rock walls and lava the cave's own
# # (#179 asks whether they're the mountains' work), and the machines in it -
# # seven kinds, each modelled in the room that has fewest of it and found
# # again in the others (reuse_pieces): on 3F 2R the consoles with a dish on
# # top, the cream tank and the drills boring into the rock, on 3F 3R the
# # domed robot, on 2F 1R the tall capsule and the console under a dish (4F's
# # small dish boxes are the same, found again), and on 4F, the only floor
# # with them, the drills standing on the floor. The cave floor round them
# # cut away (`leave`).
# 
# MAGMA_FLOOR = ("d59c8b", "bd8373", "9c6252")
# MAGMA_MACHINES = {
#     "3F_2R": [("console", 3, 6, 2, 3, 24), ("console", 5, 6, 2, 3, 24), ("tank", 20, 3, 2, 3, 30),
#               ("drill", 7, 1, 2, 2, 16), ("drill", 9, 1, 2, 2, 16), ("drill", 11, 1, 2, 2, 16)],
#     "3F_3R": [("robot", 18, 20, 2, 2, 16)],
#     "2F_1R": [("capsule", 16, 16, 2, 3, 32), ("dish_console", 14, 16, 2, 3, 24)],
#     "4F": [("drill_floor", 12, 2, 2, 2, 16), ("drill_floor", 14, 2, 2, 2, 16), ("drill_floor", 9, 3, 2, 2, 16),
#            ("drill_floor", 47, 14, 2, 2, 16)],
# }
# SPECS += [{"name": "magma_hideout_%s" % f.lower(),
#            "interior": {"layout": "LAYOUT_MAGMA_HIDEOUT_%s" % f, "ground": [0x3a2],
#                         "pieces": [piece("%s_%d_%d" % (k, x, y), [(x * 16, y * 16, (x + w) * 16, (y + h) * 16)],
#                                          ht, leave=MAGMA_FLOOR)
#                                    for (k, x, y, w, h, ht) in machines]}}
#           for f, machines in MAGMA_MACHINES.items()]
# def frontier_terminal(name, x0, y0, leave):
#     """Wally's Journey PC (Project QA - Change 13, Brennan "needs fixed" / "weird box" on the Pike's and the Palace's
#     glass terminals): the terminal on its post (16 x 28 from (x0, y0)) stood as a flat card. Now its screen a block
#     5 px deep and 14 tall on a post 7 px tall, each reading its own rows of the drawing (WJ_FLAT_TERMINALS=1: the
#     card)."""
#     if os.environ.get("WJ_FLAT_TERMINALS"):
#         return piece(name, [(x0, y0, x0 + 16, y0 + 28)], 28, card=True, leave=leave)
#     return piece(name, [(x0, y0, x0 + 16, y0 + 28)], 21, leave=leave,
#                  plan=[("head", [(x0, y0 + 21), (x0 + 16, y0 + 21), (x0 + 16, y0 + 26), (x0, y0 + 26)], 7, 21,
#                         (x0 + 2, x0 + 14, y0 + 19)),
#                        ("post", [(x0 + 5, y0 + 22), (x0 + 11, y0 + 22), (x0 + 11, y0 + 27), (x0 + 5, y0 + 27)], 0, 7,
#                         (x0 + 6, x0 + 10, y0 + 27))])
# 
