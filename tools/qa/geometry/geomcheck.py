#!/usr/bin/env python3
"""geomcheck.py - offline geometry checker for Wally's Journey 3D map dumps (Project QA).

usage: geomcheck.py DUMPDIR [--map G_N ...] [--json out.json] [--report out.md] [--repo REPO]
                    [--origins SHOT.origins] [--top N] [--no-coplanar] [--quiet]

DUMPDIR is what the game writes with WJPC_DUMP_TERRAIN_ALL=DUMPDIR (src/platform/voxel3d/voxel_gl.c, the map
build): per loaded map <group>_<num>.<page> (ground, one file per texture page), .trees, .models and .origin.
Each mesh file is a flat array of 6 float32 per corner (x, y, z, u, v, shade), 3 corners per triangle, in the
map's own cells (x east, z south, y up, in tiles). Positions are already rounded to 1/512 tile by the game
(QuantisePos, voxel_gl.c), so corners that are meant to meet are bit-identical: welding is exact.

Every finding is labelled
  CONFIRMED  the numbers prove the condition exactly (e.g. a measured gap between two surfaces that meet);
  SUSPECTED  a heuristic match that may be intended - needs a human look;
  INFO       counted, believed harmless (listed in the JSON, summarised in the report).
The 'score' is only an estimate of how visible a finding is, used to sort. See README.md.
"""
import argparse
import glob
import json
import math
import os
import sys
import time

import numpy as np

QS = 512                       # the game's position grid: 1/512 tile (VOXEL_POS_SCALE)
GAP_MAX = 0.05                 # open edges closer than this (tiles) are taken as meant to meet
OV_MIN = 2.0 / QS              # overlap along an edge below this is ignored (touching end to end)
NEAR_PLANE, FAR_PLANE, DEPTH_BITS = 0.5, 400.0, 24   # Perspective(..., 0.5f, 400.0f), GL_DEPTH_COMPONENT24
FOV_DEG = 35.0                 # VOXEL_CAMERA_FOV (voxel_camera.c)
PITCH_DEG = 40.0               # default camera pitch (voxel_camera.c, settings default 40)
VIEW_DIST = 17.0               # eye to player at default zoom: 13 tiles back, 10.9 up (AdaptDistance)
SEE_DIST = 45.0                # roughly the farthest ground in a normal view
TO_EYE = np.array([0.0, math.sin(math.radians(PITCH_DEG)), math.cos(math.radians(PITCH_DEG))])
RES = {'1080p': 1080, '1440p': 1440, '4K': 2160}


def px_per_tile(h, dist=VIEW_DIST):
    return h / (2.0 * dist * math.tan(math.radians(FOV_DEG / 2)))


def fight_distance(sep):
    """Camera distance (tiles) at which two parallel surfaces 'sep' tiles apart start to share depth values in a
    24-bit depth buffer (step ~ d^2 / (near * 2^24)), with a safety factor of 4 for rasteriser rounding."""
    if sep <= 0:
        return 0.0
    return math.sqrt(sep * NEAR_PLANE * (1 << DEPTH_BITS) / 4.0)


# ---------------------------------------------------------------------------------------------- repo / maps
class MapInfo:
    def __init__(self):
        self.by_key = {}       # 'g_n' -> dict(name, id, w, h, conns)
        self.by_id = {}        # 'MAP_ROUTE113' -> 'g_n'


def read_json(path):
    with open(path) as fh:
        return json.load(fh)


def load_map_info(repo):
    info = MapInfo()
    try:
        groups = read_json(os.path.join(repo, 'data/maps/map_groups.json'))
        layouts = {l['id']: l for l in read_json(os.path.join(repo, 'data/layouts/layouts.json'))['layouts']
                   if isinstance(l, dict) and 'id' in l}
    except (OSError, ValueError) as e:
        print('warning: map data not read (%s): map names, sizes and connections unknown' % e, file=sys.stderr)
        return info
    for gi, gname in enumerate(groups['group_order']):
        for ni, name in enumerate(groups.get(gname, [])):
            key = '%d_%d' % (gi, ni)
            d = {'name': name, 'id': None, 'w': None, 'h': None, 'conns': []}
            try:
                mj = read_json(os.path.join(repo, 'data/maps', name, 'map.json'))
                d['id'] = mj.get('id')
                lay = layouts.get(mj.get('layout'))
                if lay:
                    d['w'], d['h'] = lay.get('width'), lay.get('height')
                for c in mj.get('connections') or []:
                    if c.get('direction') in ('up', 'down', 'left', 'right'):
                        d['conns'].append((c['direction'], c['map'], int(c.get('offset', 0))))
            except (OSError, ValueError):
                pass
            info.by_key[key] = d
            if d['id']:
                info.by_id[d['id']] = key
    return info


# ---------------------------------------------------------------------------------------------- loading
GROUP_TERRAIN, GROUP_TREES, GROUP_MODELS = 0, 1, 2
GROUP_NAME = {0: 'terrain', 1: 'trees', 2: 'models'}


class MapMesh:
    """One dumped map: all its triangles merged, with where each came from."""

    def __init__(self, key, dumpdir, info, notes):
        self.key = key
        g, n = key.split('_')
        self.g, self.n = int(g), int(n)
        mi = info.by_key.get(key, {})
        self.name = mi.get('name') or '?'
        self.W, self.H = mi.get('w'), mi.get('h')
        self.conns = mi.get('conns', [])
        self.origin = None
        op = os.path.join(dumpdir, key + '.origin')
        if os.path.exists(op):
            try:
                with open(op) as fh:
                    a = fh.read().split()
                self.origin = (int(a[0]), int(a[1]))
            except (ValueError, IndexError):
                notes.append('%s: .origin file unreadable' % key)
        self.layer_names = []
        verts, lid = [], []
        mt_origin = os.path.getmtime(op) if os.path.exists(op) else None
        files = []
        for f in glob.glob(os.path.join(dumpdir, key + '.*')):
            ext = f[len(os.path.join(dumpdir, key)) + 1:]
            if ext == 'origin':
                continue
            if ext.isdigit():
                files.append((0, int(ext), 'page%s' % ext, f))
            elif ext in ('trees', 'models'):
                files.append((1 if ext == 'trees' else 2, 0, ext, f))
        files.sort()
        for grp, _, lname, f in files:
            raw = np.fromfile(f, dtype='<f4')
            if raw.size % 18:
                notes.append('%s %s: file size not a whole number of triangles (%d floats left over) - written '
                             'while being read?' % (key, lname, raw.size % 18))
            raw = raw[:raw.size // 18 * 18].reshape(-1, 3, 6)
            if mt_origin is not None and os.path.getmtime(f) < mt_origin - 30:
                notes.append('%s %s: file is %.0f s older than the map\'s .origin - may be left from an earlier '
                             'build of the map (a page that is now empty is not rewritten)' %
                             (key, lname, mt_origin - os.path.getmtime(f)))
            self.layer_names.append((lname, grp))
            verts.append(raw)
            lid.append(np.full(len(raw), len(self.layer_names) - 1, np.int32))
        if verts:
            V = np.concatenate(verts)
            self.layer = np.concatenate(lid)
            self.tri_index = np.concatenate([np.arange(len(v), dtype=np.int64) for v in verts])
        else:
            V = np.zeros((0, 3, 6), np.float32)
            self.layer = np.zeros(0, np.int32)
            self.tri_index = np.zeros(0, np.int64)
        self.group = np.array([g for _, g in self.layer_names], np.int32)[self.layer] if verts else \
            np.zeros(0, np.int32)
        self.P = V[:, :, 0:3].astype(np.float64)
        # surface class: the tree pass also lays each tree cell's ground (voxel_tree.c EmitGround / VoxelMesh_Top):
        # up-facing tree triangles are ground (opaque, part of the ground surface); the rest are the cards
        with np.errstate(invalid='ignore'):
            nrm = np.cross(self.P[:, 1] - self.P[:, 0], self.P[:, 2] - self.P[:, 0])
            upf = np.abs(nrm[:, 1]) > 0.95 * np.linalg.norm(nrm, axis=1)
        self.surf = self.group.copy()
        self.surf[(self.group == GROUP_TREES) & upf] = GROUP_TERRAIN
        self.UV = V[:, :, 3:5].astype(np.float64)
        self.S = V[:, :, 5].astype(np.float64)
        self.finite = np.isfinite(V).all(axis=(1, 2))
        Pf = np.where(np.isfinite(self.P), self.P, 0.0)
        Pf = np.clip(Pf, -1e6, 1e6)
        self.Q = np.rint(Pf * QS).astype(np.int64)
        off = np.abs(Pf * QS - self.Q)
        self.off_grid = int(((off > 1e-3).any(axis=(1, 2)) & self.finite).sum())
        self.world_off = (0, 0)       # set by place_maps (cells)

    def ntri(self):
        return len(self.P)

    def lname(self, t):
        return self.layer_names[self.layer[t]][0]

    def tri_lookup(self, layer_name, tri_index):
        """Merged triangle number from (layer name, triangle number in that layer's file)."""
        li = [n for n, _ in self.layer_names].index(layer_name)
        return int(np.flatnonzero(self.layer == li)[0] + tri_index)

    def Qw(self):
        ox, oz = self.world_off
        return self.Q + np.array([ox * QS, 0, oz * QS], np.int64)


def list_map_keys(dumpdir):
    keys = set()
    for f in os.listdir(dumpdir):
        base, _, ext = f.partition('.')
        parts = base.split('_')
        if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit() and ext:
            keys.add(base)
    return sorted(keys, key=lambda k: tuple(int(x) for x in k.split('_')))


def read_shot_origins(path):
    out = {}
    with open(path) as fh:
        lines = fh.readlines()
    for line in lines:
        p = line.split()
        if len(p) >= 4:
            out['%s_%s' % (p[0], p[1])] = (int(p[2]), int(p[3]))
    return out


def place_maps(maps, info, shot_origins, findings, notes):
    """World offset of every map. Maps joined by map.json connections are placed relative to each other the way
    the game does (voxel_world.c: up/down/left/right with the offset); the .origin files are checked against it.
    Returns the list of components (lists of keys) that are drawn together."""
    keys = set(maps)
    adj = {k: [] for k in keys}
    for k, m in maps.items():
        for direction, mid, off in m.conns:
            nk = info.by_id.get(mid)
            if nk in keys and m.W and maps[nk].W:
                nb = maps[nk]
                if direction == 'up':
                    d = (off, -nb.H)
                elif direction == 'down':
                    d = (off, m.H)
                elif direction == 'left':
                    d = (-nb.W, off)
                else:
                    d = (m.W, off)
                adj[k].append((nk, d))
                adj[nk].append((k, (-d[0], -d[1])))
    comps, seen = [], set()
    for root in sorted(keys, key=lambda k: tuple(int(x) for x in k.split('_'))):
        if root in seen:
            continue
        r = maps[root]
        base = shot_origins.get(root) or r.origin or (0, 0)
        pos = {root: base}
        stack, comp = [root], []
        seen.add(root)
        while stack:
            k = stack.pop()
            comp.append(k)
            for nk, d in adj[k]:
                want = (pos[k][0] + d[0], pos[k][1] + d[1])
                if nk not in pos:
                    pos[nk] = want
                    seen.add(nk)
                    stack.append(nk)
                elif pos[nk] != want:
                    notes.append('connections disagree on where %s goes (%s vs %s)' % (nk, pos[nk], want))
        for k in comp:
            maps[k].world_off = pos[k]
            have = shot_origins.get(k) or maps[k].origin
            if have is not None and have != pos[k] and len(comp) > 1:
                rel_have = (have[0] - base[0], have[1] - base[1])
                findings.append(dict(
                    check='origin', label='INFO', map=k, map_name=maps[k].name, layer='-', tri=-1,
                    x=0.0, y=0.0, z=0.0, size=float(abs(have[0] - pos[k][0]) + abs(have[1] - pos[k][1])),
                    size_text='%d,%d cells off' % (have[0] - pos[k][0], have[1] - pos[k][1]), score=0.0,
                    text='The map\'s .origin (%d,%d; %d,%d from %s) is not where its map.json connection puts it '
                         '(%d,%d). The dump\'s maps may have been built while different maps were the centre; '
                         'seams were checked at the connection position.' %
                         (have[0], have[1], rel_have[0], rel_have[1], root, pos[k][0], pos[k][1])))
        comps.append(sorted(comp))
    return comps, adj


# ---------------------------------------------------------------------------------------------- helpers
def finding(m, check, label, t, pos, size, size_text, score, text, **extra):
    d = dict(check=check, label=label, map=m.key, map_name=m.name,
             layer=m.lname(t) if t >= 0 else '-', tri=int(m.tri_index[t]) if t >= 0 else -1,
             x=round(float(pos[0]), 4), y=round(float(pos[1]), 4), z=round(float(pos[2]), 4),
             size=float(size), size_text=size_text, score=round(float(score), 2), text=text)
    d.update(extra)
    return d


def view_factor(normals):
    """How squarely the default camera looks at a face (0..1), faces drawn from both sides (no culling)."""
    n = normals / np.maximum(np.linalg.norm(normals, axis=-1, keepdims=True), 1e-12)
    return np.abs(n @ TO_EYE)


def hash_keys(*cols):
    """Combine integer columns into one uint64 key. Collisions only add candidate pairs (which are then tested
    exactly), never lose one."""
    h = np.full(len(cols[0]), 1469598103934665603, np.uint64)
    for c in cols:
        h ^= c.astype(np.int64).view(np.uint64)
        h *= np.uint64(1099511628211)
        h ^= h >> np.uint64(29)
    return h


def expand_cells(ids, lo, hi, maxcells=4096):
    """For items with integer cell ranges lo..hi (inclusive, shape (n,k)), return (item, cell columns...) rows
    for every cell each item covers."""
    span = hi - lo + 1
    span = np.maximum(span, 1)
    tot = np.prod(span, axis=1)
    big = tot > maxcells
    if big.any():
        # clamp absurd items (they will still be tested against what they share cells with)
        hi = np.where(big[:, None], lo + np.minimum(span, 64) - 1, hi)
        span = hi - lo + 1
        tot = np.prod(span, axis=1)
    item = np.repeat(np.arange(len(ids)), tot)
    local = np.arange(tot.sum()) - np.repeat(np.cumsum(tot) - tot, tot)
    cols = []
    rem = local
    for k in range(lo.shape[1] - 1, -1, -1):
        s = span[item, k]
        cols.append(lo[item, k] + rem % s)
        rem = rem // s
    cols.reverse()
    return ids[item], cols


def pairs_sharing_key(keys, ids, limit=40_000_000):
    """All pairs (a<b) of ids that share a key; returned as unique int64 pair codes a*N+b with N = ids.max()+1."""
    if len(keys) < 2:
        return np.zeros(0, np.int64), 1
    N = int(ids.max()) + 1
    order = np.argsort(keys, kind='stable')
    k = keys[order]
    e = ids[order].astype(np.int64)
    n = len(k)
    brk = np.flatnonzero(k[1:] != k[:-1]) + 1
    ends = np.concatenate([brk, [n]])
    sizes = np.diff(np.concatenate([[0], ends]))
    gend = np.repeat(ends, sizes)
    cnt = gend - np.arange(n) - 1
    out = []
    csum = np.cumsum(cnt)
    start = 0
    total = int(csum[-1]) if n else 0
    if total > limit * 4:
        raise MemoryError('too many candidate pairs (%d)' % total)
    while start < n:
        base = csum[start - 1] if start else 0
        stop = int(np.searchsorted(csum, base + limit, side='right'))
        stop = max(stop, start + 1)
        c = cnt[start:stop]
        I = np.repeat(np.arange(start, stop), c)
        if len(I):
            off = np.arange(len(I)) - np.repeat(np.cumsum(c) - c, c) + 1
            J = I + off
            a, b = e[I], e[J]
            lo, hi = np.minimum(a, b), np.maximum(a, b)
            keep = lo != hi
            out.append(np.unique(lo[keep] * N + hi[keep]))
        start = stop
    if not out:
        return np.zeros(0, np.int64), N
    return np.unique(np.concatenate(out)), N


# ---------------------------------------------------------------------------------------------- check 1
def check_bad_numbers(m, F, margin_info=0.5, margin_far=4.0, margin_wild=64.0):
    bad = ~m.finite
    for t in np.flatnonzero(bad)[:200]:
        p = np.nan_to_num(m.P[t].mean(axis=0), nan=0.0, posinf=0.0, neginf=0.0)
        F.append(finding(m, 'bad_number', 'CONFIRMED', t, p, 1, 'NaN/inf', 1000,
                         'A corner of this triangle is not a number (NaN or infinity): the GPU may draw a spike '
                         'across the screen or nothing.'))
    if bad.sum() > 200:
        F.append(finding(m, 'bad_number', 'CONFIRMED', -1, (0, 0, 0), int(bad.sum()), '%d triangles' % bad.sum(),
                         1000, 'More NaN/inf triangles than listed.'))
    if not m.W or not m.H:
        return
    P = m.P[m.finite]
    if not len(P):
        return
    idx = np.flatnonzero(m.finite)
    x, y, z = P[..., 0], P[..., 1], P[..., 2]
    dx = np.maximum(-x, x - m.W)
    # z is pushed south by height on drawn maps and by the map's base: allow z or z - y to be in the map
    dz1 = np.maximum(-z, z - m.H)
    dz2 = np.maximum(-(z - y), (z - y) - m.H)
    dz = np.minimum(dz1, dz2)
    out = np.maximum(dx, dz).max(axis=1)
    m.bounds_out = out
    for lvl, lo, hi, label, score, txt in (
            ('wild', margin_wild, np.inf, 'CONFIRMED', 600,
             'A corner lies %.0f cells outside the map\'s area: almost certainly a broken vertex (a long spike).'),
            ('far', margin_far, margin_wild, 'SUSPECTED', 20,
             'A corner lies %.1f cells outside the map\'s area. Edge pieces (seam skirts, the land past the edge) '
             'reach a little out; this far may be a stray vertex.')):
        sel = np.flatnonzero((out > lo) & (out <= hi))
        order = sel[np.argsort(-out[sel])]
        for t in order[:50]:
            F.append(finding(m, 'out_of_bounds', label, idx[t], P[t].mean(axis=0), out[t], '%.2f cells out' % out[t],
                             score + min(out[t], 100), txt % out[t]))
        if len(sel) > 50:
            F.append(finding(m, 'out_of_bounds', label, -1, (0, 0, 0), len(sel), '%d triangles' % len(sel),
                             score, 'Further triangles beyond %.0f cells (not listed one by one).' % lo))
    n_info = int(((out > margin_info) & (out <= margin_far)).sum())
    if n_info:
        F.append(finding(m, 'out_of_bounds', 'INFO', -1, (0, 0, 0), n_info, '%d triangles' % n_info, 0,
                         '%d triangles reach 0.5-4 cells past the map\'s edge (expected: edge skirts and the '
                         'pieces that join the next map or the land beyond).' % n_info))


# ---------------------------------------------------------------------------------------------- check 2
def tri_geometry(Q):
    """Exact integer cross products and float sizes of triangles given in 1/512 units."""
    e1 = Q[:, 1] - Q[:, 0]
    e2 = Q[:, 2] - Q[:, 0]
    cr = np.cross(e1, e2)
    area = np.linalg.norm(cr.astype(np.float64), axis=1) / 2.0 / (QS * QS)
    L = np.stack([np.linalg.norm((Q[:, (k + 1) % 3] - Q[:, k]).astype(np.float64), axis=1) / QS
                  for k in range(3)], axis=1)
    return cr, area, L


def check_degenerate(m, F, open_tris):
    """open_tris: per triangle, how many of its edges are open (used by no other triangle)."""
    Q = m.Q
    cr, area, L = tri_geometry(Q)
    m.cross, m.area = cr, area
    zero = (cr == 0).all(axis=1) & m.finite
    rep = zero & ((Q[:, 0] == Q[:, 1]).all(1) | (Q[:, 1] == Q[:, 2]).all(1) | (Q[:, 0] == Q[:, 2]).all(1))
    line = zero & ~rep
    Lmax = L.max(axis=1)
    alt = np.where(Lmax > 0, 2 * area / np.maximum(Lmax, 1e-12), 0.0)
    needle = m.finite & ~zero & (alt < 2.0 / QS) & (Lmax >= 0.25)
    m.zero_area = zero
    for mask, what in ((rep, 'two or three corners at the same point'), (line, 'all three corners on one line')):
        n = int(mask.sum())
        if n:
            per = {}
            for t in np.flatnonzero(mask):
                per.setdefault(m.lname(t), 0)
                per[m.lname(t)] += 1
            t0 = np.flatnonzero(mask)[0]
            F.append(finding(m, 'degenerate', 'INFO', t0, m.P[t0].mean(0), n, '%d triangles' % n, 0,
                             '%d zero-area triangles (%s; %s). They draw nothing, so they are invisible; '
                             'first one listed.' % (n, what, ', '.join('%s %d' % kv for kv in sorted(per.items())))))
    px4k = px_per_tile(RES['4K'])
    for t in np.flatnonzero(needle):
        w4 = alt[t] * px4k
        if open_tris[t] > 0:
            label, score = 'SUSPECTED', 10 + 20 * min(Lmax[t], 2.0) * float(view_factor(cr[t:t + 1].astype(float))[0])
            txt = ('Very thin triangle (%.4f tiles wide, %.2f long, about %.2f px wide at 4K) with an open edge: '
                   'drawn on its own it shows as a broken, flickering line (sparkles). Fine if it is a thin '
                   'wire/rail on purpose.' % (alt[t], Lmax[t], w4))
        else:
            label, score = 'INFO', 0
            txt = ('Very thin triangle (%.4f tiles wide, %.2f long) inside a closed surface: its neighbours '
                   'share all its edges, so no hole can show; harmless.' % (alt[t], Lmax[t]))
        F.append(finding(m, 'sliver', label, t, m.P[t].mean(0), alt[t], '%.4f wide x %.2f long' % (alt[t], Lmax[t]),
                         score, txt))


# ---------------------------------------------------------------------------------------------- check 3/4 setup
def open_edges(m, groups=(GROUP_TERRAIN, GROUP_MODELS)):
    """Weld corners exactly (the game's 1/512 grid) per surface group and find edges used by one triangle.
    Returns dict of arrays: tri, k (edge 0..2), and counts per triangle."""
    sel = np.flatnonzero(np.isin(m.surf, groups) & m.finite & ~m.zero_area)
    open_per_tri = np.zeros(m.ntri(), np.int32)
    res_t, res_k = [], []
    for grp in groups:
        s = sel[m.surf[sel] == grp]
        if not len(s):
            continue
        Q = m.Q[s].reshape(-1, 3)
        _, vid = np.unique(Q, axis=0, return_inverse=True)
        vid = vid.reshape(-1, 3).astype(np.int64)
        NV = int(vid.max()) + 1
        a = np.concatenate([vid[:, 0], vid[:, 1], vid[:, 2]])
        b = np.concatenate([vid[:, 1], vid[:, 2], vid[:, 0]])
        code = np.minimum(a, b) * NV + np.maximum(a, b)
        _, inv, cnt = np.unique(code, return_inverse=True, return_counts=True)
        once = cnt[inv] == 1
        tri_local = np.tile(np.arange(len(s)), 3)
        kk = np.repeat(np.arange(3), len(s))
        t = s[tri_local[once]]
        res_t.append(t)
        res_k.append(kk[once])
        np.add.at(open_per_tri, t, 1)
    if res_t:
        return np.concatenate(res_t), np.concatenate(res_k), open_per_tri
    return np.zeros(0, np.int64), np.zeros(0, np.int64), open_per_tri


class EdgeSet:
    """Open edges of several maps in world coordinates."""

    def __init__(self):
        self.A, self.B, self.C = [], [], []
        self.map, self.tri, self.grp = [], [], []

    def add(self, mi, m, t, k):
        Qw = m.Qw().astype(np.float64) / QS
        self.A.append(Qw[t, k])
        self.B.append(Qw[t, (k + 1) % 3])
        self.C.append(Qw[t, (k + 2) % 3])
        self.map.append(np.full(len(t), mi, np.int32))
        self.tri.append(t)
        self.grp.append(m.surf[t])

    def done(self):
        for name in ('A', 'B', 'C'):
            v = getattr(self, name)
            setattr(self, name, np.concatenate(v) if v else np.zeros((0, 3)))
        for name in ('map', 'tri', 'grp'):
            v = getattr(self, name)
            setattr(self, name, np.concatenate(v) if v else np.zeros(0, np.int64))
        self.joined = np.zeros(len(self.A), bool)
        return self

    FIELDS = ('A', 'B', 'C', 'map', 'tri', 'grp', 'joined')

    def subset(self, mask):
        sub = EdgeSet()
        for name in self.FIELDS:
            setattr(sub, name, getattr(self, name)[mask])
        return sub

    def mark_joined(self):
        """An edge open in one map's own mesh but matched corner for corner by an open edge of another map (in the
        world) is joined across the seam: not open."""
        if not len(self.A):
            return
        a = np.rint(self.A * QS).astype(np.int64)
        b = np.rint(self.B * QS).astype(np.int64)

        lo = np.where(((a[:, 0] < b[:, 0]) | ((a[:, 0] == b[:, 0]) & ((a[:, 1] < b[:, 1]) |
                       ((a[:, 1] == b[:, 1]) & (a[:, 2] <= b[:, 2])))))[:, None], a, b)
        hi = np.where((lo == a).all(1)[:, None], b, a)
        key = np.concatenate([lo, hi, self.grp[:, None].astype(np.int64)], axis=1)
        _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
        inv = inv.ravel()
        # joined only if the matching edges come from different maps
        multi = cnt[inv] >= 2
        if multi.any():
            idx = np.flatnonzero(multi)
            maps_per = {}
            for e in idx:
                maps_per.setdefault(inv[e], set()).add(int(self.map[e]))
            for e in idx:
                if len(maps_per[inv[e]]) > 1:
                    self.joined[e] = True



def pair_open_edges(E):
    """Candidate pairs of open edges whose boxes (grown by GAP_MAX) share a 1-tile cell, then the exact tests.
    Returns dict of arrays for pairs that run along each other within GAP_MAX."""
    n = len(E.A)
    if n < 2:
        return None
    lo = np.floor(np.minimum(E.A, E.B) - GAP_MAX).astype(np.int64)
    hi = np.floor(np.maximum(E.A, E.B) + GAP_MAX).astype(np.int64)
    ids, cols = expand_cells(np.arange(n), lo, hi)
    keys = hash_keys(*cols)
    codes, N = pairs_sharing_key(keys, ids)
    if not len(codes):
        return None
    i, j = codes // N, codes % N
    # same triangle: never a pair
    keep = ~((E.map[i] == E.map[j]) & (E.tri[i] == E.tri[j]))
    i, j = i[keep], j[keep]
    # make edge i the longer one (the one the shorter runs along)
    Li = np.linalg.norm(E.B[i] - E.A[i], axis=1)
    Lj = np.linalg.norm(E.B[j] - E.A[j], axis=1)
    sw = Lj > Li
    i, j = np.where(sw, j, i), np.where(sw, i, j)
    res = {'i': [], 'j': [], 'lo': [], 'hi': [], 'gap': [], 'gapmin': [], 'dot_in': [], 'side_i': [], 'side_j': [],
           'mid': []}
    for s in range(0, len(i), 2_000_000):
        a, b = i[s:s + 2_000_000], j[s:s + 2_000_000]
        Ae, Be, Ce = E.A[a], E.B[a], E.C[a]
        Af, Bf, Cf = E.A[b], E.B[b], E.C[b]
        d = Be - Ae
        L = np.linalg.norm(d, axis=1)
        u = d / L[:, None]
        df = Bf - Af
        Lf = np.linalg.norm(df, axis=1)
        uf = df / Lf[:, None]
        par = np.abs(np.einsum('ij,ij->i', u, uf))
        t0 = np.einsum('ij,ij->i', Af - Ae, u)
        t1 = np.einsum('ij,ij->i', Bf - Ae, u)
        lo_ = np.maximum(0, np.minimum(t0, t1))
        hi_ = np.minimum(L, np.maximum(t0, t1))
        ok = (par > 0.98) & (hi_ - lo_ > OV_MIN)
        if not ok.any():
            continue
        idx = np.flatnonzero(ok)
        Ae, Ce, u, uf, Af, Cf, lo_, hi_ = Ae[idx], Ce[idx], u[idx], uf[idx], Af[idx], Cf[idx], lo_[idx], hi_[idx]
        a, b = a[idx], b[idx]

        def on_f(p):
            return Af + uf * np.einsum('ij,ij->i', p - Af, uf)[:, None]
        pe_lo = Ae + u * lo_[:, None]
        pe_hi = Ae + u * hi_[:, None]
        pe_mid = (pe_lo + pe_hi) / 2
        g_lo = np.linalg.norm(on_f(pe_lo) - pe_lo, axis=1)
        g_hi = np.linalg.norm(on_f(pe_hi) - pe_hi, axis=1)
        gvec = on_f(pe_mid) - pe_mid
        gap = np.maximum(g_lo, g_hi)
        ok = gap < GAP_MAX
        if not ok.any():
            continue
        ie = Ce - Ae
        ie -= u * np.einsum('ij,ij->i', ie, u)[:, None]
        ie /= np.maximum(np.linalg.norm(ie, axis=1, keepdims=True), 1e-12)
        jf = Cf - Af
        jf -= uf * np.einsum('ij,ij->i', jf, uf)[:, None]
        jf /= np.maximum(np.linalg.norm(jf, axis=1, keepdims=True), 1e-12)
        gn = np.linalg.norm(gvec, axis=1)
        gdir = gvec / np.maximum(gn, 1e-12)[:, None]
        side_i = np.where(gn > 0.5 / QS, np.einsum('ij,ij->i', gdir, ie), -1.0)    # >0: F lies over E's own face
        side_j = np.where(gn > 0.5 / QS, -np.einsum('ij,ij->i', gdir, jf), -1.0)
        for name, val in (('i', a), ('j', b), ('lo', lo_), ('hi', hi_), ('gap', gap),
                          ('gapmin', np.minimum(g_lo, g_hi)), ('dot_in', np.einsum('ij,ij->i', ie, jf)),
                          ('side_i', side_i), ('side_j', side_j), ('mid', pe_mid + gvec / 2)):
            res[name].append(val[ok])
    if not res['i']:
        return None
    return {k: np.concatenate(v) for k, v in res.items()}


def classify_edge_pairs(E, R, maps_list, F, seam_stats):
    """Turn close open-edge pairs into crack / T-junction findings (one per longer edge)."""
    if R is None:
        return
    stacked = R['dot_in'] > 0.7          # both faces go the same way from the line: layered, not a join
    overl = (R['side_i'] > 0.3) | (R['side_j'] > 0.3)   # the other face reaches over this one: no hole
    tj = R['gap'] < 1.0 / (2 * QS)
    crack = ~tj & ~stacked & ~overl
    tjun = tj & ~stacked
    px = {r: px_per_tile(h) for r, h in RES.items()}
    for kind, mask in (('crack', crack), ('t_junction', tjun)):
        sel = np.flatnonzero(mask)
        if not len(sel):
            continue
        # one finding per longer edge: sum the overlap, keep the widest gap
        order = sel[np.lexsort((-R['gap'][sel], R['i'][sel]))]
        first = np.concatenate([[True], R['i'][order][1:] != R['i'][order][:-1]])
        grp_start = np.flatnonzero(first)
        ovl = R['hi'][order] - R['lo'][order]
        tot_ov = np.add.reduceat(ovl, grp_start)
        for gi, s in enumerate(grp_start):
            p = order[s]
            ei, ej = R['i'][p], R['j'][p]
            mi, mj = E.map[ei], E.map[ej]
            m, mo = maps_list[mi], maps_list[mj]
            t = int(E.tri[ei])
            ox, oz = m.world_off
            mid = R['mid'][p] - np.array([ox, 0, oz])
            gap = float(R['gap'][p])
            L = float(tot_ov[gi])
            cross_map = mi != mj
            n_i = m.cross[t].astype(float)
            vf = float(view_factor(n_i[None])[0])
            tri_o = int(E.tri[ej])
            partner = dict(partner_map=mo.key, partner_layer=mo.lname(tri_o), partner_tri=int(mo.tri_index[tri_o]))
            where = ' between %s (%s) and %s (%s)' % (m.name, m.lname(t), mo.name, mo.lname(tri_o)) if cross_map \
                else ' between %s and %s' % (m.lname(t), mo.lname(tri_o))
            if kind == 'crack':
                w = {r: gap * px[r] for r in px}
                score = (40 + 60 * min(1.0, gap / 0.01)) * min(1.0, 0.3 + L) * (0.5 + 0.5 * vf)
                look = 'a line of background %.1f px wide at 4K (%.1f at 1080p) at normal zoom' % (w['4K'], w['1080p']) \
                    if w['4K'] >= 0.5 else 'thinner than a pixel at 4K: shows as sparkles that come and go'
                txt = ('Gap of %.4f tiles%s, along %.2f tiles: the two surfaces meet but their edges are not joined, '
                       'so %s.' % (gap, where, L, look))
                F.append(finding(m, 'seam_crack' if cross_map else 'crack', 'CONFIRMED', t, mid, gap,
                                 '%.4f gap x %.2f long' % (gap, L), score, txt, gap=gap, length=L,
                                 gap_px_4k=round(w['4K'], 2), gap_px_1080p=round(w['1080p'], 2), **partner))
            else:
                score = 12 * min(1.0, 0.3 + L) * (0.5 + 0.5 * vf)
                txt = ('T-junction%s along %.2f tiles: a corner of one surface sits in the middle of the other\'s edge '
                       'instead of on a shared corner. No gap in the numbers, but GPUs round the two edges '
                       'differently, so single pixels of background can flicker along it.' % (where, L))
                F.append(finding(m, 'seam_t_junction' if cross_map else 't_junction', 'CONFIRMED', t, mid, L,
                                 '%.2f long' % L, score, txt, length=L, **partner))
            if cross_map:
                key = tuple(sorted((m.key, mo.key)))
                seam_stats.setdefault(key, {}).setdefault(kind, 0)
                seam_stats[key][kind] += 1
    return dict(stacked=int(stacked.sum()), overlapping=int((overl & ~stacked & ~tj).sum()))


# ---------------------------------------------------------------------------------------------- check 5
def plane_data(Qw, valid):
    """Exact integer plane (primitive normal, offset) for each triangle."""
    e1 = Qw[:, 1] - Qw[:, 0]
    e2 = Qw[:, 2] - Qw[:, 0]
    n = np.cross(e1, e2)
    g = np.gcd(np.gcd(np.abs(n[:, 0]), np.abs(n[:, 1])), np.abs(n[:, 2]))
    g = np.where(g == 0, 1, g)
    n = n // g[:, None]
    sgn = np.where(n[:, 0] != 0, np.sign(n[:, 0]), np.where(n[:, 1] != 0, np.sign(n[:, 1]), np.sign(n[:, 2])))
    sgn = np.where(sgn == 0, 1, sgn)
    n = n * sgn[:, None]
    c = np.einsum('ij,ij->i', n, Qw[:, 0])
    nl = np.linalg.norm(n.astype(np.float64), axis=1)
    off = c / np.maximum(nl, 1e-12) / QS        # tiles
    dom = np.argmax(np.abs(n), axis=1)
    return n, c, nl, off, dom


def affine_maps(P2, vals):
    """Per triangle affine map value = a*x + b*y + c from its three corners (P2: (T,3,2), vals: (T,3,k))."""
    A = np.concatenate([P2, np.ones(P2.shape[:2] + (1,))], axis=2)
    det = np.linalg.det(A)
    A = np.where(np.abs(det)[:, None, None] < 1e-12, np.eye(3)[None], A)
    return np.linalg.solve(A, vals)          # (T,3,k)


def clip_area(a, b):
    """Area of intersection of two 2D triangles (convex clip)."""
    def area(poly):
        s = 0.0
        for k in range(len(poly)):
            x1, y1 = poly[k]
            x2, y2 = poly[(k + 1) % len(poly)]
            s += x1 * y2 - x2 * y1
        return s / 2

    def clip(poly, p, q, sign):
        out = []
        for k in range(len(poly)):
            c, d = poly[k], poly[(k + 1) % len(poly)]
            fc = sign * ((q[0] - p[0]) * (c[1] - p[1]) - (q[1] - p[1]) * (c[0] - p[0]))
            fd = sign * ((q[0] - p[0]) * (d[1] - p[1]) - (q[1] - p[1]) * (d[0] - p[0]))
            if fc >= 0:
                out.append(c)
            if (fc >= 0) != (fd >= 0):
                t = fc / (fc - fd)
                out.append((c[0] + t * (d[0] - c[0]), c[1] + t * (d[1] - c[1])))
        return out
    poly = [tuple(p) for p in a]
    sign = 1 if area([tuple(p) for p in b]) >= 0 else -1
    for k in range(3):
        if not poly:
            return 0.0, None
        poly = clip(poly, b[k], b[(k + 1) % 3], sign)
    if len(poly) < 3:
        return 0.0, None
    return abs(area(poly)), np.mean(np.array(poly), axis=0)


def check_coplanar(m_list, sel_list, F, cross_only=False, near_max=1.0 / 32, max_clip=30000):
    """Overlapping triangles in one plane (any orientation) or parallel planes closer than near_max tiles.
    m_list/sel_list: maps and which of their triangles to use (one map for the per-map check; two for a seam)."""
    Qw = np.concatenate([m.Qw()[s] for m, s in zip(m_list, sel_list)])
    if len(Qw) < 2:
        return 0
    src = np.concatenate([np.full(len(s), k, np.int32) for k, s in enumerate(sel_list)])
    tri = np.concatenate(sel_list)
    UV = np.concatenate([m.UV[s] for m, s in zip(m_list, sel_list)])
    S = np.concatenate([m.S[s] for m, s in zip(m_list, sel_list)])[..., None]
    lay = np.concatenate([np.array([hash((m.key if cross_only else '', m.lname(t))) for t in s], np.int64)
                          if len(s) else np.zeros(0, np.int64) for m, s in zip(m_list, sel_list)])
    grp = np.concatenate([m.surf[s] for m, s in zip(m_list, sel_list)])
    n, c, nl, off, dom = plane_data(Qw, None)
    T = len(Qw)
    # 2D coordinates in the plane: drop the dominant axis
    ax = np.array([[1, 2], [0, 2], [0, 1]])[dom]
    P = Qw.astype(np.float64) / QS
    P2 = np.take_along_axis(P, np.repeat(ax[:, None, :], 3, axis=1), axis=2)
    lo = np.floor(P2.min(axis=1)).astype(np.int64)
    hi = np.floor(P2.max(axis=1)).astype(np.int64)
    b = np.floor(off * 32).astype(np.int64)
    nid = hash_keys(n[:, 0], n[:, 1], n[:, 2]).view(np.int64)
    ids = np.arange(T)
    ids2, cols = expand_cells(ids, lo, hi)
    keys = np.concatenate([hash_keys(nid[ids2], b[ids2], *cols), hash_keys(nid[ids2], b[ids2] + 1, *cols)])
    codes, N = pairs_sharing_key(keys, np.concatenate([ids2, ids2]))
    if not len(codes):
        return 0
    i, j = codes // N, codes % N
    keep = (n[i] == n[j]).all(axis=1) & (np.abs(off[i] - off[j]) < near_max)
    if cross_only:
        keep &= src[i] != src[j]
    i, j = i[keep], j[keep]
    if not len(i):
        return 0
    # separating-axis test in the plane's 2D projection
    A, B = P2[i], P2[j]

    def axes(X):
        e = np.roll(X, -1, axis=1) - X
        a = np.stack([-e[..., 1], e[..., 0]], axis=-1)
        return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
    AX = np.concatenate([axes(A), axes(B)], axis=1)       # (K,6,2)
    pa = np.einsum('kad,kpd->kap', AX, A)
    pb = np.einsum('kad,kpd->kap', AX, B)
    ov = np.minimum(pa.max(2), pb.max(2)) - np.maximum(pa.min(2), pb.min(2))
    pen = ov.min(axis=1)
    hit = pen > 1.0 / 1024
    i, j, pen = i[hit], j[hit], pen[hit]
    if not len(i):
        return 0
    exact = c[i] == c[j]
    sep = np.abs(off[i] - off[j])
    # same look? compare texture coordinates and shade as affine functions of position, at both centroids
    mUV = affine_maps(P2, np.concatenate([UV, S], axis=2))
    def ev(M, pts):
        return np.einsum('kp,kpc->kc', np.concatenate([pts, np.ones((len(pts), 1))], axis=1), M)
    cA, cB = P2[i].mean(1), P2[j].mean(1)
    duv = np.maximum(np.abs(ev(mUV[i], cA) - ev(mUV[j], cA)).max(1), np.abs(ev(mUV[i], cB) - ev(mUV[j], cB)).max(1))
    dshade = np.maximum(np.abs(ev(mUV[i][:, :, 2:], cA) - ev(mUV[j][:, :, 2:], cA)).max(1), 0)
    duv_tex = np.maximum(np.abs(ev(mUV[i][:, :, :2], cA) - ev(mUV[j][:, :, :2], cA)).max(1),
                         np.abs(ev(mUV[i][:, :, :2], cB) - ev(mUV[j][:, :, :2], cB)).max(1))
    same_tex_layer = lay[i] == lay[j]
    vf = view_factor(n[i].astype(np.float64))
    count = 0
    order = np.argsort(-(pen * (exact * 10 + 1)))
    nclip = 0
    for q in order:
        a, bq = i[q], j[q]
        ma, mb = m_list[src[a]], m_list[src[bq]]
        ta, tb = int(tri[a]), int(tri[bq])
        if nclip < max_clip:
            ar, cen = clip_area(P2[a], P2[bq])
            nclip += 1
            if ar < 1e-5:
                continue
        else:
            ar, cen = float(pen[q]) ** 2, None
        cen3 = P[a].mean(0)
        if cen is not None:
            # back to 3D: put the 2D centroid on triangle a's plane
            d0 = dom[a]
            pt = np.zeros(3)
            pt[ax[a]] = cen
            nn = n[a].astype(np.float64)
            pt[d0] = (c[a] / QS - nn[ax[a][0]] * cen[0] - nn[ax[a][1]] * cen[1]) / nn[d0]
            cen3 = pt
        ox, oz = ma.world_off
        pos = cen3 - np.array([ox, 0, oz])
        partner = dict(partner_map=mb.key, partner_layer=mb.lname(tb), partner_tri=int(mb.tri_index[tb]))
        where = '%s and %s' % (ma.lname(ta), mb.lname(tb)) if ma is mb else \
            '%s (%s) and %s (%s)' % (ma.name, ma.lname(ta), mb.name, mb.lname(tb))
        alpha = grp[a] == GROUP_TREES or grp[bq] == GROUP_TREES
        chk = 'seam_coplanar' if ma is not mb else 'coplanar'
        if exact[q]:
            if same_tex_layer[q] and duv[q] < 1e-4:
                label, score = 'INFO', 0
                txt = ('Two identical triangles drawn on top of each other (%s, %.3f sq. tiles): same picture, '
                       'same shade, so nothing flickers; only wasted drawing.' % (where, ar))
            elif same_tex_layer[q] and duv_tex[q] < 1e-4:
                label = 'SUSPECTED' if alpha else 'CONFIRMED'
                score = (10 + 40 * min(1.0, math.sqrt(ar) / 0.5)) * (0.5 + 0.5 * vf[q])
                txt = ('Two triangles in exactly the same plane (%s, overlap %.3f sq. tiles) with the same picture '
                       'but different shading (%.3f): the brightness can flicker as the camera moves.' %
                       (where, ar, dshade[q]))
            else:
                label = 'SUSPECTED' if alpha else 'CONFIRMED'
                score = (20 + 100 * min(1.0, math.sqrt(ar) / 0.5)) * (0.5 + 0.5 * vf[q]) * (0.5 if alpha else 1.0)
                txt = ('Two triangles in exactly the same plane overlap by %.3f sq. tiles (%s) with different '
                       'pictures: z-fighting - the two pictures flicker through each other as the camera moves.%s'
                       % (ar, where, ' (a tree card: fine if the overlapping part is see-through)' if alpha else ''))
            F.append(finding(ma, chk, label, ta, pos, ar, '%.3f sq. tiles, same plane' % ar, score, txt,
                             separation=0.0, **partner))
        else:
            fd = fight_distance(sep[q])
            if same_tex_layer[q] and duv[q] < 1e-4:
                continue
            if fd < SEE_DIST:
                label, score = 'SUSPECTED', (10 + 40 * min(1.0, math.sqrt(ar) / 0.5)) * (0.5 + 0.5 * vf[q])
                txt = ('Two parallel surfaces only %.5f tiles apart overlap by %.3f sq. tiles (%s): a 24-bit depth '
                       'buffer may not keep them apart beyond about %.0f tiles from the camera (normal view: ~17).'
                       % (sep[q], ar, where, fd))
            else:
                label, score = 'INFO', 0
                txt = ('Two parallel surfaces %.4f tiles apart overlap (%s, %.3f sq. tiles); far enough apart for '
                       'the depth buffer up to about %.0f tiles away, so no flicker expected.' % (sep[q], where, ar, fd))
            F.append(finding(ma, chk, label, ta, pos, sep[q], '%.5f apart, %.3f sq. tiles' % (sep[q], ar), score, txt,
                             separation=float(sep[q]), fight_distance=round(fd, 1), **partner))
        count += 1
    return count


# ---------------------------------------------------------------------------------------------- check 7
def check_uv(m, F):
    sel = np.flatnonzero((m.group == GROUP_TERRAIN) & m.finite & ~m.zero_area)
    if not len(sel):
        return
    UV = m.UV[sel]
    bad = ((UV < -1e-4) | (UV > 1 + 1e-4)).any(axis=(1, 2))
    for t in sel[bad][:50]:
        uv = m.UV[t]
        F.append(finding(m, 'uv_range', 'CONFIRMED', t, m.P[t].mean(0), float(np.abs(uv - 0.5).max() - 0.5),
                         'u %.3f..%.3f v %.3f..%.3f' % (uv[:, 0].min(), uv[:, 0].max(), uv[:, 1].min(), uv[:, 1].max()),
                         50, 'Texture coordinates outside the atlas page (0..1): the edge pixels of the page get '
                             'smeared over this triangle.'))
    if bad.sum() > 50:
        F.append(finding(m, 'uv_range', 'CONFIRMED', -1, (0, 0, 0), int(bad.sum()), '%d triangles' % bad.sum(), 50,
                         'More triangles with texture coordinates off the page than listed.'))
    # texel density: atlas pixels per tile (a ground tile is 16 px over 1 tile)
    px = np.stack([UV[..., 0] * 512, (1 - UV[..., 1]) * 256], axis=-1)
    e1, e2 = px[:, 1] - px[:, 0], px[:, 2] - px[:, 0]
    uva = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    wa = m.area[sel]
    dens = np.sqrt(uva / np.maximum(wa, 1e-12))
    m.uv_density = dens
    # slot crossing: the picture spans two 16 px atlas slots
    smin = np.floor((px.min(axis=1) + 0.5) / 16)
    smax = np.floor((px.max(axis=1) - 0.5) / 16)
    cross = (smax > smin).any(axis=1) & ~bad
    n = int(cross.sum())
    if n:
        ts = sel[cross]
        t0 = ts[0]
        F.append(finding(m, 'uv_slot', 'SUSPECTED', t0, m.P[t0].mean(0), n, '%d triangles' % n, 3,
                         '%d ground triangles take their picture from more than one 16x16 atlas tile (by more than '
                         'half a pixel). Fine for art drawn across tiles; otherwise a strip of the neighbouring '
                         'tile\'s art shows. First one listed; all in the JSON (uv_slot_tris).' % n,
                         uv_slot_tris=[[m.lname(t), int(m.tri_index[t])] for t in ts[:500]]))
    med = float(np.median(dens)) if len(dens) else 0
    odd = (dens < med / 6) | (dens > med * 6)
    odd &= (wa > 0.01) & (dens > 0)
    for t in sel[odd][np.argsort(-np.abs(np.log(dens[odd] / med)))][:20]:
        k = np.flatnonzero(sel == t)[0]
        F.append(finding(m, 'uv_stretch', 'SUSPECTED', t, m.P[t].mean(0), dens[k],
                         '%.1f px/tile (map median %.1f)' % (dens[k], med), 4,
                         'The picture on this triangle is %s (%.1f atlas pixels per tile; most of the map: %.1f). '
                         'Fine for a deliberately stretched cliff face, otherwise a smeared texture.' %
                         ('stretched' if dens[k] < med else 'squashed', dens[k], med)))


# ---------------------------------------------------------------------------------------------- visibility
def eye_dirs():
    """Directions from a point toward the game camera: the default pitch at the picture's centre, and the
    picture's top/bottom (pitch -/+ half the 35 degree field of view) and sides (about 25 degrees of yaw)."""
    out = []
    for p, yaw in ((PITCH_DEG, 0), (PITCH_DEG - FOV_DEG / 2, 0), (PITCH_DEG + FOV_DEG / 2, 0),
                   (PITCH_DEG, 25), (PITCH_DEG, -25)):
        pr, yr = math.radians(p), math.radians(yaw)
        out.append(np.array([math.cos(pr) * math.sin(yr), math.sin(pr), math.cos(pr) * math.cos(yr)]))
    return out


class RayScene:
    """Triangles of the maps drawn together, in world tiles, on a 1-tile grid (x, z) for ray casting."""

    def __init__(self, maps_list, comp_idx):
        P, gid, opaque = [], [], []
        self.base = {}
        n = 0
        for mi in comp_idx:
            m = maps_list[mi]
            ok = m.finite & ~m.zero_area
            self.base[mi] = n
            Pw = m.Qw().astype(np.float64) / QS
            Pw[~ok] = np.nan
            P.append(Pw)
            opaque.append(m.surf != GROUP_TREES)
            n += m.ntri()
        self.P = np.concatenate(P) if P else np.zeros((0, 3, 3))
        self.opaque = np.concatenate(opaque) if opaque else np.zeros(0, bool)
        valid = np.isfinite(self.P).all(axis=(1, 2))
        self.valid = valid
        self.maxy = float(np.nanmax(self.P[..., 1])) if valid.any() else 0.0
        ids = np.flatnonzero(valid)
        lo = np.floor(self.P[ids][:, :, [0, 2]].min(1) - 0.3).astype(np.int64)
        hi = np.floor(self.P[ids][:, :, [0, 2]].max(1) + 0.3).astype(np.int64)
        it, cols = expand_cells(ids, lo, hi)
        key = hash_keys(cols[0], cols[1])
        order = np.argsort(key, kind='stable')
        self.ckey = key[order]
        self.ctri = it[order]

    def gid(self, mi, t):
        return self.base[mi] + t

    def cast(self, O, D, tmin, tmax, exclude, opaque_only=True, step=0.25, chunk=3_000_000):
        """First hit along each ray O + t D (t in tmin..tmax). exclude: (Q,k) triangle ids to ignore.
        Returns (t, triangle id) with t = inf / id -1 for no hit."""
        Qn = len(O)
        best_t = np.full(Qn, np.inf)
        best_id = np.full(Qn, -1, np.int64)
        if not Qn or not len(self.ckey):
            return best_t, best_id
        nst = np.maximum(1, np.ceil((tmax - tmin) / step).astype(np.int64) + 1)
        nst = np.minimum(nst, 400)
        q = np.repeat(np.arange(Qn), nst)
        k = np.arange(nst.sum()) - np.repeat(np.cumsum(nst) - nst, nst)
        tt = np.repeat(tmin, nst) + k * step
        pts = O[q] + D[q] * tt[:, None]
        cx, cz = np.floor(pts[:, 0]).astype(np.int64), np.floor(pts[:, 2]).astype(np.int64)
        key = hash_keys(cx, cz)
        qk = np.unique(np.stack([q, key.view(np.int64)], 1), axis=0)
        qq, kk = qk[:, 0], qk[:, 1].view(np.uint64)
        a = np.searchsorted(self.ckey, kk, 'left')
        b = np.searchsorted(self.ckey, kk, 'right')
        cnt = b - a
        for s in range(0, len(qq), max(1, chunk // max(1, int(cnt.mean()) + 1))):
            sl = slice(s, s + max(1, chunk // max(1, int(cnt.mean()) + 1)))
            c = cnt[sl]
            Q2 = np.repeat(qq[sl], c)
            pos = np.repeat(a[sl], c) + (np.arange(c.sum()) - np.repeat(np.cumsum(c) - c, c))
            T = self.ctri[pos]
            keep = np.ones(len(T), bool)
            for col in range(exclude.shape[1]):
                keep &= T != exclude[Q2, col]
            if opaque_only:
                keep &= self.opaque[T]
            Q2, T = Q2[keep], T[keep]
            if not len(T):
                continue
            V0, V1, V2 = self.P[T, 0], self.P[T, 1], self.P[T, 2]
            e1, e2 = V1 - V0, V2 - V0
            d = D[Q2]
            pv = np.cross(d, e2)
            det = np.einsum('ij,ij->i', e1, pv)
            ok = np.abs(det) > 1e-12
            inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
            tv = O[Q2] - V0
            u = np.einsum('ij,ij->i', tv, pv) * inv
            qv = np.cross(tv, e1)
            v = np.einsum('ij,ij->i', d, qv) * inv
            t = np.einsum('ij,ij->i', e2, qv) * inv
            hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t >= tmin[Q2]) & (t <= tmax[Q2])
            if not hit.any():
                continue
            Q3, t3, T3 = Q2[hit], t[hit], T[hit]
            o = np.lexsort((t3, Q3))
            Q3, t3, T3 = Q3[o], t3[o], T3[o]
            first = np.concatenate([[True], Q3[1:] != Q3[:-1]])
            Q3, t3, T3 = Q3[first], t3[first], T3[first]
            better = t3 < best_t[Q3]
            best_t[Q3[better]] = t3[better]
            best_id[Q3[better]] = T3[better]
        return best_t, best_id


def add_visibility(F, maps_list, idx, comps, scene_for):
    """For cracks, T-junctions, overlaps and slivers: is the spot hidden from the game camera by other ground or
    models (5 rays toward where the camera can be), and for gaps: what lies behind (a ray away from the camera)."""
    kinds = ('crack', 'seam_crack', 't_junction', 'seam_t_junction', 'coplanar', 'seam_coplanar', 'sliver',
             'seam_step')
    dirs = eye_dirs()
    for comp in comps:
        cset = set(comp)
        sel = [f for f in F if f['check'] in kinds and f['label'] != 'INFO' and f['map'] in cset and f['tri'] >= 0]
        if not sel:
            continue
        scene = scene_for(comp[0])
        O, ex = [], []
        for f in sel:
            mi = idx[f['map']]
            m = maps_list[mi]
            ox, oz = m.world_off
            O.append((f['x'] + ox, f['y'], f['z'] + oz))
            t = m.tri_lookup(f['layer'], f['tri'])
            e1 = scene.gid(mi, t)
            e2 = e1
            if f.get('partner_map') in idx and f.get('partner_tri', -1) >= 0:
                pmi = idx[f['partner_map']]
                if pmi in scene.base:
                    e2 = scene.gid(pmi, maps_list[pmi].tri_lookup(f['partner_layer'], f['partner_tri']))
            ex.append((e1, e2))
        O = np.array(O, np.float64)
        ex = np.array(ex, np.int64)
        # rays start on the surface: only a triangle in the very same plane can be hit at t=0, and the pair's own
        # triangles are left out, so a small start distance is enough
        tmin = np.full(len(sel), 1e-3)
        free = np.zeros(len(sel))
        tree = np.zeros(len(sel))
        for d in dirs:
            D = np.repeat(d[None], len(sel), 0)
            tmax = np.maximum((scene.maxy + 0.5 - O[:, 1]) / d[1], tmin + 0.1)
            th, _ = scene.cast(O, D, tmin, tmax, ex, True)
            tt, _ = scene.cast(O, D, tmin, tmax, ex, False)
            free += ~np.isfinite(th)
            tree += np.isfinite(tt) & ~np.isfinite(th)
        # behind: away from the camera (centre direction)
        gaps = np.array([f['check'] in ('crack', 'seam_crack', 't_junction', 'seam_t_junction', 'seam_step')
                         for f in sel])
        bt = np.full(len(sel), np.inf)
        bid = np.full(len(sel), -1)
        if gaps.any():
            g = np.flatnonzero(gaps)
            D = np.repeat(-dirs[0][None], len(g), 0)
            bt[g], bid[g] = scene.cast(O[g], D, np.full(len(g), 0.005), np.full(len(g), 3.0), ex[g], True)
        inv_base = sorted((b, mi) for mi, b in scene.base.items())
        for k, f in enumerate(sel):
            vis = free[k] / len(dirs)
            f['visible'] = round(float(vis), 2)
            f['behind_tree'] = int(tree[k])
            note = ''
            if vis == 0:
                note = ' Hidden from the game camera: other ground or a model covers it from every usual angle.'
                f['score'] = round(f['score'] * 0.05, 2)
            elif vis < 1:
                note = ' Covered from %d of 5 usual camera angles.' % (len(dirs) - free[k])
                f['score'] = round(f['score'] * (0.3 + 0.7 * vis), 2)
            if tree[k]:
                note += ' A tree card stands in front from %d angle(s) (see-through in places).' % tree[k]
            if gaps[k]:
                if np.isfinite(bt[k]):
                    mi = [m for b, m in inv_base if b <= bid[k]][-1]
                    m = maps_list[mi]
                    t = bid[k] - scene.base[mi]
                    f['behind'] = dict(distance=round(float(bt[k]), 3), map=m.key, layer=m.lname(t),
                                       tri=int(m.tri_index[t]))
                    note += (' Behind the gap, %.2f tiles further from the camera, is other %s geometry (%s), so the '
                             'line shows that surface rather than the sky/void.' % (bt[k], m.lname(t), m.name))
                    f['score'] = round(f['score'] * (0.6 if bt[k] < 0.5 else 0.8), 2)
                else:
                    f['behind'] = None
                    note += ' Nothing is behind it within 3 tiles: the sky/clear colour shows through.'
            f['text'] += note


# ---------------------------------------------------------------------------------------------- seams
def border_segments(a, b):
    """Shared border of two placed maps (world cells): ('x', x, z0, z1) for a vertical line or ('z', z, x0, x1)."""
    ax0, az0 = a.world_off
    bx0, bz0 = b.world_off
    ax1, az1, bx1, bz1 = ax0 + a.W, az0 + a.H, bx0 + b.W, bz0 + b.H
    if ax1 == bx0 or bx1 == ax0:
        x = ax1 if ax1 == bx0 else ax0
        z0, z1 = max(az0, bz0), min(az1, bz1)
        if z1 > z0:
            return ('x', x, z0, z1)
    if az1 == bz0 or bz1 == az0:
        z = az1 if az1 == bz0 else az0
        x0, x1 = max(ax0, bx0), min(ax1, bx1)
        if x1 > x0:
            return ('z', z, x0, x1)
    return None


def seam_summary(a, b, ia, ib, E, stats, F, scene):
    """What happens where two connected maps meet: open ground edges left on the shared border line (edges that
    meet corner for corner were joined already), cracks/T-junctions across it (counted from the pair check), and
    steps: a border edge of one map whose nearest border edge of the other is more than GAP_MAX away, with no wall
    found between the two (short rays across the gap at three points)."""
    seg = border_segments(a, b)
    if seg is None:
        return None
    axis, line, s0, s1 = seg
    out = dict(maps=[a.key, b.key], names=[a.name, b.name], border='%s=%d from %d to %d' % (axis, line, s0, s1),
               length=s1 - s0)

    def on_line(mi):
        """Open, unjoined edges of map mi lying on the border line (x fixed for a west/east border; z = row on
        flat ground, z - y = row on drawn ground for a north/south border), within the shared stretch."""
        mask = (E.map == mi) & ~E.joined
        ids = np.flatnonzero(mask)
        A, B = E.A[ids], E.B[ids]
        M = (A + B) / 2
        if axis == 'x':
            ok = (np.abs(A[:, 0] - line) < 1e-6) & (np.abs(B[:, 0] - line) < 1e-6)
            inr = ((M[:, 2] >= s0 - 1e-6) & (M[:, 2] <= s1 + 1e-6)) | \
                ((M[:, 2] - M[:, 1] >= s0 - 1e-6) & (M[:, 2] - M[:, 1] <= s1 + 1e-6))
            al0, al1 = np.minimum(A[:, 2], B[:, 2]), np.maximum(A[:, 2], B[:, 2])
        else:
            okz = (np.abs(A[:, 2] - line) < 1e-6) & (np.abs(B[:, 2] - line) < 1e-6)
            okd = (np.abs(A[:, 2] - A[:, 1] - line) < 1e-6) & (np.abs(B[:, 2] - B[:, 1] - line) < 1e-6)
            ok = okz | okd
            inr = (M[:, 0] >= s0 - 1e-6) & (M[:, 0] <= s1 + 1e-6)
            al0, al1 = np.minimum(A[:, 0], B[:, 0]), np.maximum(A[:, 0], B[:, 0])
        k = ok & inr
        return ids[k], al0[k], al1[k]
    ea, a0, a1 = on_line(ia)
    eb, b0, b1 = on_line(ib)
    out['open_edges_on_border'] = [int(len(ea)), int(len(eb))]
    out['open_length_on_border'] = [round(float(np.linalg.norm(E.B[ea] - E.A[ea], axis=1).sum()), 3),
                                    round(float(np.linalg.norm(E.B[eb] - E.A[eb], axis=1).sum()), 3)]
    out['paired_on_border'] = [int(E.partnered[ea].sum()), int(E.partnered[eb].sum())]
    nstep = closed = unmatched = 0
    max_step = 0.0
    for (mA, mB, eA, A0, A1, eB, B0, B1) in ((a, b, ea, a0, a1, eb, b0, b1), (b, a, eb, b0, b1, ea, a0, a1)):
        for e, l0, l1 in zip(eA, A0, A1):
            if E.partnered[e]:
                continue
            ov = np.minimum(l1, B1) - np.maximum(l0, B0)
            cand = np.flatnonzero(ov > OV_MIN)
            if not len(cand):
                unmatched += 1
                continue
            pe = (E.A[e] + E.B[e]) / 2
            dists = np.linalg.norm((E.A[eB[cand]] + E.B[eB[cand]]) / 2 - pe, axis=1)
            f = eB[cand[np.argmin(dists)]]
            # the matching point on f: same place along the border as pe
            u = E.B[f] - E.A[f]
            Lf = np.linalg.norm(u)
            u = u / Lf
            pf = E.A[f] + u * np.clip(np.dot(pe - E.A[f], u), 0, Lf)
            gap = pf - pe
            d = float(np.linalg.norm(gap))
            if d <= GAP_MAX:
                continue
            ue = (E.B[e] - E.A[e]) / np.linalg.norm(E.B[e] - E.A[e])
            n = np.cross(ue, gap / d)
            if np.linalg.norm(n) < 0.1:
                continue
            n /= np.linalg.norm(n)
            pts = np.array([pe + gap * fr for fr in (0.25, 0.5, 0.75)])
            th, _ = scene.cast(pts - n * 0.01, np.repeat(n[None], 3, 0), np.zeros(3), np.full(3, 0.02),
                               np.full((3, 1), -2, np.int64), True, step=0.01)
            if np.isfinite(th).all():
                closed += 1
                continue
            nstep += 1
            dy = float(pf[1] - pe[1])
            max_step = max(max_step, abs(dy))
            t = int(E.tri[e])
            ox, oz = mA.world_off
            pos = pe - np.array([ox, 0, oz])
            tb = int(E.tri[f])
            F.append(finding(mA, 'seam_step', 'SUSPECTED', t, pos, d, 'opening %.3f (height %+.3f)' % (d, dy),
                             10 + 20 * min(1.0, d),
                             'At the %s/%s border this map\'s ground ends with an open edge and the nearest open edge of '
                             '%s is %.3f tiles away (%+.3f in height), with no wall found between them: a slit of '
                             'background can show here.' % (mA.name, mB.name, mB.name, d, dy),
                             partner_map=mB.key, partner_tri=int(mB.tri_index[tb]), partner_layer=mB.lname(tb),
                             step=dy))
    out['steps_open'] = nstep
    out['steps_closed_by_wall'] = closed
    out['unmatched_edges'] = unmatched
    out['max_step'] = round(max_step, 4)
    out.update(stats.get(tuple(sorted((a.key, b.key))), {}))
    return out


# ---------------------------------------------------------------------------------------------- driver
def run(dumpdir, keys=None, repo=None, shot_origins=None, do_coplanar=True, quiet=False, do_visibility=True):
    t0 = time.time()
    repo = repo or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
    info = load_map_info(repo)
    notes = []
    all_keys = list_map_keys(dumpdir)
    if not all_keys:
        raise SystemExit('no map files in %s' % dumpdir)
    want = set(keys) if keys else set(all_keys)
    missing = want - set(all_keys)
    for k in sorted(missing):
        notes.append('map %s asked for but not in the dump' % k)
    # load the wanted maps and their dumped neighbours (for seams)
    load = set(k for k in want if k in all_keys)
    for k in list(load):
        for _, mid, _ in info.by_key.get(k, {}).get('conns', []):
            nk = info.by_id.get(mid)
            if nk in all_keys:
                load.add(nk)
    maps = {}
    for k in sorted(load, key=lambda k: tuple(int(x) for x in k.split('_'))):
        maps[k] = MapMesh(k, dumpdir, info, notes)
        if not quiet:
            print('loaded %s %-24s %7d triangles  (%.1fs)' % (k, maps[k].name, maps[k].ntri(), time.time() - t0),
                  file=sys.stderr)
    F = []
    comps, adj = place_maps(maps, info, shot_origins or {}, F, notes)
    keys_list = list(maps)
    idx = {k: i for i, k in enumerate(keys_list)}
    maps_list = [maps[k] for k in keys_list]
    per_map = {}
    E = EdgeSet()
    for k in keys_list:
        m = maps[k]
        t1 = time.time()
        Fm = []
        if m.off_grid:
            notes.append('%s: %d triangles have corners off the game\'s 1/512 grid (welding then uses the nearest '
                         'grid point)' % (k, m.off_grid))
        m.zero_area = np.zeros(m.ntri(), bool)
        cr, area, _ = tri_geometry(m.Q)
        m.zero_area = (cr == 0).all(axis=1) & m.finite
        ot, ok_, open_per_tri = open_edges(m)
        if k in want:
            check_bad_numbers(m, Fm)
            check_degenerate(m, Fm, open_per_tri)
            check_uv(m, Fm)
        else:
            m.cross, m.area = cr, area
        E.add(idx[k], m, ot, ok_)
        if k in want and do_coplanar:
            sel = np.flatnonzero(m.finite & ~m.zero_area)
            check_coplanar([m], [sel], Fm)
        per_map[k] = dict(name=m.name, triangles=m.ntri(), open_edges=int(len(ot)),
                          layers={ln: int((m.layer == li).sum()) for li, (ln, _) in enumerate(m.layer_names)},
                          size=[m.W, m.H], origin=m.origin, world=list(m.world_off), seconds=0)
        F.extend(Fm)
        per_map[k]['seconds'] = round(time.time() - t1, 2)
        if not quiet:
            print('checked %s (%.1fs)' % (k, time.time() - t1), file=sys.stderr)
    E.done()
    # open-edge pairs across all loaded maps (cross-map pairs only within a component: components are apart in
    # the world only if placed so; indoor maps sit at their own origin, so pair per component)
    seam_stats = {}
    edge_stats = {}
    E.partnered = np.zeros(len(E.A), bool)
    for comp in comps:
        ci = np.array([idx[k] for k in comp])
        inc = np.flatnonzero(np.isin(E.map, ci))
        sub = E.subset(inc)
        sub.mark_joined()
        E.joined[inc] = sub.joined
        inc = inc[~sub.joined]
        sub = sub.subset(~sub.joined)
        R = pair_open_edges(sub)
        if R is not None:
            E.partnered[inc[R['i']]] = True
            E.partnered[inc[R['j']]] = True
        Fc = []
        st = classify_edge_pairs(sub, R, maps_list, Fc, seam_stats)
        if st:
            for kk, v in st.items():
                edge_stats[kk] = edge_stats.get(kk, 0) + v
        # keep findings that involve a wanted map
        F.extend(f for f in Fc if f['map'] in want or f.get('partner_map') in want)
    scenes = {}
    comp_of = {k: ci for ci, comp in enumerate(comps) for k in comp}

    def scene_for(key):
        ci = comp_of[key]
        if ci not in scenes:
            scenes[ci] = RayScene(maps_list, [idx[k] for k in comps[ci]])
        return scenes[ci]
    seams = []
    done_pairs = set()
    for k in keys_list:
        for nk, _ in adj[k]:
            pk = tuple(sorted((k, nk)))
            if pk in done_pairs or not (k in want or nk in want):
                continue
            done_pairs.add(pk)
            a, b = maps[pk[0]], maps[pk[1]]
            s = seam_summary(a, b, idx[a.key], idx[b.key], E, seam_stats, F, scene_for(a.key))
            if do_coplanar:
                # triangles of each map inside the other's box (grown a little): overlaps across the seam
                def inside(m, o):
                    if not m.ntri():
                        return np.zeros(0, np.int64)
                    Pw = m.Qw().astype(np.float64) / QS
                    q = o.Qw().astype(np.float64) / QS
                    if not len(q):
                        return np.zeros(0, np.int64)
                    lo, hi = q.reshape(-1, 3).min(0) - 0.1, q.reshape(-1, 3).max(0) + 0.1
                    tmin, tmax = Pw.min(1), Pw.max(1)
                    return np.flatnonzero((tmax >= lo).all(1) & (tmin <= hi).all(1) & m.finite & ~m.zero_area)
                sa, sb = inside(a, b), inside(b, a)
                n = check_coplanar([a, b], [sa, sb], F, cross_only=True) if len(sa) and len(sb) else 0
                if s is not None:
                    s['coplanar_overlaps'] = n
            if s is not None:
                seams.append(s)
    if do_visibility:
        tv = time.time()
        add_visibility(F, maps_list, idx, comps, scene_for)
        if not quiet:
            print('visibility rays (%.1fs)' % (time.time() - tv), file=sys.stderr)
    for f in F:
        f['label_rank'] = {'CONFIRMED': 2, 'SUSPECTED': 1, 'INFO': 0}.get(f['label'], 0)
    F.sort(key=lambda f: (-f['score'], -f['label_rank']))
    for f in F:
        del f['label_rank']
    counts = {}
    for f in F:
        c = counts.setdefault(f['map'], {}).setdefault(f['check'], {'CONFIRMED': 0, 'SUSPECTED': 0, 'INFO': 0})
        c[f['label']] += 1
    for k in per_map:
        per_map[k]['counts'] = counts.get(k, {})
    return dict(dumpdir=os.path.abspath(dumpdir), maps_checked=sorted(want & set(all_keys)), per_map=per_map,
                seams=seams, edge_pair_stats=edge_stats, notes=notes, findings=F, seconds=round(time.time() - t0, 1))


CHECK_TEXT = {
    'bad_number': 'NaN/infinite corner',
    'out_of_bounds': 'corner outside the map',
    'degenerate': 'zero-area triangle',
    'sliver': 'needle/sliver triangle',
    'crack': 'crack (gap between surfaces)',
    't_junction': 'T-junction',
    'coplanar': 'overlap in one plane (z-fight)',
    'seam_crack': 'crack across a map seam',
    'seam_t_junction': 'T-junction across a map seam',
    'seam_coplanar': 'overlap across a map seam',
    'seam_step': 'height step at a map seam',
    'uv_range': 'texture coords off the page',
    'uv_slot': 'picture spans two atlas tiles',
    'uv_stretch': 'stretched texture',
    'origin': '.origin vs map.json connection',
}


def cluster_findings(F):
    """Non-INFO findings, best first, one per (map, check, cell): returns [(finding, how many more there)]."""
    seen = {}
    out = []
    for f in F:
        if f['label'] == 'INFO':
            continue
        key = (f['map'], f['check'].replace('seam_', ''), math.floor(f['x']), math.floor(f['z']))
        if key in seen:
            out[seen[key]][1] += 1
            continue
        seen[key] = len(out)
        out.append([f, 0])
    return out


def write_report(res, path, top=25):
    L = []
    L.append('# Geometry check: %s\n' % res['dumpdir'])
    L.append('Maps checked: %d (%.1f s). CONFIRMED = proven by the numbers; SUSPECTED = needs a human look; '
             'INFO = counted, believed harmless. "Score" only estimates how visible a finding is.\n' %
             (len(res['maps_checked']), res['seconds']))
    if res['notes']:
        L.append('## Notes\n')
        for n in res['notes']:
            L.append('- %s' % n)
        L.append('')
    L.append('## Per map\n')
    checks = [c for c in CHECK_TEXT if any(c in pm.get('counts', {}) for pm in res['per_map'].values())]
    L.append('| map | name | triangles | ' + ' | '.join(checks) + ' |')
    L.append('|---|---|---|' + '---|' * len(checks))
    for k in res['maps_checked']:
        pm = res['per_map'][k]
        cells = []
        for c in checks:
            v = pm['counts'].get(c)
            cells.append('%d / %d / %d' % (v['CONFIRMED'], v['SUSPECTED'], v['INFO']) if v else '-')
        L.append('| %s | %s | %d | %s |' % (k, pm['name'], pm['triangles'], ' | '.join(cells)))
    L.append('\n(each cell: CONFIRMED / SUSPECTED / INFO)\n')
    L.append('Check names: ' + '; '.join('%s = %s' % (c, CHECK_TEXT[c]) for c in checks) + '\n')
    if res['seams']:
        L.append('## Map seams\n')
        L.append('| maps | border (world cells) | open edges left on the border (each map) | cracks | T-junctions | '
                 'open steps | steps closed by a wall | largest open step | overlaps |')
        L.append('|---|---|---|---|---|---|---|---|---|')
        for s in res['seams']:
            L.append('| %s / %s | %s | %d / %d | %d | %d | %d | %d | %.3f | %s |' % (
                s['names'][0], s['names'][1], s['border'], s['open_edges_on_border'][0],
                s['open_edges_on_border'][1], s.get('crack', 0), s.get('t_junction', 0), s['steps_open'],
                s['steps_closed_by_wall'], s['max_step'], s.get('coplanar_overlaps', '-')))
        L.append('\n"Open edges left on the border": ground edges on the shared line that do not meet the other map '
                 'corner for corner. Most are explained by the other columns.')
        L.append('')
    L.append('## Top findings (most visible first; INFO left out; one line per spot)\n')
    L.append('Findings of the same kind in the same map cell are listed once ("+N more here"). x/z are the map\'s own '
             'cells (x east, z south; on ground drawn with depth, z is pushed south by the height y), y is the '
             'height in tiles. "visible" is the share of 5 usual camera angles from which nothing solid hides the '
             'spot.\n')
    clusters = [c for c in cluster_findings(res['findings']) if 't_junction' not in c[0]['check']]
    k = 0
    for f, more in clusters:
        k += 1
        L.append('%d. **%s** `%s` %s %s, triangle %d - at x %.2f, y %.2f, z %.2f - %s - visible %s - score %.0f%s  \n'
                 '   %s' % (k, f['label'], f['check'], f['map_name'], f['layer'], f['tri'], f['x'], f['y'], f['z'],
                            f['size_text'], f.get('visible', '-'), f['score'],
                            ' (+%d more here)' % more if more else '', f['text']))
        if k >= top:
            break
    if k == 0:
        L.append('(none)')
    tj = [f for f in res['findings'] if 't_junction' in f['check']]
    if tj:
        L.append('\n## T-junctions (listed apart: many, each a small risk)\n')
        L.append('A T-junction is a corner of one surface sitting on the middle of another surface\'s edge. There is '
                 'no gap in the numbers, but the GPU rounds the long edge and the two short ones differently, so a '
                 'pixel of whatever is behind can blink through now and then (most noticeable where the sky or the '
                 'black void is behind). They come mostly from ground drawn in big squares next to ground drawn in '
                 'small ones.\n')
        L.append('| map | T-junctions | seen from at least one usual camera angle | of those: nothing behind (sky/void '
                 'shows) |')
        L.append('|---|---|---|---|')
        per = {}
        for f in tj:
            p = per.setdefault(f['map_name'], [0, 0, 0])
            p[0] += 1
            if f.get('visible', 1) > 0:
                p[1] += 1
                if f.get('behind', 0) is None:
                    p[2] += 1
        for name, p in sorted(per.items()):
            L.append('| %s | %d | %d | %d |' % (name, p[0], p[1], p[2]))
        ex = sorted([f for f in tj if f.get('visible', 1) == 1 and f.get('behind', 0) is None],
                    key=lambda f: -f.get('length', 0))[:5]
        if ex:
            L.append('\nLongest fully visible ones with nothing behind:\n')
            for f in ex:
                L.append('- %s %s triangle %d at x %.2f, y %.2f, z %.2f, %.2f tiles long (with %s %s triangle %d)' %
                         (f['map_name'], f['layer'], f['tri'], f['x'], f['y'], f['z'], f.get('length', 0),
                          f.get('partner_map'), f.get('partner_layer'), f.get('partner_tri', -1)))
    L.append('\n## Totals over all checked maps\n')
    tot = {}
    for f in res['findings']:
        tot.setdefault(f['check'], {'CONFIRMED': 0, 'SUSPECTED': 0, 'INFO': 0, 'hidden': 0})
        tot[f['check']][f['label']] += 1
        if f.get('visible') == 0:
            tot[f['check']]['hidden'] += 1
    L.append('| check | CONFIRMED | SUSPECTED | INFO | of those hidden from the camera |')
    L.append('|---|---|---|---|---|')
    for c, v in sorted(tot.items()):
        L.append('| %s (%s) | %d | %d | %d | %d |' % (c, CHECK_TEXT.get(c, c), v['CONFIRMED'], v['SUSPECTED'], v['INFO'],
                                                    v['hidden']))
    with open(path, 'w') as fh:
        fh.write('\n'.join(L) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dumpdir')
    ap.add_argument('--map', nargs='*', help='maps to check as G_N (default: all in the dump)')
    ap.add_argument('--json', help='write every finding to this JSON file')
    ap.add_argument('--report', help='write a plain-language Markdown report')
    ap.add_argument('--repo', help='game source folder (for map names/sizes); default: this script\'s repo')
    ap.add_argument('--origins', help='a screenshot\'s .origins file: place maps as on that frame')
    ap.add_argument('--top', type=int, default=25, help='findings listed in the report / on screen')
    ap.add_argument('--no-coplanar', action='store_true', help='skip the overlap (z-fight) check (fastest)')
    ap.add_argument('--no-visibility', action='store_true', help='skip the camera ray test (faster)')
    ap.add_argument('--quiet', action='store_true')
    a = ap.parse_args(argv)
    so = read_shot_origins(a.origins) if a.origins else None
    res = run(a.dumpdir, a.map, a.repo, so, not a.no_coplanar, a.quiet, not a.no_visibility)
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(res, fh, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    if a.report:
        write_report(res, a.report, a.top)
    # short summary on screen
    print('%d maps, %d findings, %.1f s' % (len(res['maps_checked']), len(res['findings']), res['seconds']))
    tot = {}
    for f in res['findings']:
        tot.setdefault(f['check'], {'CONFIRMED': 0, 'SUSPECTED': 0, 'INFO': 0})[f['label']] += 1
    for c, v in sorted(tot.items()):
        print('  %-16s CONFIRMED %5d  SUSPECTED %5d  INFO %5d' % (c, v['CONFIRMED'], v['SUSPECTED'], v['INFO']))
    for n in res['notes']:
        print('note:', n)
    k = 0
    for f in res['findings']:
        if f['label'] == 'INFO':
            continue
        k += 1
        print('%2d %-9s %-15s %s %s tri %d at (%.2f, %.2f, %.2f) %s' % (k, f['label'], f['check'], f['map'],
                                                                      f['layer'], f['tri'], f['x'], f['y'], f['z'],
                                                                      f['size_text']))
        if k >= min(a.top, 15):
            break
    return res


if __name__ == '__main__':
    main()
