#!/usr/bin/env python3
"""The Abandoned Ship's deck (layout 186) in levels with upright walls, in place in relief.bin.

Project QA, Brennan 2026-12-03 (Hoenn 3D review part 3, red boxes on the deck: "not 3D, needs to be", "everything is
angled, its not 3D."; asked "should they stand straight up like real walls?": "Straight upright walls"). The deck had no
relief: its hull, the cabins' fronts and the bridge were painted on one flat floor (3ds_port's ship_deck spec: "Its
levels ... stay drawn"). Read off its drawing - a wall's face drawn south of the level it holds up:
  water   rows 16-20                                              0
  deck    rows 10-12, and the west strip (cols 0-2) rows 0-9       48  (the hull's face rows 13-15: 3 tiles)
  cabins  cols 3-13 rows 6-7, cols 3-6 rows 0-5                    80  (their fronts rows 8-9: 2 tiles)
  bridge  cols 7-13 rows 0-3, cols 14-22 rows 0-5                  112 (its front rows 4-5 cols 7-13; east rows 6-7)
A face cell slopes from the level above at its north edge to the one below at its south edge, 16 px a row: with the
renderer's "a point stands as far south as it is high" that is an upright wall, its drawing standing on it. The stairs
(0AF/0CF) are cells of those faces; voxel_relief.c lays them as flights.
usage: ship_deck_relief.py RELIEF.bin
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "3ds_port", "scripts"))
sys.path.insert(0, "/home/claude/gen3ds/3ds_port/scripts")
import voxel_relief_fixes as vrf  # noqa: E402

LID = 186
W, H = 23, 21
WATER, DECK, CABIN, BRIDGE = 0, 48, 80, 112


def cell(x, y):
    """(height at the cell's north edge, at its south edge)"""
    # (the corner posts - models standing on the level below: col 3 rows 8-10 on the deck, col 14 rows 6-8 on the
    # cabins' roof - stand in no wall: a face through their cells cut them in pieces)
    if x == 3 and 8 <= y <= 9:
        return DECK, DECK
    if x == 14 and 6 <= y <= 7:
        return CABIN, CABIN
    if y >= 16:
        return WATER, WATER
    if y >= 13:                       # the hull's face, down to the water
        top = DECK - 16 * (y - 13)
        return top, top - 16
    if y >= 10 or x <= 2:
        return DECK, DECK
    if y >= 8:                        # the cabins' fronts (and the east wall's lower half)
        top = CABIN - 16 * (y - 8)
        return top, top - 16
    if x >= 14:
        if y >= 6:                    # the east wall's upper half
            top = BRIDGE - 16 * (y - 6)
            return top, top - 16
        return BRIDGE, BRIDGE
    if y >= 6:
        return CABIN, CABIN
    if x >= 7:
        if y >= 4:                    # the bridge's front
            top = BRIDGE - 16 * (y - 4)
            return top, top - 16
        return BRIDGE, BRIDGE
    return CABIN, CABIN


def main():
    path = sys.argv[1]
    LL = json.load(open(os.path.join(ROOT, "data/layouts/layouts.json")))["layouts"]
    entry = LL[LID - 1]
    assert entry["id"] == "LAYOUT_ABANDONED_SHIP_DECK" and (entry["width"], entry["height"]) == (W, H)
    relief = vrf.parse(open(path, "rb").read())
    cells = {}
    for y in range(H):
        for x in range(W):
            n, s = cell(x, y)
            g = [int(round(n + (s - n) * r / 4.0)) for r in range(5) for _ in range(5)]
            if any(g):
                cells[(x, y)] = g
    t = relief["layouts"].setdefault(LID, {"w": W, "h": H, "flags": 0, "base": 0, "cells": {}})
    t["flags"] |= vrf.DRAWN
    t["cells"] = cells
    open(path, "wb").write(vrf.pack(relief))
    print("layout %d: %d cells" % (LID, len(cells)))


if __name__ == "__main__":
    main()
