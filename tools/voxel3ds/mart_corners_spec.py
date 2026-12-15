# Excerpt of 3ds_port/scripts/voxel_building_specs.py MART (Project QA - Change 13, Brennan's Change 12 Battle
# Frontier Mart "corner needs fixed" x2): the back corners follow the drawn chamfer (5 px across, the wall's 32 tall).
# Generated with the full gen_voxel_buildings.py run, then splice_buildings.py --layout ... 63 (LAYOUT_MART).
#
#    facet("corner_w", (0, 5, 37), (5, 0, 32), 32, walls=[((0, 128), (0, 37))],
#          side=MART_WALL_SIDE, cells=[(0, 7)]),
#    facet("corner_e", (171, 0, 32), (176, 5, 37), 32, walls=[((176, 37), (176, 128))],
#          side=MART_WALL_SIDE, cells=[(10, 7)]),
#    piece("wall", [(5, 0, 171, 32)], 32, fill=16, side=MART_WALL_SIDE),
#
# (was: corner_w (0, 6, 40)-(7, -1, 33) 34 tall, corner_e (169, -1, 33)-(176, 6, 40), wall (7, 0, 169, 32))
