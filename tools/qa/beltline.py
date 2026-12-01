#!/usr/bin/env python3
"""usage: beltline.py OUT.log [OUT.log ...]     (run3d.sh runs with WJPC_TREE_DUMP=1; OUT.log is the run's out.log)

Project QA (Brennan 2026-12-01 07:03, Safari Zone Southeast's east edge: "Make the trees on the left of the seam continue
to the right looking like they're all in a line naturally forming from left to right"). The woods past a map's edge
(the belt, voxel_tree.c VoxelTree_EmitBorder) are the border block repeated, phased from the map's corner; where the
map's own trees end on half a tree at its east or west edge and the belt's next cell is not that tree's other half,
the belt's trees stand a cell out of line with the map's, and its first column is cut trees drawn small.

Reads the game's own tree log (WJPC_TREE_DUMP: MAPTREE x y part P - a map's tree cell; BELTTREE x y ... part P - a
belt cell's tree part; BELTLEVEL x y part P ... - what the belt drew there, part 4 = a small tree) and reports, per
run, every belt cell beside a map's tree cell whose halves do not make one tree:
  OUT-OF-LINE  the map's edge cell is a left (right) half and the belt's is not its right (left) half
  CUT          the belt drew a small tree there (its tree cut by the map's edge)
Large tree parts: 0 top-left, 1 top-right, 2 bottom-left, 3 bottom-right. World cells, the current map's origin 0.
"""
import re
import sys

LINE = re.compile(r"^(MAPTREE|BELTTREE|BELTLEVEL) (-?\d+) (-?\d+) (?:art \S+ mt (\w+) )?part (-?\d+)")


def read(path):
    maps, belt, drawn = {}, {}, {}
    for line in open(path, errors="replace"):
        m = LINE.match(line)
        if not m:
            continue
        kind, x, y, part = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(5))
        if kind == "MAPTREE":
            maps[(x, y)] = part
        elif kind == "BELTTREE" and 0 <= part <= 3:
            belt[(x, y)] = part
        elif kind == "BELTLEVEL":
            drawn[(x, y)] = part
    return maps, belt, drawn


def check(maps, belt, drawn):
    found = []
    # (the log covers the whole run: a cell a map drew is a map's, whatever the belt drew there before it loaded)
    belt = {c: p for c, p in belt.items() if c not in maps}
    for (x, y), bp in sorted(belt.items(), key=lambda c: (c[0][1], c[0][0])):
        for side, mx in (("east", x - 1), ("west", x + 1)):
            mp = maps.get((mx, y))
            if mp is None or not 0 <= mp <= 3:
                continue
            left = mp & 1 == 0          # the map's cell is a left half
            if side == "east":
                ok = bp == mp + 1 if left else bp & 1 == 0
            else:
                ok = bp == mp - 1 if not left else bp & 1 == 1
            if drawn.get((x, y)) == 4:
                found.append(("CUT", side, x, y, mp, bp))
            elif not ok:
                found.append(("OUT-OF-LINE", side, x, y, mp, bp))
    return found


def main():
    total = 0
    for path in sys.argv[1:]:
        maps, belt, drawn = read(path)
        found = check(maps, belt, drawn)
        total += len(found)
        print("%s: %d map tree cells, %d belt tree cells, %d out of line or cut" % (path, len(maps), len(belt), len(found)))
        for f in found[:int(__import__("os").environ.get("BELTLINE_SHOW", "40"))]:
            print("  %-11s %s edge, belt cell %d,%d: map part %d beside belt part %d" % f)
    print("total: %d" % total)


if __name__ == "__main__":
    main()
