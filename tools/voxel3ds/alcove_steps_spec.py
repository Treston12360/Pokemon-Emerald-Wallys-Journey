# Wally's Journey PC (Change 13, 2026-12-15): steps in a doorway's recess (Cove Lily Motel 1F). Paste alcove_steps
# before stair_room() in voxel_building_specs.py; PLAIN_FURNITURE['LAYOUT_LILYCOVE_CITY_COVE_LILY_MOTEL_1F'] adds
# alcove_steps('motel_1f', 33, 47, 32, back=13) to its low table (MOTEL_FLAT_STAIRS=1: without).
# def alcove_steps(tag, x0, x1, foot, steps=3, rise=3, tread=2, back=None):
#     """Wally's Journey PC (Project QA - Change 13, Brennan "stairs look weird" at the Cove Lily Motel; as Mt. Pyre's
#     mt_pyre_steps, tools/voxel3ds/mt_pyre_grave_spec.py): the flight drawn in a doorway's recess (x0..x1, its bottom
#     on row `foot`) stood as real steps - each a slab `rise` px tall, its front the drawing's dark band, its top
#     (`tread` deep) the light one, so the 45-degree view of them is the drawing row for row; `back` the recess's back,
#     where the top step's top runs to."""
#     back = foot - steps * tread if back is None else back
#     return [piece("steps_%s" % tag, [(x0, foot - steps * (rise + tread), x1, foot)], steps * rise,
#                   plan=[("step%d" % k, [(x0, back), (x1, back), (x1, foot - k * tread), (x0, foot - k * tread)],
#                          k * rise, (k + 1) * rise, (x0, x1, foot)) for k in range(steps)])]
