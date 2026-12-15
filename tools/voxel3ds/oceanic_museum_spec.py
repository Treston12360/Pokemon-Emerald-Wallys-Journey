# Wally's Journey PC (Change 13, 2026-12-15): Slateport's Oceanic Museum 1F room model (layout 86 had none).
# Paste OCEANIC_FLOOR and oceanic_museum_1f() into voxel_building_specs.py (round_plan: frontier_terminal_spec.py), and
# the SPECS entry before "shipyard_1f":
#   {"name": "oceanic_museum_1f", "interior": {"layout": "LAYOUT_SLATEPORT_CITY_OCEANIC_MUSEUM_1F", "ground": [0x201],
#                                              "pieces": own_shell(oceanic_museum_1f())}},
# OCEANIC_FLOOR = ("4aa4a4", "7bbdb4", "a4d5c5", "006a73", "208b94")
# 
# 
# def oceanic_museum_1f():
#     side = (224, 0, 240, 32)
#     fl = OCEANIC_FLOOR
# 
#     def counter(name, x0):
#         return piece(name, [(x0, 94, x0 + 64, 142)], 8, leave=fl,
#                      plan=[(x0, 102), (x0 + 64, 102), (x0 + 64, 142), (x0 + 48, 142), (x0 + 48, 120),
#                            (x0 + 16, 120), (x0 + 16, 142), (x0, 142)])
#     return [
#         piece("tank_w", [(144, 0, 168, 38)], 30, leave=fl, plan=round_plan(156, 34, 12.0, 4.0)),
#         piece("tank_e", [(192, 0, 216, 38)], 30, leave=fl, plan=round_plan(204, 34, 12.0, 4.0)),
#         piece("case_round_n", [(32, 48, 48, 80)], 23, leave=fl, plan=round_plan(40, 75, 7.5, 4.0)),
#         piece("case_round_s", [(32, 96, 48, 128)], 23, leave=fl, plan=round_plan(40, 123, 7.5, 4.0)),
#         piece("glass_ne", [(240, 54, 256, 80)], 18, leave=fl),
#         piece("glass_e1", [(288, 54, 304, 80)], 18, leave=fl),
#         piece("glass_e2", [(288, 102, 304, 128)], 18, leave=fl),
#         counter("counter_w", 80),
#         counter("counter_e", 176),
#         piece("wall", [(0, 0, 320, 32)], 32, fill=16, foot=32, side=side),
#         piece("side_w", [], 32, side=side, walls=[((0, 144), (0, 32))]),
#         piece("side_e", [], 32, side=side, walls=[((320, 32), (320, 144))]),
#     ]
