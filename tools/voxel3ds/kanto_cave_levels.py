#!/usr/bin/env python3
"""Project ARIA K7: a FireRed cave room's heights, typed by hand as Emerald 3DS typed Meteor Falls' and Rusturf
Tunnel's - assets/voxel/relief_fixes.json "cells", not the mountain reader (owner 2026-12-10: "By hand", then from
Mt. Moon 1F's pictures "Yes, do them all").

usage: kanto_cave_levels.py LAYOUT_ID              the room read: roles, levels, faces that disagree, edges
       kanto_cave_levels.py LAYOUT_ID --overlay OUT.png   the drawing tinted by height, to check it against
       kanto_cave_levels.py LAYOUT_ID --json             its relief_fixes.json entry
       kanto_cave_levels.py LAYOUT_ID --write FIXES.json  that entry written into the fixes file
       (3ds_port/scripts on PYTHONPATH: the room is read through voxel_building.LayoutArt)

The model is the reference's (gen_voxel_relief.py's docstring): a point of the drawing at (u, v) lifted h px
stands at (u, h, v + h), so from the GBA's view the room is its drawing whatever h is, and a face row whose
height falls 16 px from its north edge to its south edge stands straight up. Emerald 3DS's hand cells are typed
that way (Rusturf Tunnel, column 12: rows 0-1 48, rows 2-3 grids 48->32->16, rows 4-5 16, row 6 16 then 32): a
floor or a rock's top flat at its level; every row of a face - stairs and ladders drawn in it too - a grid
falling 16 px; the first row of a surface higher than the ground north of it rising from that ground in its first
quarter (its back, Rusturf's row 6). A first draft (2026-12-10) raised each ridge's face row flat instead: the
ridge stood a row too far south, over the walkable row in front of it (the player's body hidden under it in
Wine) - this replaces it.

How high a surface is, the faces say: a face drawn N rows tall with one surface over it and another under it
says the one over it stands 16 * N px higher (the reference: "one level is one tile - the rock band is drawn one
cell tall"). The surfaces: a floor's (f, p, l) or the black's (x) 4-neighbour regions, an "l" floor (a rim along
its top: the north edge of a raised floor) not joined to the cell north of it; a rock's top column by column (a
run of top rows down one column: a ridge climbing to the room's wall steps up face by face). The room's floor
(the region most walked on, or HAND "floor") stands at "floor_level" (0), the rest face by face from it and from
the hand's "levels"/"set"; a rock's top no face stands on then takes its neighbours' level across the rows they
share (a wall's top running on), a side strip still not known the higher of its two sides (a room's flank between
its floor and the wall), and the rock left (the rock round the room, its rimmed rows and side strips) rises a
level a cell from the nearest ground up to the hand's "rock" (Mt. Moon 1F's two steps up each side). Faces that
disagree are printed: the hand table fixes them.

Roles are typed per tileset (ROLES), every metatile a room uses, read off the tileset's metatiles in their rooms:
f floor, p something standing on the floor (a boulder, stones, a sign), l floor with a rim along its top,
t the top of rock (a ridge, a wall), r the top of rock with a rim along its top (a ridge's first row: its back),
s a rock's side drawn as a strip down its west or east edge, v a row of a face, x the black round the rooms,
w water (no face ties it: at the lowest land it touches, as the reference's solver stands it).
A rim says the ground north of it is lower: a face drawn over a rim does not stand on it (two ridges one in front
of the other, each down to the floor between them) - its foot is the floor beside its last row; nor one over a
side strip (the corner where a ridge's face turns down its side).
"""
import collections
import json
import re
import sys


def _ids(*spans):
    out = set()
    for s in spans:
        if isinstance(s, tuple):
            out.update(range(s[0], s[1] + 1))
        else:
            out.add(s)
    return out


ROLES = {
    # FireRed's cave tileset (Mt. Moon, Victory Road, Dunsparce Tunnel, the Lost Cave): read off the sheet of its
    # metatiles each in a room that uses it
    "gTileset_Cave_Frlg": {
        "f": _ids(0x281, 0x285, 0x286, 0x287, 0x28e, 0x296, 0x297, 0x2af, 0x2c0, (0x2d3, 0x2d6), (0x2d8, 0x2de),
                  (0x2e0, 0x2e2), (0x2f3, 0x2f9), (0x2fb, 0x2fd), (0x300, 0x305), 0x308, 0x30b, 0x31b),
        "p": _ids(0x282, 0x283, 0x29f, 0x2a7, 0x2cd, 0x318, 0x31c, 0x31d, 0x31f, 0x320),
        "l": _ids(0x2b5, 0x2b6, 0x2d0, 0x2d1, 0x2d2),
        "t": _ids(0x291, 0x29d, 0x29e, 0x2a0, 0x2a1, 0x2a5, 0x2ac, 0x2c2, 0x2cf, 0x2d7, (0x2e6, 0x2e9), 0x2f0, 0x2f1,
                  0x319, 0x31a),
        "s": _ids(0x290, 0x292, 0x2c6, 0x2c7, 0x2ec, 0x2ed, 0x309, 0x30a, 0x30d, 0x30e, 0x313, 0x315, 0x316, 0x31e),
        "r": _ids(0x288, 0x289, 0x28a, 0x2a3, 0x2a4, 0x2c8, 0x2c9, 0x2ca, 0x2df, 0x2ea, 0x2eb),
        "v": _ids(0x284, 0x28b, 0x28c, 0x28d, 0x28f, 0x294, 0x295, (0x298, 0x29c), 0x2c3, 0x2c4, 0x2c5, 0x2ce,
                  0x2e3, 0x2e4, 0x2e5, 0x2ee, 0x2ef, 0x30c, 0x310, 0x311, 0x312, 0x314),
        "x": _ids(0x2f2),
    },
}


def _like(base, **moved):
    """A tileset whose metatiles are laid out as another's (FireRed's cave tilesets share their ids): that one's
    roles, with the metatiles that differ moved ({role: ids})."""
    out = {r: set(ids) for r, ids in ROLES[base].items()}
    for r, ids in moved.items():
        for ids_r in out.values():
            ids_r -= ids
        out.setdefault(r, set()).update(ids)
    return out


# Rock Tunnel and the Altering Cave: the cave tileset's layout - the face pieces round a rock's corners differ
ROLES["gTileset_RockTunnel"] = _like("gTileset_Cave_Frlg", v=_ids(0x308, 0x309, 0x30a), s=_ids(0x30e, 0x30f))

# Cerulean Cave: the cave tileset's layout; its water and stairs from the primary tileset (General's water edged
# with the shore's lip, its stairs), the little rounded rocks on the floor (2aa-2ab over 2b2-2b3) ridges a cell
# high, the floor under the north face plain floor
ROLES["gTileset_CeruleanCave"] = _like(
    "gTileset_Cave_Frlg",
    w=_ids(0x120, 0x121, 0x123, (0x128, 0x12c), 0x130, 0x131),
    v=_ids(0x091, 0x2b2, 0x2b3, 0x2b5, 0x2b6),
    r=_ids(0x2aa, 0x2ab, 0x2b7, 0x2d7, 0x2e5, 0x2fd, 0x2fe, 0x2ff),
    f=_ids(0x2d0, 0x2d1, 0x2d2, 0x2e0, 0x2e1, 0x2e2, 0x2f3),
    l=_ids(0x2f4, 0x2f5, 0x2fa),
    t=_ids(0x2cf))

# Diglett's Cave (and Sevault Canyon's Tanoby Key room): its own layout past the floor and the plain pieces - the
# rimmed rock and the side strips where the cave tileset has floors
ROLES["gTileset_DiglettsCave"] = {
    "f": _ids(0x281, 0x287, 0x297, 0x2af, 0x2d5, 0x2d6, 0x2dd, 0x2de, (0x2fb, 0x2fd), 0x300, 0x301, (0x303, 0x306)),
    "p": _ids(0x282, 0x283, 0x2b7, 0x2be, 0x2bf, 0x2c2),
    "t": _ids(0x291, 0x2cf, 0x302),
    "r": _ids(0x289, 0x28a, 0x2a3, 0x2a4, 0x2c8, 0x2c9, 0x2ca, 0x2d0, 0x2d1, 0x2d2, 0x309, 0x311, 0x318, 0x319,
              0x31a),
    "s": _ids(0x290, 0x292, 0x2d8, 0x2da, 0x2ec, 0x2ed, 0x308, 0x30a, 0x30b, 0x30c, 0x310, 0x312, 0x313, 0x314),
    "v": _ids(0x28f, 0x298, 0x299, 0x29b, 0x29c, 0x2e0, 0x2e1, 0x2e2, 0x2e4, 0x2e5, 0x30d, 0x30e, 0x30f, 0x315,
              0x316),
}

# The pieces that end a face's band at its west or east end (its corners and its ends): two of them one over the
# other are two bands, each a row - a platform's face stepping back at its corner (the Altering Cave's at
# (24, 13-14)), not one face two rows tall
ENDS = {"gTileset_Cave_Frlg": _ids(0x298, 0x29a, 0x29b, 0x29c)}
ENDS["gTileset_RockTunnel"] = ENDS["gTileset_Cave_Frlg"]
ENDS["gTileset_DiglettsCave"] = ENDS["gTileset_Cave_Frlg"]
ENDS["gTileset_CeruleanCave"] = ENDS["gTileset_Cave_Frlg"]

# the hand corrections, room by room, read against the drawing (--overlay): "roles" cells or rectangles given
# another role ("x,y" or "x0,y0,x1,y1" inclusive: role), "levels" a surface's level by a cell in it ("x,y": px),
# "set" rectangles (x0, y0, x1, y1, px) whose rock stands at px (a wall's top no face says the height of), "rock"
# the height of what rock is left (the rock round the room, rimmed rows rising from the floor),
# "elevations" each floor region at its cartridge elevation (3: 0, 4: 16), "floor" the cell whose region stands
# at "floor_level" (default 0), "loose" face cells whose run does not stand
# on what is under it (a face drawn down over two drops), "belt" (px) or "edges" as relief_fixes.json takes them
HAND = {
    "LAYOUT_MT_MOON_1F": {
        # the rock round the room, no face saying how high: two steps up to the belt on every side - the walls'
        # two side strips west and east, the south's two rimmed rows (its north wall's face is two rows)
        "rock": 32,
        # where the ridge at x 13-15 meets the north wall: a buttress stepping up from it, 48 at x 15 (its
        # 2-row face over the step at (15, 5)), 64 at x 16-17
        "levels": {"15,0": 48},
        "belt": 32,
    },
    "LAYOUT_MT_MOON_B1F": {
        # the two chambers at the top edge (their ladders): their faces start at the edge, nothing over them -
        # cut as deep into the black as the others (two rows of face, the black 32 over their floors)
        "levels": {"16,2": 0, "36,2": 0},
        "belt": 32,
    },
    "LAYOUT_MT_MOON_B2F": {
        # the black round the room (its border is black) at 0, the floor one level over it: the floor's faces
        # down to it at the bottom edge and round the black west and east are a row each
        "floor_level": 16,
        # the room in the north-east: a rim along its south edge (the floor south of it higher), its north wall's
        # face a row taller than the corridor's west of it - a level under the floor, the wall's top one height
        "levels": {"28,6": 0},
        # the rock's terraces in the north-east corner: their faces stand on the floor under them, not rims
        "roles": {"42,14,47,14": "f"},
        # x 7: the wall's face (rows 19-20) and the sand's face end under it (row 21) - down to the black, not
        # to the floor beside it
        "loose": ["7,19"],
    },
    # Rock Tunnel: its rocks' faces a row each (16 px); the rock round the rooms one level over the floor
    "LAYOUT_ROCK_TUNNEL_1F": {"rock": 16, "belt": 16},
    "LAYOUT_ROCK_TUNNEL_B1F": {"rock": 16, "belt": 16},
    "LAYOUT_SIX_ISLAND_ALTERING_CAVE": {"rock": 16, "belt": 16},
    # Victory Road: platforms a level up (the cartridge's elevation 4 where they are walked on, 3 the floor -
    # they agree), the rock round the rooms a level up
    "LAYOUT_VICTORY_ROAD_1F_FRLG": {"rock": 16, "belt": 16},
    "LAYOUT_VICTORY_ROAD_2F": {"rock": 16, "belt": 16},
    "LAYOUT_VICTORY_ROAD_3F": {"rock": 16, "belt": 16},
    # Dunsparce Tunnel, the Lost Cave: Mt. Moon 1F's frame - a two-row north face, two steps up each side
    "LAYOUT_THREE_ISLAND_DUNSPARCE_TUNNEL": {"rock": 32, "belt": 32},
    "LAYOUT_THREE_ISLAND_DUNSPARCE_TUNNEL_DUG_OUT": {"rock": 32, "belt": 32},
}
# Cerulean Cave: the drawing's stairs and faces read (the cartridge's elevations 3 and 4 only where a raised
# floor's edge is walked beside: they split floors, they do not stand them); water at the lowest land it touches.
# 1F: its west rooms and its middle a level over the floors between them (stairs down from both); a ladder at
# (24, 10) standing on the floor of the little walled room, its step (24, 13) a gap in that room's wall
HAND["LAYOUT_CERULEAN_CAVE_1F"] = {"floor": "5,12", "floor_level": 16, "rock": 32, "belt": 32,
                                   "roles": {"24,13": "f", "24,10": "f"}}
HAND["LAYOUT_CERULEAN_CAVE_2F"] = {"rock": 16, "belt": 16}
HAND["LAYOUT_CERULEAN_CAVE_B1F"] = {"rock": 16, "belt": 16}
# Diglett's Cave: the tunnel carved through a plateau of rock, a level over its floor; the bands drawn across the
# plateau (its terraces' lines) not read as faces
HAND["LAYOUT_DIGLETTS_CAVE_B1F"] = {"plateau": True, "rock": 16, "belt": 16}
HAND["LAYOUT_DIGLETTS_CAVE_NORTH_ENTRANCE"] = {"rock": 16, "belt": 16}
HAND["LAYOUT_DIGLETTS_CAVE_SOUTH_ENTRANCE"] = {"rock": 16, "belt": 16}
# Sevault Canyon's Tanoby Key room: a chamber cut three steps deep (its back wall's three rows of face), its sides
# and its south stepping up to the rock round it
HAND["LAYOUT_SEVEN_ISLAND_SEVAULT_CANYON_TANOBY_KEY"] = {"rock": 48, "belt": 48}
for _i in [None] + list(range(1, 15)):
    HAND["LAYOUT_FIVE_ISLAND_LOST_CAVE_" + ("ENTRANCE" if _i is None else "ROOM%d" % _i)] = {"rock": 32, "belt": 32}

KIND = {"f": "F", "p": "F", "l": "F", "t": "T", "r": "T", "s": "T", "x": "X", "w": "W"}


class Room:
    def __init__(self, lid):
        import voxel_building as vb
        self.la = la = vb.LayoutArt(lid)
        self.lid = lid
        self.w, self.h = la.w, la.h
        self.hand = HAND.get(lid, {})
        table = ROLES.get(la.secondary)
        if table is None:
            raise SystemExit("%s: no roles typed for %s" % (lid, la.secondary))
        role_of = {}
        for r, ids in table.items():
            for m in ids:
                role_of[m] = r
        self.roles = [[None] * self.w for _ in range(self.h)]
        missing = collections.Counter()
        for y in range(self.h):
            for x in range(self.w):
                m = la.metatile(x, y)
                self.roles[y][x] = role_of.get(m)
                if self.roles[y][x] is None:
                    missing[m] += 1
        for key, r in self.hand.get("roles", {}).items():
            v = [int(n) for n in key.split(",")]
            x0, y0, x1, y1 = v if len(v) == 4 else v + v
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.roles[y][x] = r
                    missing.pop(la.metatile(x, y), None)
        if missing:
            raise SystemExit("%s: metatiles with no role in ROLES[%r]: %s" % (
                lid, la.secondary, ", ".join("%03x (%d)" % kv for kv in sorted(missing.items()))))
        if self.hand.get("plateau"):
            # the rock round the tunnel one flat plateau a level up: the bands drawn across it (its terraces' lines,
            # Diglett's Cave's) and the face rows stacked where the tunnel's wall steps read as its top; only the
            # row of face over the floor stands
            for y in range(self.h):
                for x in range(self.w):
                    if self.roles[y][x] == "v" and (y + 1 >= self.h or self.roles[y + 1][x] not in ("f", "p", "l")):
                        self.roles[y][x] = "t"
        self.walk = [[not ((la.blocks[y * self.w + x] >> 10) & 3) for x in range(self.w)] for y in range(self.h)]
        self._regions()
        self._faces()
        self._solve()

    def _regions(self):
        """The surfaces: a floor's or the black's 4-neighbour regions; a rock's top column by column (a run of
        top rows down one column), as a ridge climbing to the room's wall steps up face by face."""
        w, h, roles = self.w, self.h, self.roles
        # the cartridge's elevation of a floor cell: two floors walked on at different elevations are two floors
        # however the drawing joins them (Cerulean Cave's raised rooms, their edges not drawn where boulders
        # stand); a cell not walked on takes its walked-on neighbours' most common one
        elev = [[(la_e if self.walk[y][x] and 3 <= (la_e := self.la.blocks[y * w + x] >> 12) <= 14 else None)
                 for x in range(w)] for y in range(h)]
        for y in range(h):
            for x in range(w):
                if elev[y][x] is None and KIND.get(roles[y][x]) == "F":
                    near = collections.Counter(elev[ny][nx] for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                                               if 0 <= nx < w and 0 <= ny < h and self.walk[ny][nx]
                                               and elev[ny][nx] is not None)
                    if near:
                        elev[y][x] = -near.most_common(1)[0][0]       # (negative: not its own, not passed on)
        self.elev = [[abs(e) if e is not None else None for e in row] for row in elev]
        self.node = [[None] * w for _ in range(h)]
        self.cells = []
        for y in range(h):
            for x in range(w):
                if roles[y][x] in ("v", "t", "r", "s") or self.node[y][x] is not None:
                    continue
                rid = len(self.cells)
                self.node[y][x] = rid
                todo, cells = [(x, y)], []
                while todo:
                    cx, cy = todo.pop()
                    cells.append((cx, cy))
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = cx + dx, cy + dy
                        if not (0 <= nx < w and 0 <= ny < h) or self.node[ny][nx] is not None:
                            continue
                        if roles[ny][nx] in ("v", "t", "r", "s") or KIND[roles[ny][nx]] != KIND[roles[cy][cx]]:
                            continue
                        # a rim along a floor's top: the north edge of a raised floor, not joined across it
                        if (dy == -1 and roles[cy][cx] == "l") or (dy == 1 and roles[ny][nx] == "l"):
                            continue
                        if self.elev[cy][cx] is not None and self.elev[ny][nx] is not None \
                                and self.elev[cy][cx] != self.elev[ny][nx]:
                            continue
                        self.node[ny][nx] = rid
                        todo.append((nx, ny))
                self.cells.append(cells)
        for x in range(w):
            y = 0
            while y < h:
                if roles[y][x] not in ("t", "r", "s"):
                    y += 1
                    continue
                rid = len(self.cells)
                cells = []
                while y < h and roles[y][x] in ("t", "r", "s") and not (cells and roles[y][x] == "r"):
                    self.node[y][x] = rid
                    cells.append((x, y))
                    y += 1
                self.cells.append(cells)
        self.region = self.node

    def _faces(self):
        """Each column's runs of face rows: (x, first row, last row, surface over it, surface under it)."""
        self.runs = []
        self.run_at = {}
        for x in range(self.w):
            y = 0
            while y < self.h:
                if self.roles[y][x] != "v":
                    y += 1
                    continue
                r0 = y
                ends = ENDS.get(self.la.secondary, ())
                while y < self.h and self.roles[y][x] == "v" and not (
                        y > r0 and self.la.metatile(x, y) in ends and self.la.metatile(x, y - 1) in ends):
                    y += 1
                r1 = y - 1
                a = self.node[r0 - 1][x] if r0 > 0 else None
                b = self.node[r1 + 1][x] if r1 < self.h - 1 else None
                if any("%d,%d" % (x, r) in self.hand.get("loose", ()) for r in range(r0, r1 + 1)):
                    b = None
                elif b is not None and self.roles[r1 + 1][x] in ("r", "l", "s"):
                    # drawn over a rim: its foot is the floor beside its last row, not the surface under it
                    b = None
                    for nx in (x - 1, x + 1):
                        if 0 <= nx < self.w and self.roles[r1][nx] in ("f", "p", "l", "x", "w") \
                                and self.node[r1][nx] != a:
                            b = self.node[r1][nx]
                            break
                run = (x, r0, r1, a, b)
                self.runs.append(run)
                for r in range(r0, r1 + 1):
                    self.run_at[(x, r)] = run

    def _solve(self):
        n = len(self.cells)
        links = collections.defaultdict(list)
        for (x, r0, r1, a, b) in self.runs:
            if a is not None and b is not None and a != b:
                d = 16 * (r1 - r0 + 1)
                links[a].append((b, -d, (x, r0, r1)))
                links[b].append((a, d, (x, r0, r1)))
        self.same = [(x, r0, r1) for (x, r0, r1, a, b) in self.runs if a is not None and a == b]
        seeds = {}
        for key, px in self.hand.get("levels", {}).items():
            x, y = (int(v) for v in key.split(","))
            seeds[self.node[y][x]] = int(px)
        for (x0, y0, x1, y1, px) in self.hand.get("set", ()):
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    if self.node[y][x] is not None and KIND[self.roles[y][x]] == "T":
                        seeds[self.node[y][x]] = int(px)
        if self.hand.get("elevations"):
            # the cartridge's own floors: a room walked on at two elevations (3 the floor, 4 a platform up its
            # stairs - Victory Road's, Cerulean Cave's) stands each floor region at (elevation - 3) * 16 px
            elev = collections.defaultdict(collections.Counter)
            for y in range(self.h):
                for x in range(self.w):
                    r = self.node[y][x]
                    e = self.la.blocks[y * self.w + x] >> 12
                    if r is not None and self.walk[y][x] and KIND[self.roles[y][x]] == "F" and e >= 3:
                        elev[r][e] += 1
            for r, c in elev.items():
                seeds.setdefault(r, 16 * (c.most_common(1)[0][0] - 3))
        if "floor" in self.hand:
            x, y = (int(v) for v in self.hand["floor"].split(","))
            floor = self.node[y][x]
        else:
            walked = collections.Counter()
            for y in range(self.h):
                for x in range(self.w):
                    if self.walk[y][x] and self.node[y][x] is not None and KIND[self.roles[y][x]] != "T":
                        walked[self.node[y][x]] += 1
            floor = walked.most_common(1)[0][0]
        self.floor = floor
        seeds.setdefault(floor, int(self.hand.get("floor_level", 0)))
        self.level = [None] * n
        self.conflicts = []

        def spread(start):
            todo = [start]
            while todo:
                r = todo.pop()
                for (o, d, where) in links[r]:
                    want = self.level[r] + d
                    if self.level[o] is None:
                        self.level[o] = want
                        todo.append(o)
                    elif self.level[o] != want:
                        self.conflicts.append(("face", where, r, o, self.level[o] - self.level[r], d))

        # the seeds (the floor, the hand's), then each surface tied to them face by face
        for start, lv in seeds.items():
            self.level[start] = lv
        for start in seeds:
            spread(start)
        # water no face ties to the floor: at the lowest land it touches (the reference's solver: "water stands at
        # the lowest land it touches")
        for r in range(n):
            x0, y0 = self.cells[r][0]
            if self.level[r] is not None or KIND[self.roles[y0][x0]] != "W":
                continue
            land = [self.level[self.node[ny][nx]] for (x, y) in self.cells[r]
                    for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.node[ny][nx] is not None
                    and KIND[self.roles[ny][nx]] == "F" and self.level[self.node[ny][nx]] is not None]
            if land:
                self.level[r] = min(land)
                spread(r)
        # a floor no face ties (boulders in a corner, cut off by the elevations round them): its neighbours'
        for r in range(n):
            x0, y0 = self.cells[r][0]
            if self.level[r] is not None or KIND[self.roles[y0][x0]] != "F":
                continue
            near = collections.Counter(self.level[self.node[ny][nx]] for (x, y) in self.cells[r]
                                       for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                                       if 0 <= nx < self.w and 0 <= ny < self.h and self.node[ny][nx] is not None
                                       and KIND[self.roles[ny][nx]] in ("F", "W")
                                       and self.level[self.node[ny][nx]] is not None)
            if near:
                self.level[r] = near.most_common(1)[0][0]
                spread(r)
        # a rock's top no face stands on (a wall's top running on from a ridge): its neighbours' level across
        # the rows they share, the most of them - all the tops one step from a known one at once, then the faces
        # from them, until none is left that touches a known one
        while True:
            found = {}
            for r in range(n):
                # (a side strip is not a top running on: it is the edge of what is beside it - below)
                if self.level[r] is not None or KIND[self.roles[self.cells[r][0][1]][self.cells[r][0][0]]] != "T" \
                        or all(self.roles[y][x] == "s" for (x, y) in self.cells[r]):
                    continue
                votes = collections.Counter()
                for (x, y) in self.cells[r]:
                    for nx in (x - 1, x + 1):
                        # like by like: a side strip from a side strip, a top from a top (a wall's top not
                        # from the side strip of the room beside it)
                        if 0 <= nx < self.w and KIND.get(self.roles[y][nx]) == "T" \
                                and (self.roles[y][nx] == "s") == (self.roles[y][x] == "s"):
                            lv = self.level[self.node[y][nx]]
                            if lv is not None:
                                votes[lv] += 1
                if votes:
                    found[r] = max(votes.items(), key=lambda kv: (kv[1], kv[0]))[0]
            if not found:
                break
            for r, lv in found.items():
                self.level[r] = lv
            for r in found:
                spread(r)
        # a side strip still not known (a room's flank between its floor and the rock or the black beside it):
        # the higher of the two sides - the strip is the rock's edge
        known = list(self.level)
        for r in range(n):
            if self.level[r] is not None or any(self.roles[y][x] != "s" for (x, y) in self.cells[r]):
                continue
            sides = []
            for dx in (-1, 1):
                side = [known[self.node[y][x + dx]] for (x, y) in self.cells[r]
                        if 0 <= x + dx < self.w and self.node[y][x + dx] is not None
                        and known[self.node[y][x + dx]] is not None]
                # past the map's edge: the rock round the room
                if "rock" in self.hand and any(not 0 <= x + dx < self.w for (x, y) in self.cells[r]):
                    side.append(int(self.hand["rock"]))
                sides.append(side)
            # known on both sides along most of it (else the rock round the room steps up to it, below: a strip
            # of a terrace's steps beside the next)
            if 2 * len(sides[0]) >= len(self.cells[r]) and 2 * len(sides[1]) >= len(self.cells[r]):
                self.level[r] = max(sides[0] + sides[1])
                spread(r)
        # the rock round the room no face says the height of - its rimmed rows and side strips stepping away
        # from the floor, a level a cell (Mt. Moon 1F's and the Lost Cave's two steps up each side) - up to the
        # hand's height for the rock ("rock")
        if "rock" in self.hand:
            top = int(self.hand["rock"])
            import heapq
            dist = {}
            todo = []
            for y in range(self.h):
                for x in range(self.w):
                    r = self.node[y][x]
                    if r is not None and KIND[self.roles[y][x]] in ("F", "X", "W") and self.level[r] is not None:
                        heapq.heappush(todo, (self.level[r], x, y))
                    elif self.roles[y][x] == "v" and self.south_edge(x, y) is not None:
                        # a face's foot: the ground the rock rises from at it
                        heapq.heappush(todo, (self.south_edge(x, y), x, y))
            # the lowest ground any way first: each cell of the rock a level over the nearest ground, eight ways
            # (the corner of two steps is on the inner step)
            seen = set()
            while todo:
                v, x, y = heapq.heappop(todo)
                if (x, y) in seen:
                    continue
                seen.add((x, y))
                if KIND.get(self.roles[y][x]) == "T":
                    dist[(x, y)] = v
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1),
                               (x + 1, y + 1), (x - 1, y + 1), (x + 1, y - 1), (x - 1, y - 1)):
                    if not (0 <= nx < self.w and 0 <= ny < self.h) or (nx, ny) in seen:
                        continue
                    r = self.node[ny][nx]
                    if r is None or self.level[r] is not None or KIND[self.roles[ny][nx]] != "T":
                        continue
                    heapq.heappush(todo, (min(top, v + 16), nx, ny))
            for r in range(n):
                if self.level[r] is None and KIND[self.roles[self.cells[r][0][1]][self.cells[r][0][0]]] == "T":
                    votes = collections.Counter(dist.get(c, top) for c in self.cells[r])
                    self.level[r] = votes.most_common(1)[0][0]
                    spread(r)

    def sample(self, r):
        cells = sorted(self.cells[r], key=lambda c: (c[1], c[0]))
        return cells[0]

    # --- the lattices ------------------------------------------------------------------------------------------

    def face_top(self, run, near=True):
        x, r0, r1, a, b = run
        if a is not None and self.level[a] is not None:
            return self.level[a]
        if b is not None and self.level[b] is not None:
            return self.level[b] + 16 * (r1 - r0 + 1)
        if near:
            # neither known (the corner of the room's north wall, over the side strips): the nearest face along
            # the band that is
            for k in range(1, self.w):
                for nx in (x - k, x + k):
                    other = self.run_at.get((nx, r0))
                    if other is not None and other[1] == r0:
                        top = self.face_top(other, False)
                        if top is not None:
                            return top
        return None

    def south_edge(self, x, y):
        """How high cell (x, y)'s south edge stands (None: not known)."""
        if self.roles[y][x] == "v":
            run = self.run_at[(x, y)]
            top = self.face_top(run)
            return None if top is None else top - 16 * (y - run[1] + 1)
        return self.level[self.region[y][x]]

    def grid(self, x, y):
        """The cell's 25 heights (px), north row first, or None (not known)."""
        if self.roles[y][x] == "v":
            run = self.run_at[(x, y)]
            top = self.face_top(run)
            if top is None:
                return None
            north = top - 16 * (y - run[1])
            return [north - 4 * i for i in range(5) for _ in range(5)]
        lv = self.level[self.region[y][x]]
        if lv is None:
            return None
        if y > 0:
            under = self.south_edge(x, y - 1)
            if under is not None and under < lv:
                # its back: up from the ground north of it in its first quarter
                return [under] * 5 + [lv] * 20
        return [lv] * 25

    def cells_json(self):
        out = {}
        for y in range(self.h):
            for x in range(self.w):
                g = self.grid(x, y)
                if g is None or not any(g):
                    continue
                out["%d,%d" % (x, y)] = {"level": g[0]} if len(set(g)) == 1 else {"grid": g}
        return out

    def entry(self):
        e = {"drawn": True, "cells": self.cells_json()}
        for k in ("belt", "edges"):
            if k in self.hand:
                e[k] = self.hand[k]
        return e

    # --- what is printed ---------------------------------------------------------------------------------------

    def report(self):
        w, h = self.w, self.h
        head = "    " + "".join(str(x % 10) for x in range(w))
        print("%s  %dx%d  %s" % (self.lid, w, h, self.la.secondary))
        print("roles (f floor, p on the floor, l rimmed floor, t rock top, v face, x black; capital: walked on):")
        print(head)
        for y in range(h):
            print("%3d %s" % (y, "".join(self.roles[y][x].upper() if self.walk[y][x] else self.roles[y][x]
                                       for x in range(w))))
        print("levels (/16 px: 0-9 a-f, negative z y x w...; faces '|'; '?' not known):")
        print(head)
        for y in range(h):
            row = ""
            for x in range(w):
                if self.roles[y][x] == "v":
                    row += "|"
                    continue
                lv = self.level[self.region[y][x]]
                if lv is None:
                    row += "?"
                elif lv % 16:
                    row += "*"
                elif lv >= 0:
                    row += "%x" % (lv // 16) if lv < 256 else "+"
                else:
                    row += "zyxwvutsrqponm"[min(-lv // 16 - 1, 13)]
            print("%3d %s" % (y, row))
        levels = collections.Counter()
        for r, cells in enumerate(self.cells):
            levels[self.level[r]] += len(cells)
        print("cells by level:", ", ".join("%s: %d" % (k, v) for k, v in sorted(levels.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))))
        unknown = [r for r in range(len(self.cells)) if self.level[r] is None]
        for r in unknown:
            print("  not tied to the floor: region at %s, %d cell(s), %s" % (
                self.sample(r), len(self.cells[r]), KIND[self.roles[self.sample(r)[1]][self.sample(r)[0]]]))
        for c in self.conflicts:
            if c[0] == "face":
                (x, r0, r1), a, b, have, want = c[1:]
                print("  face at x %d rows %d-%d: says %+d px between %s and %s, they stand %+d" % (
                    x, r0, r1, want, self.sample(a), self.sample(b), have))
            else:
                print("  seed: region %s stands %d, hand says %d" % (self.sample(c[1]), c[2], c[3]))
        for (x, r0, r1) in self.same:
            print("  face at x %d rows %d-%d has one region over and under it" % (x, r0, r1))
        self.report_edges()

    def report_edges(self):
        def code(v):
            if v is None:
                return "?"
            if v % 16:
                return "*"
            return "%x" % (v // 16) if v >= 0 else "zyxwvutsrqponm"[min(-v // 16 - 1, 13)]
        n = "".join(code((self.grid(x, 0) or [None])[0]) for x in range(self.w))
        s = "".join(code((self.grid(x, self.h - 1) or [None] * 25)[24]) for x in range(self.w))
        wv = "".join(code((self.grid(0, y) or [None] * 25)[12]) for y in range(self.h))
        ev = "".join(code((self.grid(self.w - 1, y) or [None] * 25)[12]) for y in range(self.h))
        print("edges (/16 px): N %s\n                S %s\n                W %s\n                E %s" % (n, s, wv, ev))

    def overlay(self, out):
        from PIL import Image, ImageDraw
        la = self.la
        im = Image.new("RGB", (self.w * 16, self.h * 16))
        px = im.load()
        for y in range(self.h):
            for x in range(self.w):
                m = la.metatile(x, y)
                for layer in (0, 1):
                    st = la.subtiles(m, layer)
                    for q in range(4):
                        for k in range(64):
                            rgb, index = st[q][k]
                            if index or layer == 0:
                                px[x * 16 + (q & 1) * 8 + k % 8, y * 16 + (q >> 1) * 8 + k // 8] = tuple(rgb)
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        ramp = [(40, 40, 255), (0, 170, 255), (0, 220, 120), (240, 220, 0), (255, 140, 0), (255, 40, 40),
                (255, 0, 200)]
        for y in range(self.h):
            for x in range(self.w):
                g = self.grid(x, y)
                if g is None:
                    d.rectangle((x * 16, y * 16, x * 16 + 15, y * 16 + 15), outline=(255, 0, 0, 255))
                    continue
                for i in range(4):
                    lv = (g[i * 5] + g[i * 5 + 5]) / 2
                    c = ramp[max(0, min(len(ramp) - 1, int(lv // 16) + 1))]
                    d.rectangle((x * 16, y * 16 + i * 4, x * 16 + 15, y * 16 + i * 4 + 3),
                                fill=c + (70 if self.roles[y][x] != "v" else 120,))
        im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        im = im.resize((im.width * 2, im.height * 2), Image.NEAREST)
        dd = ImageDraw.Draw(im)
        for y in range(self.h):
            for x in range(self.w):
                if self.roles[y][x] != "v":
                    lv = self.level[self.region[y][x]]
                    if lv is not None and (x + y) % 2 == 0:
                        dd.text((x * 32 + 10, y * 32 + 10), str(lv // 16), fill=(255, 255, 255))
        im.save(out)


def write_fixes(path, lid, entry):
    """The room's entry into relief_fixes.json, the rest of the file as it was (its own layout: one space a
    level, keys sorted, each list of numbers on one line)."""
    with open(path) as f:
        fixes = json.load(f)
    fixes.setdefault("layouts", {})[lid] = entry
    out = json.dumps(fixes, indent=1, sort_keys=True)
    out = re.sub(r'\[\s*\n\s*([^\[\]{}]*?)\s*\n\s*\]',
                 lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',\n')) + ']', out)
    with open(path, "w") as f:
        f.write(out + "\n")


def main():
    lid = sys.argv[1]
    room = Room(lid)
    if "--overlay" in sys.argv:
        room.overlay(sys.argv[sys.argv.index("--overlay") + 1])
    elif "--json" in sys.argv:
        print(json.dumps(room.entry(), sort_keys=True))
    elif "--write" in sys.argv:
        write_fixes(sys.argv[sys.argv.index("--write") + 1], lid, room.entry())
        print("%s: %d cell(s) written" % (lid, len(room.entry()["cells"])))
    else:
        room.report()


if __name__ == "__main__":
    main()
