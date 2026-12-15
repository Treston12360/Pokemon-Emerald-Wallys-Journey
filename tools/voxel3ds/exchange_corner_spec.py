# Wally's Journey PC (Change 13, 2026-12-15): the Battle Frontier Exchange Service Corner's room model (layout 398).
# Paste EXCHANGE_FLOOR and exchange_corner() into voxel_building_specs.py, and the SPECS entry before "shipyard_1f":
#   {"name": "exchange_corner", "interior": {"layout": "LAYOUT_BATTLE_FRONTIER_EXCHANGE_SERVICE_CORNER",
#    "ground": [0x3b9], "pieces": own_shell(exchange_corner())}},
# EXCHANGE_FLOOR = ("00b4ff", "73deff", "0073ff", "0052de")
# 
# 
# def exchange_corner():
#     side = (16, 0, 32, 32)
#     fl = EXCHANGE_FLOOR
#     sofas = []
#     for k, (y0, y1) in enumerate(((48, 94), (112, 144))):
#         sofas += [piece("sofa_%d_back" % k, [(1, y0, 5, y1)], 12, leave=fl, solid=True),
#                   piece("sofa_%d_seat" % k, [(5, y0 + 4, 14, y1)], 6, leave=fl, solid=True)]
#     return sofas + [
#         piece("counter", [(48, 40, 192, 112)], 9, leave=fl,
#               plan=[(50, 49), (62, 49), (62, 103), (178, 103), (178, 49), (190, 49), (190, 111), (50, 111)]),
#         piece("terminal", [(224, 8, 240, 40)], 24, leave=fl, back=32),
#         piece("wall", [(0, 0, 224, 32)], 32, fill=16, foot=32, side=side),
#         piece("side_w", [], 32, side=side, walls=[((0, 176), (0, 32))]),
#         piece("side_e", [], 32, side=side, walls=[((240, 32), (240, 176))]),
#     ]
