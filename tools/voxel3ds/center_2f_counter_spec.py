# Excerpt of 3ds_port/scripts/voxel_building_specs.py POKEMON_CENTER_2F (Project QA - Change 13, Brennan's Change 12
# Dewford Center 2F "black spot"): the counter's stretch behind the first terminal starts at x 62 (its west end's
# outline and shading, over the terminal), not 64. Full gen_voxel_buildings.py run, then
# splice_buildings.py --layout ... 62 (LAYOUT_POKEMON_CENTER_2F, every Center's upper floor).
#
#    piece("counter", [(0, 40, 48, 63), (62, 40, 80, 63), (96, 40, 128, 63),
#                      (160, 40, 192, 63), (208, 40, 218, 63)], 9, fill=1, back=48),
