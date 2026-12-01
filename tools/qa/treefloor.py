#!/usr/bin/env python3
"""usage: treefloor.py BELT.bin BELT_TREES.bin

Project QA (Brennan 2026-11-30 21:53: the woods' hillsides past the maps a flat, stretched 2D tree picture with the
trees' tops poking through - "a common problem around the region"). Run the game with WJPC_DUMP_BELT=belt.bin and
WJPC_DUMP_BELT_TREES=trees.bin (run3d.sh dumps the belt; add the trees). The woods' floor is the belt's ground in the
crowns' shade (shade 0.35); a belt tree is its trunk and crown cards (trees.bin: per assembly a u32 count, then that
many vertices, 6 floats each). A tree whose foot stands more than 1/4 tile under the floor at its spot is buried:
the floor, painted with the crowns' drawing, shows over it. Reported per area of buried trees, with the worst depth.
"""
import struct
import sys
import numpy as np
from scipy import ndimage as nd


def main():
    d = np.fromfile(sys.argv[1], '<f4')
    t = d[:len(d) // 18 * 18].reshape(-1, 3, 6)
    floor = t[np.isclose(t[:, 0, 5], 0.35, atol=0.01)]
    # the floor's height on a grid of tiles (x, drawn row z - y): highest point of any floor triangle in the cell
    fh = {}
    for tri in floor:
        for v in tri:
            k = (int(np.floor(v[0])), int(np.floor(v[2] - v[1] + 1e-4)))
            fh[k] = max(fh.get(k, -1e9), v[1])
    raw = open(sys.argv[2], 'rb').read()
    i, feet = 0, {}
    while i + 4 <= len(raw):
        n = struct.unpack_from('<I', raw, i)[0]; i += 4
        v = np.frombuffer(raw, '<f4', n * 6, i).reshape(-1, 6); i += n * 24
        for tri in v[:len(v) // 3 * 3].reshape(-1, 3, 6):
            k = (int(np.floor(tri[:, 0].mean())), int(np.floor((tri[:, 2] - tri[:, 1]).max() + 1e-4)))
            feet[k] = min(feet.get(k, 1e9), tri[:, 1].min())
    bad = {k: fh[k] - h for k, h in feet.items() if k in fh and fh[k] - h > 0.25}
    print(f'belt trees {len(feet)}, floor cells {len(fh)}, buried {len(bad)}')
    if bad:
        xs = np.array([k[0] for k in bad]); zs = np.array([k[1] for k in bad])
        g = np.zeros((zs.max() - zs.min() + 3, xs.max() - xs.min() + 3), bool)
        g[zs - zs.min() + 1, xs - xs.min() + 1] = True
        lab, m = nd.label(nd.binary_dilation(g, np.ones((3, 3))))
        for j, sl in enumerate(nd.find_objects(lab)):
            cells = [(x, z) for (x, z) in bad if lab[z - zs.min() + 1, x - xs.min() + 1] == j + 1]
            if len(cells) >= 3:
                print(f'  {len(cells)} buried trees x {min(c[0] for c in cells)}-{max(c[0] for c in cells)} '
                      f'rows {min(c[1] for c in cells)}-{max(c[1] for c in cells)} worst {max(bad[c] for c in cells):.2f} tiles')


if __name__ == '__main__':
    main()
