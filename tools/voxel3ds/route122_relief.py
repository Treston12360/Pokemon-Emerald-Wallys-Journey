#!/usr/bin/env python3
"""Route 122's Mt Pyre island raised (relief.bin, in place; layout 38).

usage: route122_relief.py RELIEF.bin

Brennan 2026-11-30 09:52 ("Mt pyre looked to be still 2D not 3D") and 11:07 (Route 122 picture, the island circled:
"This is 2D needs to be 3D"). Route 122 had no relief record at all: Emerald 3DS's generator leaves it out on purpose
(gen_voxel_relief.py DRAWN_EXCLUDED "route122": "Mt Pyre's island is a massif of one band tile: counted a level a band
it spikes"); forced through it (VOXEL_DRAWN_OK=route122) it gives a jagged massif with pits and a chasm at the door.
Here the island is read off its own drawing (General tileset mountain metatiles), column by column from the sea in
the south going north, the way a 45-degree drawing is built:
  face   (0x7A-0x7D front edge, 0x89/0x74 inner corners, 0x91/0x9F/0xA7 the door's face, 0xA9 cliff fill): a cliff
         drawn k cells tall rises k levels (FACE px each) from the ground in front of it
  top    (0x71 flat top, 0x73/0x75 west/east rims, 0x6B-0x6D back rims, 0xBE/0xBF): the level the last face reached;
         a top seen past a back rim (the ground behind a mesa's back edge) is a level lower
  shore and sea (everything else: water, Lilycove shore 0x220-0x239, the door's grass 0x001): level 0
A cell's 5x5 lattice runs between its corners; each corner is the lowest of what its four cells put there (as
island_relief.py), so rims between columns at different levels fall as short slopes.
"""
import json, os, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
for p in (os.path.join(ROOT, "3ds_port", "scripts"), os.path.join(os.path.dirname(ROOT), "gen3ds", "3ds_port", "scripts")):
    sys.path.insert(0, p)
import voxel_relief_fixes as vrf  # noqa: E402

LAYOUT = 38           # LAYOUT_ROUTE122
FACE = 16             # px a face cell climbs
FACES = {0x7A, 0x7B, 0x7C, 0x7D, 0x89, 0x74, 0x91, 0x9F, 0xA7, 0xA9}
TOPS = {0x71, 0x73, 0x75, 0x6B, 0x6C, 0x6D, 0xBE, 0xBF}
RIMS = {0x6B, 0x6C, 0x6D}


def build(entry):
    W, H = entry["width"], entry["height"]
    raw = open(os.path.join(ROOT, entry["blockdata_filepath"]), "rb").read()
    v = struct.unpack("<%dH" % (len(raw) // 2), raw)
    mt = lambda x, y: v[y * W + x] & 0x3FF
    n, s = {}, {}    # each cell's north and south edge heights, px
    for x in range(W):
        level, run, prev = 0, 0, None
        for y in range(H - 1, -1, -1):
            m = mt(x, y)
            if m in FACES:
                if run == 0:
                    foot = level
                s[(x, y)] = foot + FACE * run
                run += 1
                n[(x, y)] = foot + FACE * run
                level = n[(x, y)]
            elif m in TOPS:
                run = 0
                if prev in RIMS and m not in RIMS:
                    level = max(FACE, level - FACE)
                n[(x, y)] = s[(x, y)] = level
            else:
                run, level = 0, 0
                n[(x, y)] = s[(x, y)] = 0
            prev = m
    corner = {}
    for (x, y) in n:
        for (cx, cy, h) in ((x, y, n[(x, y)]), (x + 1, y, n[(x, y)]), (x, y + 1, s[(x, y)]), (x + 1, y + 1, s[(x, y)])):
            corner[(cx, cy)] = min(corner.get((cx, cy), 1 << 20), h)
    cells = {}
    for y in range(H):
        for x in range(W):
            cor = [corner[(x, y)], corner[(x + 1, y)], corner[(x, y + 1)], corner[(x + 1, y + 1)]]
            g = [int(round((cor[0] * (1 - sx / 4) + cor[1] * sx / 4) * (1 - r / 4) + (cor[2] * (1 - sx / 4) + cor[3] * sx / 4) * r / 4))
                 for r in range(5) for sx in range(5)]
            if any(g):
                cells[(x, y)] = g
    return cells


def main():
    relief = vrf.parse(open(sys.argv[1], "rb").read())
    LL = json.load(open(os.path.join(ROOT, "data/layouts/layouts.json")))["layouts"]
    entry = LL[LAYOUT - 1]
    assert entry["id"] == "LAYOUT_ROUTE122"
    t = relief["layouts"].setdefault(LAYOUT, {"w": entry["width"], "h": entry["height"], "flags": 0, "base": 0,
                                             "cells": {}})
    t["flags"] |= vrf.DRAWN
    t["belt"] = 0
    t["cells"] = build(entry)
    top = max(max(g) for g in t["cells"].values())
    print("%s: %d cells lifted, top %d px" % (entry["id"], len(t["cells"]), top))
    open(sys.argv[1], "wb").write(vrf.pack(relief))


if __name__ == "__main__":
    main()
