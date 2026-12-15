# Wally's Journey PC (Change 13, 2026-12-15): Birth Island's / Navel Rock's ferry terminal model.
# Not run on its own: paste the function into 3ds_port/scripts/voxel_building_specs.py before
# `SPECS = [`, and the two spec entries at the top of SPECS (see README.md here).

def ferry_terminal():
    """Wally's Journey PC (Change 13, Brennan's boxes "needs to be 3D" on Birth
    Island's and Navel Rock's exteriors): the ferry terminal at the end of the
    pier (rect 7 x 5 cells, 112 x 80 px; Dewford metatiles 0x352-0x377) had no
    model and lay flat on the sea. Read off the drawing:

        the hall x 16-96, its front wall standing on row 79, 25 px tall (the
        windows from row 54), its corrugated roof drawn back to row 8 - a
        lean-to rising to the back (z 79 -> 40, 25 -> 32 px);
        two steel trestles each side (x 0-16 and 96-112), their tops drawn
        rows 16-30 and 48-62, their fronts 12 px tall standing on rows 42, 74.

    Every face the view sees reads the drawing projected; the ends and backs
    are dressed with a strip of the hall's wall / a trestle's front."""
    hall = SectionPrism("hall", [(79, 0), (79, 25), (40, 32), (40, 0)], 16, 96, (20, 30, 79))
    parts = [hall]
    for x0 in (0, 96):
        for foot in (42, 74):
            parts.append(PlanPrism("trestle", [(x0, foot - 14), (x0 + 16, foot - 14), (x0 + 16, foot), (x0, foot)],
                                   0, 12, (x0 + 4, x0 + 10, foot)))
    return parts


FERRY_TERMINAL_SPECS = [
    {
        # Wally's Journey PC: the ferry terminal at the end of Birth Island's /
        # Navel Rock's pier (ferry_terminal); the pier's end above it stays drawn
        "name": "ferry_terminal_birth",
        "layout": "LAYOUT_BIRTH_ISLAND_EXTERIOR",
        "rect": (12, 24, 7, 5),
        "ground": [0x170],
        "ground_px": True,
        "keep": [(0, 8, 112, 80)],
        "parts_art": flat(ferry_terminal),
        "exact": [(0, 8, 112, 80)],
    },
    {
        "name": "ferry_terminal_navel",
        "layout": "LAYOUT_NAVEL_ROCK_EXTERIOR",
        "rect": (7, 18, 7, 5),
        "ground": [0x170],
        "ground_px": True,
        "keep": [(0, 8, 112, 80)],
        "parts_art": flat(ferry_terminal),
        "exact": [(0, 8, 112, 80)],
    },
]
