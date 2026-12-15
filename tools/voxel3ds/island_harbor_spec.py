# Wally's Journey PC (Change 13, 2026-12-15): the island harbour room (LAYOUT_ISLAND_HARBOR).
# Not run on its own: paste ISLAND_HARBOR_BARS and island_harbor() into 3ds_port/scripts/voxel_building_specs.py
# after harbor(), and the spec entry into SPECS before "shipyard_1f" (see README.md here).

# Wally's Journey PC (Change 13): the island harbour (Birth Island's and Navel
# Rock's, LAYOUT_ISLAND_HARBOR, 17 x 13 cells) had no room model: the engine's
# own walls stood its pillars with their bases flat on the floor and its south
# railing with its top rail left lying on the sea behind it (Brennan: "pillars
# bottoms are wrong", "fence here is messed up"). The Harbor's kit: the wall
# along the back, a pillar at each end standing on its base (row 3), the railing
# round the floor and its two jogs down to the landing, the railing along the
# south edge - the floor and the sea seen between their bars.
ISLAND_HARBOR_BARS = (8, 67, 40, 74)


def island_harbor():
    see = HARBOR_SEE
    return [
        piece("pillar_w", [(0, 16, 16, 56)], 32),
        piece("pillar_e", [(256, 16, 272, 56)], 32),
        piece("rail_nw", [(0, 64, 88, 80)], 15, through=True, leave=see),
        piece("rail_ne", [(184, 64, 272, 80)], 15, through=True, leave=see),
        piece("rail_sw", [(80, 80, 120, 96)], 15, through=True, leave=see, side=ISLAND_HARBOR_BARS),
        piece("rail_se", [(152, 80, 192, 96)], 15, through=True, leave=see, side=ISLAND_HARBOR_BARS),
        piece("rail_s", [(0, 192, 272, 208)], 15, through=True, leave=see),
        piece("wall", [(0, 0, 272, 48)], 32, fill=16, foot=48, side=(32, 16, 48, 48)),
    ]


ISLAND_HARBOR_SPEC = \
    {
        # Wally's Journey PC: Birth Island's / Navel Rock's harbour (island_harbor)
        "name": "island_harbor",
        "interior": {"layout": "LAYOUT_ISLAND_HARBOR", "ground": [0x3a1, 0x3a0],
                     "pieces": own_shell(island_harbor())},
    }
