#!/usr/bin/env python3
"""holedeep.py - look closely at gap-test holes of one batch picture (Project QA helper for deep.md).

usage: holedeep.py NN NAME [--home G_N] [--box X0 Y0 X1 Y1 ...] [--cells G_N|belt X0 X1 Z0 Z1 ...]
                   [--line G_N|belt x|z VALUE LO HI ...] [--res DIR]

For each hole box of picture NAME (default: all its holes and edge areas in gaps.json):
  - holecheck.analyse_hole (what borders it, nearest open edges) and holecheck.hole_outline (every open edge
    whose picture passes next to an empty sample = the hole's outline in 3D), in home-map cells (x, height, z).
--cells: every triangle (all layers, and the belt as drawn on this picture) whose centre is in the cell box, in
         home-map cells, with its kind (flat / slope / upright).
--line:  every triangle lying in the upright plane x = VALUE (or z = VALUE) between LO and HI along the other axis
         (home-map cells): what stands in that line (walls). 0 triangles = nothing closes it.
The batch's dump is unpacked to a temporary folder under /home/claude/qa/geom/tmp and deleted afterwards.
"""
import argparse
import json
import os
import shutil
import sys
import tarfile
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import holecheck  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))


def kind3(T):
    n = np.cross(T[1] - T[0], T[2] - T[0])
    L = np.linalg.norm(n)
    if L == 0:
        return 'zero'
    a = abs(n[1]) / L
    return 'flat' if a > 0.999 else 'upright' if a < 0.001 else 'slope'


def fmt(T, ho):
    return ' '.join('(%g, %g, %g)' % (round(p[0] - ho[0], 3), round(p[1], 3), round(p[2] - ho[1], 3)) for p in T)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('nn', type=int)
    ap.add_argument('name')
    ap.add_argument('--home')
    ap.add_argument('--box', nargs=4, type=int, action='append')
    ap.add_argument('--cells', nargs=5, action='append')
    ap.add_argument('--line', nargs=5, action='append')
    ap.add_argument('--no-holes', action='store_true')
    ap.add_argument('--res', default='/home/claude/qa/res1080')
    ap.add_argument('--tmp', default='/home/claude/qa/geom/tmp')
    a = ap.parse_args()
    B = os.path.join(a.res, 'batch%02d' % a.nn)
    shots = os.path.join(B, 'shots')
    os.makedirs(a.tmp, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='deep%02d_' % a.nn, dir=a.tmp)
    try:
        with tarfile.open(os.path.join(B, 'dump.tar.xz')) as t:
            t.extractall(tmp, filter='data')
        dump = os.path.join(tmp, 'dump') if os.path.isdir(os.path.join(tmp, 'dump')) else tmp
        fr = holecheck.load_frame(shots, a.name)
        from PIL import Image
        with Image.open(fr['pic']) as im:
            SW, SH = im.size
        sc = holecheck.Scene(dump, fr)
        R = holecheck.Raster(sc, fr, SW, SH, holecheck.load_tree_alpha(REPO))
        home = a.home or next(iter(fr['origins']))
        ho = fr['origins'].get(home, (0, 0))
        print('picture', a.name, 'home', home, 'origin', ho, 'belt shift', fr['bsx'], fr['bsz'],
              'maps on frame', sorted(fr['origins']))
        boxes = [tuple(b) for b in (a.box or [])]
        if not boxes and not a.no_holes:
            g = json.load(open(os.path.join(B, 'gaps.json'))).get(a.name, {})
            boxes = [tuple(h[1:5]) for h in g.get('holes', [])] + [tuple(e[1:5]) for e in g.get('edge_areas', [])]
        for b in boxes:
            print('\n=== box', b)
            r = holecheck.analyse_hole(R, sc, b, home)
            print(json.dumps({k: r[k] for k in r if k not in ('border',)}, default=str))
            for s in r.get('border', []):
                print('  border', s['source'], s['kind'], s['samples'], sorted(s['cells']), sorted(s['heights']))
            for e in holecheck.hole_outline(R, sc, b, home)[:40]:
                print('  open edge %-12s %-16s tri %6d  %s -> %s  (%.2f px)' % (e['source'], e['kind'], e['tri'],
                                                                             e['p'], e['q'], e['px_dist']))
        names = [s[1] for s in sc.sources]
        for c in a.cells or []:
            key, x0, x1, z0, z1 = c[0], float(c[1]), float(c[2]), float(c[3]), float(c[4])
            print('\n=== triangles of %s with centre in home cells x %g..%g, z %g..%g' % (key, x0, x1, z0, z1))
            for t in range(len(sc.P)):
                if names[sc.src[t]] != key:
                    continue
                cen = sc.P[t].mean(0)
                cx, cz = cen[0] - ho[0], cen[2] - ho[1]
                if x0 <= cx <= x1 and z0 <= cz <= z1:
                    print('  %-14s tri %6d %-7s %s' % (sc.sources[sc.src[t]][0], sc.tri[t], kind3(sc.P[t]),
                                                       fmt(sc.P[t], ho)))
        for c in a.line or []:
            key, ax, val, lo, hi = c[0], c[1], float(c[2]), float(c[3]), float(c[4])
            i, j = (0, 2) if ax == 'x' else (2, 0)
            off_i, off_j = (ho[0], ho[1]) if ax == 'x' else (ho[1], ho[0])
            print('\n=== triangles in the upright plane %s = %g (home cells), other axis %g..%g, source %s' %
                  (ax, val, lo, hi, key))
            n = 0
            for t in range(len(sc.P)):
                if key != 'all' and names[sc.src[t]] != key:
                    continue
                T = sc.P[t]
                if np.all(np.abs(T[:, i] - off_i - val) < 1.5 / 512):
                    o = T[:, j] - off_j
                    if o.max() > lo and o.min() < hi and np.ptp(T[:, 1]) > 1e-6:
                        n += 1
                        print('  %-14s tri %6d %-7s %s' % (sc.sources[sc.src[t]][0], sc.tri[t], kind3(T), fmt(T, ho)))
            print('  -> %d triangles' % n)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
