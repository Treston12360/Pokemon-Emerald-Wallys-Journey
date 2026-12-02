#!/usr/bin/env python3
"""usage: treefloor.py [--last] BELT.bin BELT_TREES.bin
       treefloor.py --shots SHOTS_DIR      (each NAME.belt + NAME.trees run3d.sh keeps at a picture; implies --last)

--last: only the trees file's last assembly (a run over many places: the belt as it stood at the picture).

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
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--shots' in sys.argv:
        import glob, os
        total = 0
        for b in sorted(glob.glob(os.path.join(args[0], '*.belt'))):
            t = b[:-5] + '.trees'
            if b.endswith('.mvp.belt') or not os.path.exists(t):
                continue
            n = check(b, t, True, os.path.basename(b[:-5]))
            total += n
        print(f'total buried: {total}')
        return
    check(args[0], args[1], '--last' in sys.argv, None)


def check(belt_path, trees_path, last, name):
    d = np.fromfile(belt_path, '<f4')
    t = d[:len(d) // 18 * 18].reshape(-1, 3, 6)
    floor = t[np.isclose(t[:, 0, 5], 0.35, atol=0.01)]
    # the floor's height on a grid of tiles (x, drawn row z - y): highest point of any floor triangle in the cell
    fh = {}
    for tri in floor:
        for v in tri:
            k = (int(np.floor(v[0])), int(np.floor(v[2] - v[1] + 1e-4)))
            fh[k] = max(fh.get(k, -1e9), v[1])
    raw = open(trees_path, 'rb').read()
    i, feet, blocks = 0, {}, []
    while i + 4 <= len(raw):
        n = struct.unpack_from('<I', raw, i)[0]; i += 4
        if i + n * 24 > len(raw):
            break
        blocks.append((i, n)); i += n * 24
    for i, n in (blocks[-1:] if last else blocks):
        v = np.frombuffer(raw, '<f4', n * 6, i).reshape(-1, 6)
        for tri in v[:len(v) // 3 * 3].reshape(-1, 3, 6):
            k = (int(np.floor(tri[:, 0].mean())), int(np.floor((tri[:, 2] - tri[:, 1]).max() + 1e-4)))
            feet[k] = min(feet.get(k, 1e9), tri[:, 1].min())
    bad = {k: fh[k] - h for k, h in feet.items() if k in fh and fh[k] - h > 0.25}
    if name is None or bad:
        print(f'{name + ": " if name else ""}belt trees {len(feet)}, floor cells {len(fh)}, buried {len(bad)}')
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
    return len(bad)


if __name__ == '__main__':
    main()
