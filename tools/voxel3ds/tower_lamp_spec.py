# Wally's Journey PC (Change 13, 2026-12-15): the Battle Tower's lamps round. Paste into voxel_building_specs.py,
# replacing tower_battle_room() (the lamp pieces take plan=tower_lamp_plan(x, y)).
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
# def tower_battle_room():
#     # the four lamps in its corners, 16 px tall (Wally's Journey PC: round, tower_lamp_plan; WJ_TOWER_BOX_LAMPS=1
#     # the boxes as before)
#     box = bool(os.environ.get("WJ_TOWER_BOX_LAMPS"))
#     return [piece("lamp_%d_%d" % (x, y), [(x * 16, y * 16 - 8, x * 16 + 16, y * 16 + 16)], 16,
#                   **({} if box else {"plan": tower_lamp_plan(x, y)}))
#             for (x, y) in ((0, 2), (9, 2), (0, 8), (9, 8))] + room_shell(160, 144, 32)
