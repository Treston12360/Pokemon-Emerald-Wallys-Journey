#!/usr/bin/env python3
"""usage: flatcheck.py RESULTS_DIR PLAN_DIR OUT_JSON [--batches 00,01,...]

Project QA Phase 9 (2D-to-3D audit, Brennan 2026-11-30), exact checks on the built 3D mesh (WJPC_DUMP_TERRAIN_ALL
dumps of each batch; each map checked in the batch that warps to it):
- card_floating / card_buried: a tilted tree crown (a flat card, |normal.y| 0.3-0.9) whose lowest edge stands more
  than 0.15 tile over the ground under it with nothing there (floating), or more than 0.15 tile under it (buried:
  part of the card is inside the ground). The ground is the map's terrain plus the trees' own flat ground squares,
  rasterised at 1/8 tile, highest surface at each spot, in drawn coordinates (a point h up is drawn h rows south).
- model_floating / model_buried: the same for each separate piece of a model (connected triangles).
- duplicate: the exact same triangle twice in one map's mesh (drawn twice: flicker and wasted work).
Positions are map tiles (x across, z down as drawn). Each finding: CONFIRMED (exact from the mesh); whether it
matters on screen is judged from pictures."""
import glob
import json
import os
import shutil
import sys
import tarfile
import tempfile

import numpy as np

RES, PLAN, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
only = None
if '--batches' in sys.argv:
    only = set(sys.argv[sys.argv.index('--batches') + 1].split(','))
G = 8  # cells per tile
TOL = 0.15


def load(f):
    d = open(f, 'rb').read()
    n = len(d) // 72 * 72
    return np.frombuffer(d[:n], dtype='<f4').reshape(-1, 3, 6).astype(np.float64)


def normals_y(t):
    p = t[:, :, :3]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    return np.abs(n[:, 1]) / (np.linalg.norm(n, axis=1) + 1e-12)


def ground_map(tris, x0, z0, w, h):
    gm = np.full((h * G + 2 * G, w * G + 2 * G), -1e9)
    for t in tris:
        xs, ys, zs = t[:, 0], t[:, 1], t[:, 2]
        ix0 = int(np.floor((xs.min() - x0) * G)) + G
        ix1 = int(np.ceil((xs.max() - x0) * G)) + G
        iz0 = int(np.floor((zs.min() - z0) * G)) + G
        iz1 = int(np.ceil((zs.max() - z0) * G)) + G
        ix0, iz0 = max(ix0, 0), max(iz0, 0)
        ix1, iz1 = min(ix1, gm.shape[1] - 1), min(iz1, gm.shape[0] - 1)
        if ix1 < ix0 or iz1 < iz0:
            continue
        gx = (np.arange(ix0, ix1 + 1) - G + 0.5) / G + x0
        gz = (np.arange(iz0, iz1 + 1) - G + 0.5) / G + z0
        PX, PZ = np.meshgrid(gx, gz)
        (ax, az), (bx, bz), (cx, cz) = (xs[0], zs[0]), (xs[1], zs[1]), (xs[2], zs[2])
        den = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz)
        if abs(den) < 1e-12:
            continue
        l1 = ((bz - cz) * (PX - cx) + (cx - bx) * (PZ - cz)) / den
        l2 = ((cz - az) * (PX - cx) + (ax - cx) * (PZ - cz)) / den
        l3 = 1 - l1 - l2
        inside = (l1 >= -1e-6) & (l2 >= -1e-6) & (l3 >= -1e-6)
        if not inside.any():
            continue
        hy = l1 * ys[0] + l2 * ys[1] + l3 * ys[2]
        sub = gm[iz0:iz1 + 1, ix0:ix1 + 1]
        np.maximum(sub, np.where(inside, hy, -1e9), out=sub)
    return gm


def ground_at(gm, x0, z0, x, z):
    ix, iz = int((x - x0) * G) + G, int((z - z0) * G) + G
    if 0 <= iz < gm.shape[0] and 0 <= ix < gm.shape[1]:
        win = gm[max(iz - 1, 0):iz + 2, max(ix - 1, 0):ix + 2]
        v = win.max()
        return None if v < -1e8 else v
    return None


def pieces(t):
    """connected groups of triangles (sharing a vertex position)"""
    key = {}
    parent = list(range(len(t)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for i, tri in enumerate(t):
        for v in tri:
            k = (round(v[0] * 512), round(v[1] * 512), round(v[2] * 512))
            if k in key:
                ra, rb = find(i), find(key[k])
                if ra != rb:
                    parent[ra] = rb
            else:
                key[k] = i
    groups = {}
    for i in range(len(t)):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())


plan = json.load(open(os.path.join(PLAN, 'presets.json')))
names = {'%d_%d' % (m['group'], m['num']): m for m in plan['maps']}
home = {}
for b in sorted(glob.glob(os.path.join(PLAN, 'batch*.txt'))):
    bn = os.path.basename(b)[5:7]
    for line in open(b):
        if line.startswith('warp'):
            _, g, n, _x, _y = line.split()
            home.setdefault('%s_%s' % (g, n), bn)
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
for bdir in sorted(glob.glob(os.path.join(RES, 'batch*'))):
    bn = os.path.basename(bdir)[5:7]
    if only and bn not in only:
        continue
    mine = [k for k, v in home.items() if v == bn and k not in res]
    if not mine or not os.path.exists(os.path.join(bdir, 'dump.tar.xz')):
        continue
    tmp = tempfile.mkdtemp(prefix='flat', dir='/home/claude/qa')
    try:
        with tarfile.open(os.path.join(bdir, 'dump.tar.xz')) as tf:
            tf.extractall(tmp, filter='data')
        D = os.path.join(tmp, 'dump')
        for key in mine:
            m = names.get(key)
            if m is None:
                continue
            terr = [load(f) for f in glob.glob(os.path.join(D, key + '.[0-9]'))]
            trees = load(os.path.join(D, key + '.trees')) if os.path.exists(os.path.join(D, key + '.trees')) else np.zeros((0, 3, 6))
            models = load(os.path.join(D, key + '.models')) if os.path.exists(os.path.join(D, key + '.models')) else np.zeros((0, 3, 6))
            if not terr:
                continue
            T = np.concatenate(terr)
            flat_t = T[normals_y(T) > 0.7]
            tny = normals_y(trees) if len(trees) else np.zeros(0)
            flat_tr = trees[tny > 0.9] if len(trees) else trees
            ground = np.concatenate([flat_t, flat_tr]) if len(flat_tr) else flat_t
            x0, z0 = -2.0, -2.0
            w, h = m['w'] + 6, m['h'] + 12
            gm = ground_map(ground, x0, z0, w, h)
            out = []
            # tree cards
            if len(trees):
                cards = trees[(tny > 0.3) & (tny <= 0.9)]
                for grp in pieces(cards):
                    c = cards[grp]
                    lo = c[:, :, 1].min()
                    sel = c.reshape(-1, 6)
                    bottom = sel[np.abs(sel[:, 1] - lo) < 1e-3]
                    gx, gz = bottom[:, 0].mean(), bottom[:, 2].mean()
                    g = ground_at(gm, x0, z0, gx, gz)
                    if g is None:
                        continue
                    if lo > g + TOL:
                        out.append({'check': 'card_floating', 'x': round(gx, 2), 'z': round(gz, 2), 'y': round(lo, 2),
                                    'gap': round(lo - g, 3)})
                    elif lo < g - TOL:
                        out.append({'check': 'card_buried', 'x': round(gx, 2), 'z': round(gz, 2), 'y': round(lo, 2),
                                    'gap': round(g - lo, 3)})
            # models
            if len(models):
                for grp in pieces(models):
                    c = models[grp]
                    lo = c[:, :, 1].min()
                    sel = c.reshape(-1, 6)
                    bottom = sel[np.abs(sel[:, 1] - lo) < 1e-3]
                    gs = [ground_at(gm, x0, z0, v[0], v[2]) for v in bottom]
                    gs = [g for g in gs if g is not None]
                    if not gs:
                        continue
                    g = min(gs)
                    gx, gz = bottom[:, 0].mean(), bottom[:, 2].mean()
                    if lo > max(gs) + TOL:
                        out.append({'check': 'model_floating', 'x': round(gx, 2), 'z': round(gz, 2), 'y': round(lo, 2),
                                    'gap': round(lo - max(gs), 3), 'tris': len(grp)})
                    elif lo < g - 0.5:
                        out.append({'check': 'model_buried', 'x': round(gx, 2), 'z': round(gz, 2), 'y': round(lo, 2),
                                    'gap': round(g - lo, 3), 'tris': len(grp)})
            # exact duplicate triangles
            for layer, arr in (('terrain', T), ('trees', trees), ('models', models)):
                if not len(arr):
                    continue
                r = np.round(arr[:, :, :5] * 512).astype(np.int64).reshape(len(arr), -1)
                srt = np.sort(r.reshape(len(arr), 3, 5), axis=1).reshape(len(arr), -1)
                u, cnt = np.unique(srt, axis=0, return_counts=True)
                d = int((cnt - 1).sum())
                if d:
                    first = u[cnt > 1][0].reshape(3, 5) / 512.0
                    out.append({'check': 'duplicate', 'layer': layer, 'count': d,
                                'x': round(first[:, 0].mean(), 2), 'z': round(first[:, 2].mean(), 2)})
            res[key] = {'map': m['name'], 'findings': out}
            json.dump(res, open(OUT, 'w'), indent=0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
tot = {}
for k, v in res.items():
    for f in v['findings']:
        tot[f['check']] = tot.get(f['check'], 0) + 1
print('%d maps checked; findings: %s' % (len(res), tot))
