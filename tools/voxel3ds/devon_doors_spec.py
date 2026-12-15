# Wally's Journey PC (Change 13, 2026-12-15): the Devon Corporation's wide stair doorways. In voxel_building_specs.py,
# stair_room() takes a door as (fx0, fx1, ox0, ox1, lintel) as well as a cell; STAIR_ROOMS' Devon 2F/3F entries:
#   2F: ((24, 56, 27, 53, 11), (216, 248, 219, 245, 11)); 3F: ((24, 56, 27, 53, 11),)  (DEVON_OLD_DOORS=1: cells)
#         if isinstance(door, tuple):
#             # (Wally's Journey PC, Project QA - Change 13: Brennan "this looks weird" / "back wall needs fixed" at
#             # the Devon Corporation's stairs: their doorways are drawn 26 px wide (frame x0..x1, opening ox0..ox1
#             # under a lintel to row `lin`), not one cell - a one-cell recess left a dark wedge in the drawn opening)
#             fx0, fx1, ox0, ox1, lin = door
#             wall += [(x, 0, ox0, 32), (ox0, 0, ox1, lin)]
#             pieces.append(stairwell("stairwell_%d" % ox0, ox0, ox1, 32, lin, 32 - lin,
#                                     (ox0 + 1, lin + 1, ox1 - 1, 26), 0))
#             x = ox1
#             continue
