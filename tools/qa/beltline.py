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
RECT = re.compile(r"^MAPRECT (-?\d+) (-?\d+) (\d+) (\d+)")
WARP = re.compile(r"^WARP (\d+) (\d+) (-?\d+) (-?\d+)")


def read(path):
    """One place per test-script warp (cells are in the current map's frame): [(warp, maps, belt, drawn, rects)]."""
    places = []
    cur = None

    def start(name):
        places.append((name, {}, {}, {}, set()))
        return places[-1]

    cur = start("(start)")
    for line in open(path, errors="replace"):
        w = WARP.match(line)
        if w:
            cur = start("warp %s %s %s %s" % w.groups())
            continue
        r = RECT.match(line)
        if r:
            cur[4].add(tuple(int(v) for v in r.groups()))
            continue
        m = LINE.match(line)
        if not m:
            continue
        kind, x, y, part = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(5))
        if kind == "MAPTREE":
            cur[1][(x, y)] = part
        elif kind == "BELTTREE" and 0 <= part <= 3:
            cur[2][(x, y)] = part
        elif kind == "BELTLEVEL":
            cur[3][(x, y)] = part
    return [p for p in places if p[1] or p[2]]


def check(maps, belt, drawn, rects=()):
    found = []
    def in_map(x, y):
        return any(ox <= x < ox + w and oy <= y < oy + h for ox, oy, w, h in rects)
    # (the log covers the whole stay: a cell a map drew is a map's, whatever the belt drew there before it loaded)
    belt = {c: p for c, p in belt.items() if c not in maps and not in_map(*c)}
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


def map_at(rects, x, y):
    for ox, oy, w, h in sorted(rects):
        if ox <= x < ox + w and oy <= y < oy + h:
            return ox, oy
    return None


def main():
    import os
    show = int(os.environ.get("BELTLINE_SHOW", "40"))
    total = 0
    for path in sys.argv[1:]:
        for name, maps, belt, drawn, rects in read(path):
            found = check(maps, belt, drawn, rects)
            total += len(found)
            if not found:
                continue
            print("%s %s: %d cells out of line or cut" % (path, name, len(found)))
            # grouped by the map whose edge it is and the edge: one line per run of rows
            runs = {}
            for kind, side, x, y, mp, bp in found:
                at = map_at(rects, x - 1 if side == "east" else x + 1, y)
                runs.setdefault((at, side, x), []).append(y)
            for (at, side, x), ys in sorted(runs.items(), key=lambda r: str(r[0])):
                print("  map at %s, %s edge, belt column %d: rows %d-%d (%d cells)" % (at, side, x, min(ys), max(ys), len(ys)))
            for f in found[:show] if show > 40 else []:
                print("  %-11s %s edge, belt cell %d,%d: map part %d beside belt part %d" % f)
    print("total: %d" % total)


if __name__ == "__main__":
    main()
