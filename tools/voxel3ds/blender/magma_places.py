#!/usr/bin/env python3
"""The Magma Hideout's machines: magma_places.py BUILDINGS.bin > places_magma.json

Their models (Emerald 3DS's) brought a flat picture of the floor round them; on the 4F another drill's picture lay in its place. It is taken
out: the engine draws the room's floor under a model's squares (the one in front of it), and the cliff behind it where the ground rises
(cave_levels.py: a machine stands on its last row, what is behind it is as beside it). Brennan: "top of machine is gone", "this needs
fixed"."""
import sys

from find_pieces import LAYOUTS, Old, dump, grid

FLOORS = 0x308, 0x3A2


def main():
    old, out = Old(sys.argv[1]), []
    for i, l in enumerate(LAYOUTS):
        if not l or 'MagmaHideout' not in l['name']:
            continue
        g = [[v & 0x3FF for v in r] for r in grid(i + 1)]
        for x, y, w, h in sorted(old.at.get(i + 1, [])):
            near = [g[y + h][x + k] for k in range(w) if y + h < len(g)] + [g[r][c] for r in (y + h - 1, y + h - 2) for c in (x - 1, x + w)
                                                                              if 0 <= c < len(g[0])]
            floor = next((v for v in near if v in FLOORS), FLOORS[0] if any(FLOORS[0] in r for r in g) else FLOORS[1])
            out.append({'map': l['name'].replace('_Layout', ''), 'onto': [[x, y, w, h]], 'without': [[x, y, x + w, y + h + .1, 0, .05, 1]],
                        'ground': '%03X' % floor})
    dump(out)


if __name__ == '__main__':
    main()
