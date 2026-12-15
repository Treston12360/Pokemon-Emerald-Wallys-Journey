# Excerpts of 3ds_port/scripts/voxel_building_specs.py (Project QA - Change 13). Full gen_voxel_buildings.py run, then
# splice_buildings.py --layout for layouts 66, 107, 97, 309 (the sofa, found tile for tile there) and 105 (the lobby).
#
# dewford_hall(): the white piece is a sofa (Brennan's Dewford Hall "chair needs fixed", Fan Club "need fixes"), was
#     piece("bath", [(226, 104, 256, 128)], 12, leave=fl, solid=True)
#   now
#     piece("sofa_seat", [(225, 112, 255, 127)], 7, leave=fl, solid=True, legs=3),
#     piece("sofa_back", [(225, 104, 255, 112)], 5, base=7, leave=fl, solid=True),
#
# contest_lobby(): the counter's flaps (Brennan's Contest Lobby "fix this" x2), shut while the cell holds the shut flap
#     piece("flap_w", [(192, 44, 208, 62)], 10, leave=LOBBY_FLOOR + LOBBY_CURTAIN,
#           plan=[(192, 54), (208, 54), (208, 63), (192, 63)], when=(12, 3, 0x2D9)),
#     piece("flap_e", [(272, 44, 288, 62)], 10, leave=LOBBY_FLOOR + LOBBY_CURTAIN,
#           plan=[(272, 54), (288, 54), (288, 63), (272, 63)], when=(17, 3, 0x2D9)),
