#!/usr/bin/env python3
"""emptycells.py - find map tiles with nothing drawn over them at all (Project QA, pattern F: missing ground).

usage: emptycells.py NN [NN ...] [--res DIR] [--plan DIR] [--json OUT]

For each home map of batch NN (the maps PLAN/batchNN.txt warps to), every triangle of the map (ground pages, tree
pass ground - not the see-through tree cards -, models) is laid flat onto the map's tile grid the way the player sees it from above: x across, and the map
row = z minus the height (the game draws ground 'as far south as it is high'). A tile whose centre and four
quarter points are covered by no triangle at all has no ground, no tree-cell ground and no model over it: a hole
straight down. Upright walls (no area seen from above) are left out. Exact: no tolerance besides the 1/512 grid.
Tiles listed are map tiles (x, row), 0-based, inside the map's size from PLAN/presets.json.
"""
import argparse
import json
import os
import shutil
import sys
import tarfile
import tempfile

import numpy as np

PTS = ((0.5, 0.5), (0.25, 0.25), (0.75, 0.25), (0.25, 0.75), (0.75, 0.75))


def load(dump, key):
    out = []
    for f in sorted(os.listdir(dump)):
        if not f.startswith(key + '.'):
            continue
        layer = f[len(key) + 1:]
        if not (layer.isdigit() or layer in ('trees', 'models')):
            continue
        raw = np.fromfile(os.path.join(dump, f), '<f4')
        raw = raw[:raw.size // 18 * 18].reshape(-1, 3, 6).astype(np.float64)
        P = raw[:, :, 0:3]
        if layer == 'trees' and len(P):
            # tree cards are see-through cut-outs that lean over the tiles: only the tree-cell ground counts
            n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            L = np.linalg.norm(n, axis=1)
            P = P[(L > 0) & (np.abs(n[:, 1]) > 0.95 * L)]
        if len(P):
            out.append(P)
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def empty_tiles(P, w, h):
    P = P[np.isfinite(P).all(axis=(1, 2))]
    X = P[:, :, 0]
    R = P[:, :, 2] - P[:, :, 1]           # map row as seen from above
    cov = np.zeros((h, w, len(PTS)), bool)
    x0 = np.floor(X.min(1)).astype(int)
    x1 = np.floor(X.max(1)).astype(int)
    r0 = np.floor(R.min(1)).astype(int)
    r1 = np.floor(R.max(1)).astype(int)
    d = (R[:, 1] - R[:, 2]) * (X[:, 0] - X[:, 2]) + (X[:, 2] - X[:, 1]) * (R[:, 0] - R[:, 2])
    for t in np.flatnonzero(np.abs(d) > 1e-9):
        for cr in range(max(0, r0[t]), min(h - 1, r1[t]) + 1):
            for cx in range(max(0, x0[t]), min(w - 1, x1[t]) + 1):
                for k, (px, pr) in enumerate(PTS):
                    if cov[cr, cx, k]:
                        continue
                    x, r = cx + px, cr + pr
                    l0 = ((R[t, 1] - R[t, 2]) * (x - X[t, 2]) + (X[t, 2] - X[t, 1]) * (r - R[t, 2])) / d[t]
                    l1 = ((R[t, 2] - R[t, 0]) * (x - X[t, 2]) + (X[t, 0] - X[t, 2]) * (r - R[t, 2])) / d[t]
                    if l0 >= 0 and l1 >= 0 and l0 + l1 <= 1:
                        cov[cr, cx, k] = True
    return [(int(c), int(r)) for r, c in zip(*np.nonzero(~cov.any(axis=2)))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('nn', nargs='+', type=int)
    ap.add_argument('--res', default='/home/claude/qa/res1080')
    ap.add_argument('--plan', default='/home/claude/qa/plan')
    ap.add_argument('--tmp', default='/home/claude/qa/geom/tmp')
    ap.add_argument('--json')
    a = ap.parse_args()
    presets = json.load(open(os.path.join(a.plan, 'presets.json')))['maps']
    size = {'%d_%d' % (m['group'], m['num']): (m['name'], m['w'], m['h']) for m in presets}
    result = {}
    for nn in a.nn:
        B = os.path.join(a.res, 'batch%02d' % nn)
        if not os.path.exists(os.path.join(B, 'finished')):
            print('batch%02d not finished' % nn)
            continue
        keys = []
        for line in open(os.path.join(a.plan, 'batch%02d.txt' % nn)):
            p = line.split()
            if len(p) >= 3 and p[0] == 'warp' and '%s_%s' % (p[1], p[2]) not in keys:
                keys.append('%s_%s' % (p[1], p[2]))
        tmp = tempfile.mkdtemp(prefix='cells%02d_' % nn, dir=a.tmp)
        try:
            with tarfile.open(os.path.join(B, 'dump.tar.xz')) as t:
                t.extractall(tmp, filter='data')
            dump = os.path.join(tmp, 'dump') if os.path.isdir(os.path.join(tmp, 'dump')) else tmp
            for k in keys:
                if k not in size:
                    continue
                name, w, h = size[k]
                P = load(dump, k)
                if not len(P):
                    print('batch%02d %s %s: not in the dump' % (nn, k, name))
                    continue
                e = empty_tiles(P, w, h)
                result[k] = dict(name=name, batch=nn, w=w, h=h, empty=e)
                print('batch%02d %s %s (%dx%d): %d empty tiles %s' % (nn, k, name, w, h, len(e),
                                                                     ' '.join('%d,%d' % c for c in e[:40])))
                sys.stdout.flush()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    if a.json:
        old = json.load(open(a.json)) if os.path.exists(a.json) else {}
        old.update(result)
        json.dump(old, open(a.json, 'w'), indent=0)


if __name__ == '__main__':
    main()
