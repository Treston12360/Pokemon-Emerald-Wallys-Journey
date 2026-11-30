#!/usr/bin/env python3
"""usage: treeflat.py RESULTS_DIR PLAN_DIR OUT_JSON   (run from the repo root)

Project QA Phase 9 (2D-to-3D audit): tree art laid flat on the ground where the same art stands as a 3D tree
elsewhere. For every map, the cells that have a tree card in the built mesh (the .trees dump: tilted crowns; a
card's foot at height h is drawn h rows south, so its cell is row = z - h) and the metatile of every cell (the
layout's map.bin). A metatile that is a 3D tree on some cell of some map with the same tileset pair, but has no tree
on another cell, is drawn there as flat ground art - a 2D tree painted on the ground (Brennan 2026-11-30: "Find 2D
trees ... embedded in ... the 3D ground"). The counts say how often each metatile is a tree and how often flat;
a metatile that is flat almost everywhere may be meant to be flat (a bush drawn on the ground)."""
import collections
import glob
import json
import os
import shutil
import struct
import sys
import tarfile
import tempfile

import numpy as np

RES, PLAN, OUT = sys.argv[1:4]
plan = json.load(open(os.path.join(PLAN, 'presets.json')))
maps = {'%d_%d' % (m['group'], m['num']): m for m in plan['maps']}
lay = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
home = {}
for b in sorted(glob.glob(os.path.join(PLAN, 'batch*.txt'))):
    for line in open(b):
        if line.startswith('warp'):
            _, g, n, _x, _y = line.split()
            home.setdefault('%s_%s' % (g, n), os.path.basename(b)[:-4])


def layout_of(name):
    mj = json.load(open('data/maps/%s/map.json' % name))
    return lay[mj['layout']]


def tree_cells(path, w, h):
    d = open(path, 'rb').read()
    n = len(d) // 72 * 72
    t = np.frombuffer(d[:n], dtype='<f4').reshape(-1, 3, 6).astype(np.float64)
    p = t[:, :, :3]
    nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    ny = np.abs(nrm[:, 1]) / (np.linalg.norm(nrm, axis=1) + 1e-12)
    cards = t[(ny > 0.3) & (ny <= 0.9)]
    cells = set()
    for c in cards:
        lo = c[:, 1].argmin()
        x, y, z = c[lo, 0], c[lo, 1], c[lo, 2]
        cx, cy = int(np.floor(c[:, 0].mean())), int(np.floor(z - y + 1e-3))
        for dy in (0, -1):          # (the foot sits on the cell's south edge)
            if 0 <= cx < w and 0 <= cy + dy < h:
                cells.add((cx, cy + dy))
    return cells


stats = collections.defaultdict(lambda: [0, 0, []])     # (tilesets, metatile) -> [tree cells, flat cells, examples]
for key, m in maps.items():
    if m['type'] not in ('MAP_TYPE_ROUTE', 'MAP_TYPE_CITY', 'MAP_TYPE_TOWN', 'MAP_TYPE_OCEAN_ROUTE', 'MAP_TYPE_UNDERGROUND'):
        continue
    b = home.get(key)
    if b is None or not os.path.exists(os.path.join(RES, b, 'dump.tar.xz')):
        continue
    L = layout_of(m['name'])
    w, h = L['width'], L['height']
    blk = open(L['blockdata_filepath'], 'rb').read()
    mt = [[struct.unpack_from('<H', blk, 2 * (y * w + x))[0] & 0x3FF for x in range(w)] for y in range(h)]
    tmp = tempfile.mkdtemp(prefix='tf', dir='/home/claude/qa')
    try:
        with tarfile.open(os.path.join(RES, b, 'dump.tar.xz')) as tf:
            members = [x for x in tf.getmembers() if x.name == 'dump/%s.trees' % key]
            if not members:
                continue
            tf.extractall(tmp, members=members, filter='data')
        cells = tree_cells(os.path.join(tmp, 'dump', key + '.trees'), w, h)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ts = (L['primary_tileset'], L['secondary_tileset'])
    for y in range(h):
        for x in range(w):
            s = stats[(ts, mt[y][x])]
            if (x, y) in cells:
                s[0] += 1
            else:
                s[1] += 1
                if len(s[2]) < 12:
                    s[2].append([m['name'], x, y])
out = []
for (ts, metatile), (tree, flat, ex) in stats.items():
    if tree >= 3 and flat >= 1:
        out.append({'tilesets': list(ts), 'metatile': '0x%03X' % metatile, 'as_tree': tree, 'flat': flat,
                    'share_flat': round(flat / (tree + flat), 3), 'examples': ex})
out.sort(key=lambda r: (r['share_flat'], -r['flat']))
json.dump(out, open(OUT, 'w'), indent=1)
print('%d metatiles drawn as 3D trees in some cells and flat in others' % len(out))
for r in out[:25]:
    print(r['metatile'], r['tilesets'][1].replace('gTileset_', ''), 'tree', r['as_tree'], 'flat', r['flat'], r['examples'][:3])
