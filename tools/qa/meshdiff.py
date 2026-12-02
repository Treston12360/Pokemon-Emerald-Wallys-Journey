#!/usr/bin/env python3
"""usage: meshdiff.py BEFORE_RESULTS AFTER_RESULTS PLAN_DIR OUT_JSON

Project QA: which maps a fix changed, exactly. Compares each map's built 3D mesh (dump.tar.xz of each batch,
WJPC_DUMP_TERRAIN_ALL) between two runs, in the batch that warps to the map (its home batch). Pictures of two
different builds cannot be compared pixel for pixel: building on a thread shifts timing, so people and leaves are
elsewhere; the mesh is exact. Per map: triangles added and removed per layer (as sets of exact triangles), and
the box (tiles) they lie in."""
import glob
import json
import os
import shutil
import sys
import tarfile
import tempfile

import numpy as np

A, B, PLAN, OUT = sys.argv[1:5]
plan = json.load(open(os.path.join(PLAN, 'presets.json')))
names = {'%d_%d' % (m['group'], m['num']): m['name'] for m in plan['maps']}
home = {}
for b in sorted(glob.glob(os.path.join(PLAN, 'batch*.txt'))):
    for line in open(b):
        if line.startswith('warp'):
            _, g, n, _x, _y = line.split()
            home.setdefault('%s_%s' % (g, n), os.path.basename(b)[:-4])


def tris(path):
    d = open(path, 'rb').read()
    n = len(d) // 72 * 72
    t = np.frombuffer(d[:n], dtype='<f4').reshape(-1, 18)
    return {tuple(np.round(r * 512).astype(np.int64)) for r in t}


def unpack(res, batch):
    p = os.path.join(res, batch, 'dump.tar.xz')
    if not os.path.exists(p):
        return None
    tmp = tempfile.mkdtemp(prefix='md', dir='/home/claude/qa')
    with tarfile.open(p) as tf:
        tf.extractall(tmp, filter='data')
    return tmp


out = json.load(open(OUT)) if os.path.exists(OUT) else {}
for batch in sorted(set(home.values())):
    mine = [k for k, v in home.items() if v == batch and k not in out]
    if not mine:
        continue
    ta, tb = unpack(A, batch), unpack(B, batch)
    if ta is None or tb is None:
        for t in (ta, tb):
            if t:
                shutil.rmtree(t, ignore_errors=True)
        continue
    try:
        for key in mine:
            res = {'map': names.get(key, key), 'layers': {}}
            for fa in glob.glob(os.path.join(ta, 'dump', key + '.*')) + glob.glob(os.path.join(tb, 'dump', key + '.*')):
                layer = fa.rsplit('.', 1)[1]
                if layer == 'origin' or layer in res['layers']:
                    continue
                pa, pb = os.path.join(ta, 'dump', key + '.' + layer), os.path.join(tb, 'dump', key + '.' + layer)
                sa = tris(pa) if os.path.exists(pa) else set()
                sb = tris(pb) if os.path.exists(pb) else set()
                add, rem = sb - sa, sa - sb
                if add or rem:
                    pts = np.array([t for t in add | rem], dtype=np.float64).reshape(-1, 3, 6)[:, :, :3] / 512.0
                    res['layers'][layer] = {'added': len(add), 'removed': len(rem),
                                            'box': [round(float(pts[:, :, 0].min()), 1), round(float(pts[:, :, 2].min()), 1),
                                                    round(float(pts[:, :, 0].max()), 1), round(float(pts[:, :, 2].max()), 1)]}
            out[key] = res
        json.dump(out, open(OUT, 'w'), indent=0)
    finally:
        shutil.rmtree(ta, ignore_errors=True)
        shutil.rmtree(tb, ignore_errors=True)
changed = {k: v for k, v in out.items() if v['layers']}
print('%d maps compared, %d changed' % (len(out), len(changed)))
for k, v in sorted(changed.items(), key=lambda kv: -sum(l['added'] + l['removed'] for l in kv[1]['layers'].values())):
    print(v['map'], {l: (d['added'], d['removed'], d['box']) for l, d in v['layers'].items()})
