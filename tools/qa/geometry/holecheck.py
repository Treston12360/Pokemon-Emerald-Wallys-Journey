#!/usr/bin/env python3
"""holecheck.py - explain a gap-test hole from the mesh: what is (not) drawn there, which surfaces border it, how wide
the gap between them is (Project QA).

usage: holecheck.py DUMPDIR SHOTS_DIR NAME [--hole X0 Y0 X1 Y1 ...] [--gaps gaps.json] [--repo REPO]
                    [--json out.json] [--crop OUTDIR] [--full STEP]

DUMPDIR   the batch's unpacked mesh dump (WJPC_DUMP_TERRAIN_ALL: <g>_<n>.<page>/.trees/.models/.origin)
SHOTS_DIR the batch's shots folder: NAME.mvp (camera matrix, belt shift, render size), NAME.mvp.origins (where each
          map was drawn on that frame), NAME.belt (the far ground ring 'belt' as drawn, WJPC_DUMP_BELT) and the
          picture NAME.png / NAME.jpg.
Holes are given in the picture's pixels (x0 y0 x1 y1, inclusive), or read from gaps.json (holes and edge areas).

How: every triangle of every map drawn on that frame (with that frame's origins) and of the belt is projected with
the frame's own camera matrix (same projection as tools/pc/gapscan/pick.py) and rasterised exactly at the render
size (2x2 samples per picture pixel at 3840x2160 -> 1920x1080), nearest first, like the GPU's depth test (near 0.5,
far 400: anything past the far plane is not drawn). Tree-layer triangles use the tree texture's alpha bit
(pc_data/voxel/trees.rgba5551, GL_NEAREST, alpha test, sampled at (u, 1-v) as the shader does) so the see-through parts of tree cards are see-through.
A sample nothing covers is 'empty' = the clear colour (the gap test's magenta).
For each hole: the emptiest pixel is taken, the triangles drawn on the samples round the empty ones are the
surfaces that border it, and the gap is measured in 3D between the two bordering surfaces on opposite sides of the
hole's line of sight (the smallest distance between their open edges - edges no other triangle shares).

Not in the dump, so not drawn here: the belt's trees (WJPC_DUMP_BELT_TREES is not saved), people/objects, weather,
water animation offsets (the water surface itself is in the ground pages). A hole the mesh does not show may be
covered in the picture by one of those, or the dump may be from another moment than the picture.
"""
import argparse
import json
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
QS = 512
TREE_DIM = 256


def load_tree_alpha(repo):
    p = os.path.join(repo, 'pc_data/voxel/trees.rgba5551')
    try:
        t = np.fromfile(p, '<u2')
    except OSError:
        return None
    if t.size != TREE_DIM * TREE_DIM:
        return None
    y, x = np.mgrid[0:TREE_DIM, 0:TREE_DIM]
    morton = (x & 1) | ((y & 1) << 1) | ((x & 2) << 1) | ((y & 2) << 2) | ((x & 4) << 2) | ((y & 4) << 3)
    idx = ((y // 8) * (TREE_DIM // 8) + x // 8) * 64 + morton      # CtrVideo_Texel (voxel3d_pc.c)
    return (t[idx] & 1).astype(bool)                                # [y][x], row 0 = v 0 (UploadTiled)


def load_frame(shots, name):
    base = os.path.join(shots, name)
    with open(base + '.mvp', 'rb') as fh:
        m = struct.unpack('<20f', fh.read(80))
    M = np.array(m[:16], np.float64).reshape(4, 4).T        # column-major -> M[row][col]
    bsx, bsz, RW, RH = m[16:]
    origins = {}
    for cand in (base + '.mvp.origins', base + '.origins'):
        if os.path.exists(cand):
            for line in open(cand):
                p = line.split()
                if len(p) >= 4:
                    origins['%s_%s' % (p[0], p[1])] = (int(p[2]), int(p[3]))
            break
    pic = None
    for e in ('.png', '.jpg'):
        if os.path.exists(base + e):
            pic = base + e
            break
    return dict(M=M, bsx=bsx, bsz=bsz, RW=int(RW), RH=int(RH), origins=origins, pic=pic,
                belt=base + '.belt' if os.path.exists(base + '.belt') else None)


BELT_QUANTISE = True     # draw the belt as the game does (rounded to 1/512); False = as dumped


class Scene:
    """All triangles drawn on one frame, in world tiles."""

    def __init__(self, dumpdir, fr, names=None):
        P, UV, src, tri, kind = [], [], [], [], []
        self.sources = []          # (name, map key or 'belt', layer, offset x, offset z)
        for key, (ox, oz) in sorted(fr['origins'].items()):
            for f in sorted(os.listdir(dumpdir)):
                if not f.startswith(key + '.'):
                    continue
                layer = f[len(key) + 1:]
                if layer == 'origin':
                    continue
                if not (layer.isdigit() or layer in ('trees', 'models')):
                    continue
                raw = np.fromfile(os.path.join(dumpdir, f), '<f4')
                raw = raw[:raw.size // 18 * 18].reshape(-1, 3, 6).astype(np.float64)
                self._add(raw, key, ('page' + layer) if layer.isdigit() else layer, ox, oz, P, UV, src, tri, kind)
        if fr['belt']:
            raw = np.fromfile(fr['belt'], '<f4')
            raw = raw[:raw.size // 18 * 18].reshape(-1, 3, 6).astype(np.float64)
            if BELT_QUANTISE:
                # voxel_gl.c writes WJPC_DUMP_BELT from the belt's vertices *before* MeshSetQuantised rounds them to
                # 1/512 tile for drawing (the map dumps are written after): round them the same way here
                # (QuantisePos: floor(v * 512 + 0.5) / 512, in float32)
                q = raw[:, :, 0:3].astype(np.float32)
                raw[:, :, 0:3] = (np.floor(q * np.float32(512.0) + np.float32(0.5)) / np.float32(512.0)).astype(
                    np.float64)
            self._add(raw, 'belt', 'belt', fr['bsx'], fr['bsz'], P, UV, src, tri, kind)
        self.P = np.concatenate(P)
        self.UV = np.concatenate(UV)
        self.src = np.concatenate(src)
        self.tri = np.concatenate(tri)
        self.kind = np.concatenate(kind)   # 0 ground/belt, 1 tree layer, 2 models
        self.finite = np.isfinite(self.P).all(axis=(1, 2))
        self.P[~self.finite] = 0

    def _add(self, raw, key, layer, ox, oz, P, UV, src, tri, kind):
        p = raw[:, :, 0:3].copy()
        p[:, :, 0] += ox
        p[:, :, 2] += oz
        P.append(p)
        UV.append(raw[:, :, 3:5])
        si = len(self.sources)
        self.sources.append((key + ('.' + layer if key != 'belt' else ''), key, layer, ox, oz))
        src.append(np.full(len(raw), si, np.int32))
        tri.append(np.arange(len(raw), dtype=np.int64))
        kind.append(np.full(len(raw), 1 if layer == 'trees' else 2 if layer == 'models' else 0, np.int8))


class Raster:
    def __init__(self, scene, fr, SW, SH, alpha):
        self.s, self.fr, self.SW, self.SH, self.alpha = scene, fr, SW, SH, alpha
        M = fr['M']
        Ph = np.concatenate([scene.P, np.ones(scene.P.shape[:2] + (1,))], axis=2)
        C = Ph @ M.T                                           # clip coords (n,3,4)
        self.w = C[:, :, 3]
        good = (self.w > 1e-6).all(axis=1) & scene.finite
        with np.errstate(divide='ignore', invalid='ignore'):
            ndc = C[:, :, :3] / self.w[:, :, None]
        self.ndc = np.where(good[:, None, None], ndc, 0.0)
        self.good = good
        self.mixed = scene.finite & (self.w > 1e-6).any(axis=1) & ~good   # crosses the camera plane
        self.sub = 2 if fr['RW'] >= 2 * SW - 1 else 1           # render samples per picture pixel (each way)
        self.Minv = np.linalg.inv(M)
        # picture-pixel bounding boxes of the projected triangles (sample space -> picture px)
        sx = (self.ndc[:, :, 0] + 1) / 2 * SW
        sy = (self.ndc[:, :, 1] + 1) / 2 * SH                  # picture is stored flipped (pick.py PICK_FLIP=1)
        self.bx0, self.bx1 = sx.min(1), sx.max(1)
        self.by0, self.by1 = sy.min(1), sy.max(1)
        zn = self.ndc[:, :, 2]
        self.vis_depth = good & (zn.max(1) >= -1) & (zn.min(1) <= 1)

    def samples(self, x0, y0, x1, y1):
        """sample centres (picture px, fractional) of picture pixels x0..x1, y0..y1"""
        k = self.sub
        xs = x0 + (np.arange((x1 - x0 + 1) * k) + 0.5) / k
        ys = y0 + (np.arange((y1 - y0 + 1) * k) + 0.5) / k
        return xs, ys

    def render(self, x0, y0, x1, y1, margin_tris=0):
        """z-buffer over picture pixels x0..x1, y0..y1 at sample resolution. Returns dict of arrays [ny, nx]:
        depth (ndc z, inf = empty), id (scene triangle, -1 = empty), plus the candidate list."""
        xs, ys = self.samples(x0, y0, x1, y1)
        nx, ny = len(xs), len(ys)
        depth = np.full((ny, nx), np.inf)
        tid = np.full((ny, nx), -1, np.int64)
        cand = np.flatnonzero(self.vis_depth & (self.bx1 >= x0 - margin_tris) & (self.bx0 <= x1 + 1 + margin_tris)
                              & (self.by1 >= y0 - margin_tris) & (self.by0 <= y1 + 1 + margin_tris))
        k = self.sub
        SW, SH = self.SW, self.SH
        for t in cand:
            if self.bx1[t] < x0 or self.bx0[t] > x1 + 1 or self.by1[t] < y0 or self.by0[t] > y1 + 1:
                continue
            i0 = max(0, int(math.floor((self.bx0[t] - x0) * k - 0.5)))
            i1 = min(nx - 1, int(math.ceil((self.bx1[t] - x0) * k)))
            j0 = max(0, int(math.floor((self.by0[t] - y0) * k - 0.5)))
            j1 = min(ny - 1, int(math.ceil((self.by1[t] - y0) * k)))
            if i1 < i0 or j1 < j0:
                continue
            X, Y = np.meshgrid(xs[i0:i1 + 1], ys[j0:j1 + 1])
            px = (self.ndc[t, :, 0] + 1) / 2 * SW
            py = (self.ndc[t, :, 1] + 1) / 2 * SH
            d = (py[1] - py[2]) * (px[0] - px[2]) + (px[2] - px[1]) * (py[0] - py[2])
            if abs(d) < 1e-12:
                continue
            l0 = ((py[1] - py[2]) * (X - px[2]) + (px[2] - px[1]) * (Y - py[2])) / d
            l1 = ((py[2] - py[0]) * (X - px[2]) + (px[0] - px[2]) * (Y - py[2])) / d
            l2 = 1 - l0 - l1
            ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not ins.any():
                continue
            z = l0 * self.ndc[t, 0, 2] + l1 * self.ndc[t, 1, 2] + l2 * self.ndc[t, 2, 2]
            ins &= (z >= -1) & (z <= 1)
            if self.s.kind[t] == 1 and self.alpha is not None and ins.any():
                w = self.w[t]
                q0, q1, q2 = l0 / w[0], l1 / w[1], l2 / w[2]
                qs = q0 + q1 + q2
                uv = self.s.UV[t]
                u = (q0 * uv[0, 0] + q1 * uv[1, 0] + q2 * uv[2, 0]) / qs
                v = (q0 * uv[0, 1] + q1 * uv[1, 1] + q2 * uv[2, 1]) / qs
                tx = np.clip(np.floor(u * TREE_DIM), 0, TREE_DIM - 1).astype(int)
                # the shader samples (u, 1 - v): 'PICA textures count v from the bottom row' (voxel_gl.c vUv)
                ty = np.clip(np.floor((1.0 - v) * TREE_DIM), 0, TREE_DIM - 1).astype(int)
                ins &= self.alpha[ty, tx]
            sub = depth[j0:j1 + 1, i0:i1 + 1]
            upd = ins & (z < sub)
            if upd.any():
                sub[upd] = z[upd]
                tid[j0:j1 + 1, i0:i1 + 1][upd] = t
        # triangles crossing the camera plane: exact ray test on every sample (few of them)
        mixed = np.flatnonzero(self.mixed)
        if len(mixed):
            X, Y = np.meshgrid(xs, ys)
            O, D = self.rays(X.ravel(), Y.ravel())
            for t in mixed:
                th = ray_tri(O, D, self.s.P[t])
                if th is None:
                    continue
                hit, tt = th
                if not hit.any():
                    continue
                pts = O + D * tt[:, None]
                c = np.concatenate([pts, np.ones((len(pts), 1))], 1) @ self.fr['M'].T
                with np.errstate(divide='ignore', invalid='ignore'):
                    zz = c[:, 2] / c[:, 3]
                hit &= (c[:, 3] > 0) & (zz >= -1) & (zz <= 1)
                hz = np.where(hit, zz, np.inf).reshape(ny, nx)
                upd = hz < depth
                depth[upd] = hz[upd]
                tid[upd] = t
        return dict(depth=depth, id=tid, xs=xs, ys=ys, cand=cand)

    def rays(self, px, py):
        """eye rays (origin, unit direction) through picture points"""
        nx = 2 * np.asarray(px) / self.SW - 1
        ny = 2 * np.asarray(py) / self.SH - 1
        a = np.stack([nx, ny, -np.ones_like(nx), np.ones_like(nx)], 1) @ self.Minv.T
        b = np.stack([nx, ny, np.ones_like(nx), np.ones_like(nx)], 1) @ self.Minv.T
        a = a[:, :3] / a[:, 3:4]
        b = b[:, :3] / b[:, 3:4]
        d = b - a
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        return a, d


def ray_tri(O, D, T):
    v0, e1, e2 = T[0], T[1] - T[0], T[2] - T[0]
    pv = np.cross(D, e2)
    det = pv @ e1
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    tv = O - v0
    u = np.einsum('ij,ij->i', tv, pv) * inv
    qv = np.cross(tv, e1)
    v = np.einsum('ij,ij->i', D, qv) * inv
    t = (qv @ e2) * inv
    return ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0), t


def seg_seg(p1, q1, p2, q2):
    """closest distance between segments p1q1 and p2q2, and the two closest points"""
    d1, d2, r = q1 - p1, q2 - p2, p1 - p2
    a, e, f = d1 @ d1, d2 @ d2, d2 @ r
    if a < 1e-15 and e < 1e-15:
        return float(np.linalg.norm(r)), p1, p2
    if a < 1e-15:
        s, t = 0.0, min(max(f / e, 0), 1)
    else:
        c = d1 @ r
        if e < 1e-15:
            t, s = 0.0, min(max(-c / a, 0), 1)
        else:
            b = d1 @ d2
            den = a * e - b * b
            s = min(max((b * f - c * e) / den, 0), 1) if den > 1e-15 else 0.0
            t = (b * s + f) / e
            if t < 0:
                t, s = 0.0, min(max(-c / a, 0), 1)
            elif t > 1:
                t, s = 1.0, min(max((b - c) / a, 0), 1)
    c1, c2 = p1 + d1 * s, p2 + d2 * t
    return float(np.linalg.norm(c1 - c2)), c1, c2


def open_edges_of(scene, tids):
    """edges of these triangles (not tree cards) that no other of them shares, welded on the game's 1/512 grid"""
    out = {}
    cnt = {}
    for t in tids:
        if scene.kind[t] == 1 and not is_flat(scene.P[t]):
            continue
        q = np.rint(scene.P[t] * QS).astype(np.int64)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((tuple(q[a]), tuple(q[b]))))
            cnt[k] = cnt.get(k, 0) + 1
    for t in tids:
        q = np.rint(scene.P[t] * QS).astype(np.int64)
        oe = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((tuple(q[a]), tuple(q[b]))))
            if cnt.get(k, 0) == 1:
                oe.append((scene.P[t][a], scene.P[t][b]))
        out[t] = oe
    return out


def is_flat(T):
    n = np.cross(T[1] - T[0], T[2] - T[0])
    L = np.linalg.norm(n)
    return L > 0 and abs(n[1]) > 0.95 * L


def components(mask):
    """4-connected components of a boolean image: list of (ys, xs) index arrays"""
    lab = np.zeros(mask.shape, np.int32)
    comps = []
    H, W = mask.shape
    for j0, i0 in zip(*np.nonzero(mask)):
        if lab[j0, i0]:
            continue
        n = len(comps) + 1
        stack = [(j0, i0)]
        lab[j0, i0] = n
        pts = []
        while stack:
            j, i = stack.pop()
            pts.append((j, i))
            for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                jj, ii = j + dj, i + di
                if 0 <= jj < H and 0 <= ii < W and mask[jj, ii] and not lab[jj, ii]:
                    lab[jj, ii] = n
                    stack.append((jj, ii))
        a = np.array(pts)
        comps.append((a[:, 0], a[:, 1]))
    return comps, lab


def describe_tri(scene, t, home_origin):
    si = scene.src[t]
    name, key, layer, ox, oz = scene.sources[si]
    c = scene.P[t].mean(0)
    # map cells of the triangle's own map (belt: the home map's cells)
    if key == 'belt':
        cx, cz = c[0] - home_origin[0], c[2] - home_origin[1]
        where = 'belt (far ground ring) at home-map cell %d,%d' % (math.floor(cx), math.floor(cz))
    else:
        cx, cz = c[0] - ox, c[2] - oz
        where = '%s cell %d,%d' % (name, math.floor(cx), math.floor(cz))
    kindtxt = {0: 'ground', 1: 'tree layer', 2: 'model'}[int(scene.kind[t])]
    if key == 'belt':
        kindtxt = 'belt ground'
    elif scene.kind[t] == 1:
        kindtxt = 'tree-cell ground' if is_flat(scene.P[t]) else 'tree card'
    return dict(source=name, map=key, layer=layer, tri=int(scene.tri[t]), kind=kindtxt, where=where,
                cell=[round(float(cx), 2), round(float(cz), 2)], height=round(float(c[1]), 3))


def analyse_hole(R, scene, box, home_key, pad=6):
    """box: picture px (x0,y0,x1,y1) inclusive. Returns a dict describing what the mesh shows."""
    x0, y0, x1, y1 = box
    X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
    X1, Y1 = min(R.SW - 1, x1 + pad), min(R.SH - 1, y1 + pad)
    r = R.render(X0, Y0, X1, Y1)
    empty = ~np.isfinite(r['depth'])
    k = R.sub
    home_origin = R.fr['origins'].get(home_key, (0, 0))
    # empty samples inside the box itself
    bj0, bj1 = (y0 - Y0) * k, (y1 - Y0 + 1) * k
    bi0, bi1 = (x0 - X0) * k, (x1 - X0 + 1) * k
    inbox = np.zeros_like(empty)
    inbox[bj0:bj1, bi0:bi1] = True
    n_empty_box = int((empty & inbox).sum())
    # picture pixels with at least half their samples empty
    ny, nx = empty.shape
    pe = empty.reshape(ny // k, k, nx // k, k).mean(axis=(1, 3)) if k > 1 else empty.astype(float)
    pix_empty = int((pe[(y0 - Y0):(y1 - Y0 + 1), (x0 - X0):(x1 - X0 + 1)] >= 0.5).sum())
    res = dict(box=list(box), samples_per_px=k * k, empty_samples=n_empty_box, empty_pixels=pix_empty,
               box_pixels=(x1 - x0 + 1) * (y1 - y0 + 1))
    if not (empty & inbox).any():
        # nothing empty: what covers it?
        ids = r['id'][inbox]
        u, c = np.unique(ids[ids >= 0], return_counts=True)
        top = [describe_tri(scene, int(t), home_origin) for t in u[np.argsort(-c)][:4]]
        res.update(verdict='covered', covering=top)
        return res
    comps, lab = components(empty & inbox | (empty & ~inbox))
    # the component holding most empty samples inside the box
    best, bestn = None, 0
    for ci, (js, is_) in enumerate(comps):
        n = int(inbox[js, is_].sum())
        if n > bestn:
            best, bestn = ci, n
    js, is_ = comps[best]
    touches = bool((js == 0).any() or (is_ == 0).any() or (js == ny - 1).any() or (is_ == nx - 1).any())
    # border: covered samples 8-adjacent to this component
    m = np.zeros_like(empty)
    m[js, is_] = True
    grow = m.copy()
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            grow |= np.roll(np.roll(m, dj, 0), di, 1)
    border = grow & ~empty
    bids = r['id'][border]
    bj, bi = np.nonzero(border)
    u, c = np.unique(bids, return_counts=True)
    # emptiest sample: furthest from any covered sample (cheap: distance transform by brute force on the comp)
    cov = np.argwhere(~empty)
    pts = np.stack([js, is_], 1)
    if len(cov):
        best_i, best_d = 0, -1
        step = max(1, len(pts) // 400)
        for q in range(0, len(pts), step):
            d = np.min(np.sum((cov - pts[q]) ** 2, 1))
            if d > best_d:
                best_i, best_d = q, d
        cj, ci_ = pts[best_i]
    else:
        cj, ci_ = pts[len(pts) // 2]
    cxp, cyp = r['xs'][ci_], r['ys'][cj]
    O, D = R.rays(np.array([cxp]), np.array([cyp]))
    O, D = O[0], D[0]
    # each bordering triangle: its closest open edge to the hole's line of sight, and on which side of it
    oe = open_edges_of(scene, list(u))
    up = np.array([0.0, 1.0, 0.0])
    side_x = np.cross(D, up)
    side_x /= np.linalg.norm(side_x)
    side_y = np.cross(side_x, D)
    near = []
    for t, cnt in zip(u, c):
        edges = oe.get(t) or []
        cand_edges = edges if edges else [(scene.P[t][a], scene.P[t][b]) for a, b in ((0, 1), (1, 2), (2, 0))]
        bestd = None
        for p, q in cand_edges:
            dd, c1, c2 = seg_seg(O, O + D * 500, p, q)
            if bestd is None or dd < bestd[0]:
                bestd = (dd, c1, c2, p, q)
        dd, c1, c2, p, q = bestd
        off = c2 - c1
        ang = math.degrees(math.atan2(off @ side_y, off @ side_x))
        near.append(dict(t=int(t), samples=int(cnt), ray_dist=dd, ang=ang, edge=(p, q), point=c2,
                         open=bool(edges), depth_along=float((c1 - O) @ D)))
    near.sort(key=lambda e: e['ray_dist'])
    # pair: the nearest bordering surface, and the nearest one on the opposite side (> 90 degrees round the line)
    gap = None
    if near:
        a = near[0]
        opp = [e for e in near[1:] if abs(((e['ang'] - a['ang'] + 180) % 360) - 180) > 90]
        if opp:
            b = opp[0]
            best = None
            ea = oe.get(a['t']) or [a['edge']]
            eb = oe.get(b['t']) or [b['edge']]
            for p1, q1 in ea:
                for p2, q2 in eb:
                    dd, c1, c2 = seg_seg(p1, q1, p2, q2)
                    if best is None or dd < best[0]:
                        best = (dd, c1, c2)
            dd, c1, c2 = best
            gap = dict(width=round(dd, 4), width_512=round(dd * QS, 1),
                       a=describe_tri(scene, a['t'], home_origin), b=describe_tri(scene, b['t'], home_origin),
                       a_open=a['open'], b_open=b['open'],
                       a_point=[round(float(v), 3) for v in c1], b_point=[round(float(v), 3) for v in c2],
                       across_line_of_sight=round(float(np.linalg.norm(a['point'] - b['point'])), 4),
                       dy=round(float(c2[1] - c1[1]), 4))
            # world points -> home-map cells
            for kk in ('a_point', 'b_point'):
                gap[kk + '_home'] = [round(gap[kk][0] - home_origin[0], 3), round(gap[kk][1], 3),
                                     round(gap[kk][2] - home_origin[1], 3)]
    surfaces = {}
    for e in near:
        d = describe_tri(scene, e['t'], home_origin)
        key = (d['source'], d['kind'])
        s = surfaces.setdefault(key, dict(source=d['source'], kind=d['kind'], samples=0, cells=set(), heights=set()))
        s['samples'] += e['samples']
        s['cells'].add('%d,%d' % (math.floor(d['cell'][0]), math.floor(d['cell'][1])))
        s['heights'].add(round(d['height'], 2))
    surf = sorted(surfaces.values(), key=lambda s: -s['samples'])
    for s in surf:
        s['cells'] = sorted(s['cells'])[:12]
        s['heights'] = sorted(s['heights'])[:8]
    # where the line of sight goes past the gap: the depth at which it passes the nearest bordering edge
    passp = O + D * near[0]['depth_along'] if near else None
    res.update(verdict='empty', touches_window_edge=touches, comp_samples=len(js),
               centre_px=[round(float(cxp), 1), round(float(cyp), 1)],
               border=surf, gap=gap,
               los_point_home=None if passp is None else
               [round(float(passp[0] - home_origin[0]), 3), round(float(passp[1]), 3),
                round(float(passp[2] - home_origin[1]), 3)])
    return res


def full_frame(R, step=4):
    """coarse empty-sample map of the whole picture (one sample per step px) for checking the dump matches"""
    out = np.zeros((R.SH // step, R.SW // step), bool)
    for j in range(0, R.SH, 64):
        for i in range(0, R.SW, 128):
            r = R.render(i, j, min(R.SW - 1, i + 127), min(R.SH - 1, j + 63))
            e = ~np.isfinite(r['depth'])
            k = R.sub
            e = e[::k * step, ::k * step]
            out[j // step:j // step + e.shape[0], i // step:i // step + e.shape[1]] = e[:out.shape[0] - j // step,
                                                                                         :out.shape[1] - i // step]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('dump')
    ap.add_argument('shots')
    ap.add_argument('name')
    ap.add_argument('--hole', nargs=4, type=int, action='append')
    ap.add_argument('--gaps', help='gaps.json: analyse its holes and edge areas for this picture')
    ap.add_argument('--home', help='home map G_N (positions are given in its cells)')
    ap.add_argument('--repo', default=os.path.abspath(os.path.join(HERE, '..', '..', '..')))
    ap.add_argument('--json')
    a = ap.parse_args(argv)
    fr = load_frame(a.shots, a.name)
    from PIL import Image
    SW, SH = Image.open(fr['pic']).size if fr['pic'] else (fr['RW'], fr['RH'])
    scene = Scene(a.dump, fr)
    R = Raster(scene, fr, SW, SH, load_tree_alpha(a.repo))
    boxes = [tuple(h) for h in (a.hole or [])]
    if a.gaps:
        g = json.load(open(a.gaps)).get(a.name, {})
        boxes += [tuple(h[1:5]) for h in g.get('holes', [])] + [tuple(e[1:5]) for e in g.get('edge_areas', [])]
    home = a.home or next(iter(fr['origins']))
    out = []
    for b in boxes:
        res = analyse_hole(R, scene, b, home)
        out.append(res)
        print(json.dumps(res, default=lambda o: sorted(o) if isinstance(o, set) else str(o), indent=1))
    if a.json:
        json.dump(out, open(a.json, 'w'), indent=1, default=lambda o: sorted(o) if isinstance(o, set) else str(o))


if __name__ == '__main__':
    main()


def hole_outline(R, scene, box, home_key, pad=6, near_px=1.5):
    """The open edges (no other drawn triangle shares them, welded on the 1/512 grid) whose picture passes within
    near_px of an empty sample of the hole: the hole's outline in 3D. Returns a list of dicts (source, kind, the two
    corners in home-map cells x, height, z), nearest the camera first."""
    x0, y0, x1, y1 = box
    X0, Y0 = max(0, x0 - pad), max(0, y0 - pad)
    X1, Y1 = min(R.SW - 1, x1 + pad), min(R.SH - 1, y1 + pad)
    r = R.render(X0, Y0, X1, Y1)
    empty = ~np.isfinite(r['depth'])
    ej, ei = np.nonzero(empty)
    if not len(ej):
        return []
    ex, ey = r['xs'][ei], r['ys'][ej]
    cand = np.flatnonzero(R.vis_depth & (R.bx1 >= X0 - 30) & (R.bx0 <= X1 + 31) & (R.by1 >= Y0 - 30)
                          & (R.by0 <= Y1 + 31))
    oe = open_edges_of(scene, list(cand))
    ho = R.fr['origins'].get(home_key, (0, 0))
    out = []
    for t, edges in oe.items():
        for p, q in edges:
            P = np.array([[*p, 1.0], [*q, 1.0]]) @ R.fr['M'].T
            if (P[:, 3] <= 0).any():
                continue
            s = P[:, :2] / P[:, 3:4]
            sx = (s[:, 0] + 1) / 2 * R.SW
            sy = (s[:, 1] + 1) / 2 * R.SH
            a, b = np.array([sx[0], sy[0]]), np.array([sx[1], sy[1]])
            ab = b - a
            L = ab @ ab
            pts = np.stack([ex, ey], 1)
            tt = np.clip(((pts - a) @ ab) / L, 0, 1) if L > 0 else np.zeros(len(pts))
            d = np.linalg.norm(pts - (a + tt[:, None] * ab), axis=1)
            if d.min() <= near_px:
                dz = float(min(P[0, 2] / P[0, 3], P[1, 2] / P[1, 3]))
                dd = describe_tri(scene, int(t), ho)
                out.append(dict(depth=dz, source=dd['source'], kind=dd['kind'], tri=dd['tri'],
                                p=[round(float(p[0] - ho[0]), 3), round(float(p[1]), 3), round(float(p[2] - ho[1]), 3)],
                                q=[round(float(q[0] - ho[0]), 3), round(float(q[1]), 3), round(float(q[2] - ho[1]), 3)],
                                px_dist=round(float(d.min()), 2)))
    out.sort(key=lambda e: e['depth'])
    return out
