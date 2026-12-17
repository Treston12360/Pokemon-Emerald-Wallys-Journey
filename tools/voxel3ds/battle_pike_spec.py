"""Wally's Journey, Project QA - Change 13: the Battle Pike's spec, as in the generator
(3ds_port/scripts/voxel_building_specs.py, battle_pike()) - an excerpt kept here so the change can be made again.
The spec entry "battle_pike" (layout LAYOUT_BATTLE_FRONTIER_OUTSIDE_WEST, rect (40, 17, 5, 13), lod (8, 8, 3)) is
unchanged. Build: gen_voxel_buildings.py --only battle_pike --output X.bin, then
tools/voxel3ds/splice_merge.py pc_data/voxel/buildings.bin X.bin OUT 265 40 17 --replace.
"""
import os  # noqa: F401  (the generator's module imports)

# The Battle Pike's Seviper (art 80x208): its tail the drawing's rows above
# 58 and its root's east edge down to row 74 (pike_tail), a blade standing
# up out of its back at z PIKE_TAIL_Z
PIKE_TAIL_ROWS = 74
PIKE_TAIL_Z = 132
PIKE_STAIR_TOP = 168   # the mouth's flight: rows 168-207 (battle_pike)
# its steps' columns: the flight's middle, on the head's grid of 8 (the drawing's flight is 31-48 with its red
# edges, which stay the head's)
PIKE_STAIR_U0, PIKE_STAIR_U1 = 32, 48


def pike_tail(u, v):
    return v < 59 or (u >= 60 and v < PIKE_TAIL_ROWS)


def battle_pike_volume():
    """The Seviper's head and body, lying on the ground, round domes fitted
    to the drawing's outline (where a dome stood higher than the outline,
    the 45-degree cut left its sides as faces edge-on to the view): the
    body 80 high on z 94-206, x 14-66, the yellow plates down its back; the
    head wider and lower before it, 56 high on z 144-208, x 6-74, its front
    the open mouth (the door) and its top the eyes; the yellow fins along
    its sides, low humps against it."""
    vol = Volume()
    vol.dome(40, 150, 32, 60, 86, p=3.0)
    vol.dome(40, 176, 34, 32, 56, p=3.0)
    for (x, z, h) in ((8, 104, 30), (72, 104, 30), (9, 128, 26), (71, 128, 26), (9, 152, 26),
                      (71, 152, 26)):
        vol.dome(x, z, 9, 12, h)
    return vol


class Blade:
    """A flat thing standing up across the plan (the Seviper's tail): a card
    at depth `z` facing the view, over columns u0-u1 from `y0` up to `y1`, its
    drawing projected and read `voff` rows down, where its own pixels lie
    alone (the transparency there cuts its outline). Two faces, back to
    back: from behind it shows the same drawing, not nothing."""

    def __init__(self, name, u0, u1, z, y0, y1, voff):
        self.name, self.u0, self.u1, self.z, self.voff = name, u0, u1, z, voff
        self.y0, self.y1 = y0, y1

    def emit(self, mesh):
        z, o = self.z, self.voff
        quad = [(self.u0, self.y0), (self.u1, self.y0), (self.u1, self.y1), (self.u0, self.y1)]
        front = [(x, y, z, x, z - y + o) for (x, y) in quad]
        mesh.poly(front, SHADE_ART, self.name + ".card")
        mesh.poly(front[::-1], SHADE_ART, self.name + ".card")


def battle_pike(art):
    """The Battle Pike: the head and body a height field over its plan
    (battle_pike_volume), the drawing cut out of it; the tail a Blade at
    PIKE_TAIL_Z, its pixels laid alone below the texture's bands."""
    H, W = art.size[1], art.size[0]
    tex = Mound.with_ring(art, ())
    tex, band = own_bands(tex, H, {"body": lambda u, v: not pike_tail(u, v)})
    out = Image.new("RGBA", (W, tex.size[1] + PIKE_TAIL_ROWS), (0, 0, 0, 0))
    out.paste(tex, (0, 0))
    apx, opx = art.load(), out.load()
    mine = [(u, v) for v in range(PIKE_TAIL_ROWS) for u in range(W)
            if apx[u, v][3] >= 128 and pike_tail(u, v)]
    for (u, v) in mine:
        opx[u, tex.size[1] + v] = apx[u, v]
    cols = [u for (u, v) in mine]
    top = min(v for (u, v) in mine)
    # Wally's Journey, Project QA - Change 13 (Brennan, Change 12 BattleFrontier_OutsideWest_03 box 3, "needs to be 3D
    # stairs"): the flight up into the mouth (columns 31-48, rows 168-207: ten steps of 4 rows) was drawn on the
    # head's slope. It stands as real steps, each 2 px high and 2 deep (its front and tread 2 rows each, as drawn),
    # standing out of the head's slope. PIKE_FLAT_STAIRS=1: drawn on the head, as before.
    steps = not os.environ.get("PIKE_FLAT_STAIRS")
    # (the head stood its mouth nearly upright where the flight is drawn - its dome 37 px high 8 px from its foot - and
    # the steps were inside it: over the flight's columns the head is cut down to the line through the steps' inner
    # corners (y = 208 - z), from z 186 (the top step's back) forward - from z 160 its top over the eyes went too,
    # a pale band down the head. Masking the flight out of the head, or hollowing only its lower part,
    # left the head's height standing in front of the steps: a height field has no overhang)
    vol = battle_pike_volume()
    if steps:
        vol.holes.append(lambda x, y, z: PIKE_STAIR_U0 <= x <= PIKE_STAIR_U1 and z >= 186 and y > 208.5 - z)
    body = HeightSolid("pike", out, H, vol, depth=(0.0, 208.0), step=2,
                       mirror_z=150.0, cell=2, tol=1, mask=pike_tail, band=band["body"], side=(30, 36, 112))
    blade = Blade("pike_tail", min(cols), max(cols) + 1, PIKE_TAIL_Z, PIKE_TAIL_Z - PIKE_TAIL_ROWS,
                  PIKE_TAIL_Z - top, tex.size[1])
    parts = [body, blade]
    if steps:
        for k in range((208 - PIKE_STAIR_TOP) // 4):
            zf = 208 - 2 * k
            parts.append(PlanPrism("pike_step%d" % k, [(PIKE_STAIR_U0, zf - 2), (PIKE_STAIR_U1, zf - 2),
                                                        (PIKE_STAIR_U1, zf), (PIKE_STAIR_U0, zf)], 0,
                                   2 * (k + 1), (PIKE_STAIR_U0, PIKE_STAIR_U0 + 1, 207)))
    return parts, out


