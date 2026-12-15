# Excerpt of 3ds_port/scripts/voxel_building_specs.py flower_shop_room() (Project QA - Change 13), the pieces added
# for Brennan's Change 12 boxes on Route104_PrettyPetalFlowerShop ("desk needs fixed", "pillars need fixed").
# Generated with: gen_voxel_buildings.py --only flower_shop_room --output donor.bin, then
# splice_buildings.py --layout pc_data/voxel/buildings.bin donor.bin OUT 117 (layout 117).
#
#        piece("counter", [(16, 33, 32, 96)], 12, leave=fl, against=32,
#              plan=[(16, 45), (32, 45), (32, 88), (26, 96), (16, 96)]),
#        piece("counter_shelf", [(0, 71, 16, 92)], 12, leave=fl, solid=True, legs=6),
#        piece("pillar_c", [(81, 3, 96, 40)], 31, leave=SHOP_WALL + fl, back=32, side="plain"),
#        piece("pillar_w", [(0, 3, 8, 40)], 31, leave=SHOP_WALL + fl, back=32, side="plain"),
#        piece("pillar_e", [(232, 3, 240, 40)], 31, leave=SHOP_WALL + fl, back=32, side="plain"),
