#!/usr/bin/env python3
"""Sky Pillar's top (layout 331): its back floor a level up, the wall across the middle a real wall, in place.

Project QA, Brennan 2026-12-03 (Hoenn 3D review part 2, "Sky Pillar's top: make the wall and its stairs 3D?" - "A":
the back part one level up, a real wall and steps up to it, the door staying in the wall on the lower floor).
  rows 0-12  the back floor (Rayquaza's), and the sky drawn past its north rail     32 px
  rows 13-14 the wall (227 / 22F), its stairs 0x29D / 0x29E (cols 11-12) and the door (cols 15-17): a face, 32 to 0
  rows 15+   the front floor, its edge and the tower's side under it                  0
The stairs are laid as a flight by voxel_relief.c (Port_LayoutSecondaryStair lists 0x29D / 0x29E for Pacifidlog).
usage: sky_pillar_top_relief.py RELIEF.bin
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, "/home/claude/gen3ds/3ds_port/scripts")
sys.path.insert(0, os.path.join(ROOT, "3ds_port", "scripts"))
import voxel_relief_fixes as vrf  # noqa: E402

LID, W, H, UP = 331, 27, 24, 32


def main():
    path = sys.argv[1]
    entry = json.load(open(os.path.join(ROOT, "data/layouts/layouts.json")))["layouts"][LID - 1]
    assert entry["id"] == "LAYOUT_SKY_PILLAR_TOP" and (entry["width"], entry["height"]) == (W, H)
    relief = vrf.parse(open(path, "rb").read())
    # (Brennan 2026-12-03, review part 4: "this is still not 3D, the whole sky pillar area needs to be 3D" - the tower
    # itself: its south wall (rows 18-23, 0x25B / 0x2A2) was flat ground at the floor's level. The floors stand TOWER px
    # up now and the wall drops from the front floor's edge to 0, 16 px a row - upright)
    TOWER = 96
    cells = {}
    for y in range(H):
        for x in range(W):
            if y <= 12:
                n = s = UP + TOWER
            elif y <= 14:
                n, s = UP + TOWER - 16 * (y - 13), UP + TOWER - 16 * (y - 12)
            elif y <= 17:
                n = s = TOWER
            else:
                n, s = TOWER - 16 * (y - 18), TOWER - 16 * (y - 17)
            cells[(x, y)] = [int(round(n + (s - n) * r / 4.0)) for r in range(5) for _ in range(5)]
    t = relief["layouts"].setdefault(LID, {"w": W, "h": H, "flags": 0, "base": 0, "cells": {}})
    t["flags"] |= vrf.DRAWN
    t["cells"] = {c: g for c, g in cells.items() if any(g)}
    open(path, "wb").write(vrf.pack(relief))
    print("layout %d: %d cells" % (LID, len(t["cells"])))


if __name__ == "__main__":
    main()
