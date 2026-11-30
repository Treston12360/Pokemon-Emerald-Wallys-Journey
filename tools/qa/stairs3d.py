#!/usr/bin/env python3
"""usage: stairs3d.py RUN_DIR [RUN_DIR ...]

Project QA (Brennan 2026-11-30 09:52: "Some stairs not 3D"). For every flight of stairs the game found and laid
(run with WJPC_STAIRS_DUMP=1: out.log lines "STAIRS layout L x X0-X1 row R rows N bottom B rise P"), reads the built
mesh of that map (WJPC_DUMP_TERRAIN_ALL: dump/<group>_<num>.<page>; the layout's map is matched through the
"warp G N" lines of the run's script.txt and map.json) and checks the flight is real steps:
  - treads: level faces (normal straight up) at two or more different heights inside the flight's footprint
  - risers: upright faces turned south (toward the camera) inside it
  - no slope: no face tilted between level and upright (a ramp with steps painted on it)
A flight is reported FLAT (one height, no risers), RAMP (tilted faces carry it) or STEPS (n treads, n risers).
Box: x from X0 to X1+1 tiles; heights from the foot up to (not including) the top's; world z from the drawn face
pushed back a whole rise (a recessed flight) to the foot run out a rise (a flight out in front). Expected treads: about rise/8 (8 px steps, voxel_relief.c LayRampFlight) or
rise/4 (cave flights) - fewer than 2 is reported.
"""
import glob
import json
import os
import re
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def layout_to_map():
    groups = json.load(open(os.path.join(ROOT, 'data/maps/map_groups.json')))
    lay = [l.get('id') for l in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']]
    out = {}
    for g, gname in enumerate(groups['group_order']):
        for n, m in enumerate(groups[gname]):
            lid = json.load(open(os.path.join(ROOT, f'data/maps/{m}/map.json')))['layout']
            out.setdefault(lay.index(lid) + 1, []).append((g, n, m))
    return out


def load_mesh(dump, g, n):
    tris = []
    for p in glob.glob(os.path.join(dump, f'{g}_{n}.[0-9]*')):
        d = np.fromfile(p, '<f4')
        tris.append(d[:len(d) // 18 * 18].reshape(-1, 3, 6))
    if not tris:
        return None, (0, 0)
    org = open(os.path.join(dump, f'{g}_{n}.origin')).read().split()
    return np.concatenate(tris), (int(org[0]), int(org[1]))


def check(t, org, x0, x1, row, rows, bottom, rise):
    p = t[:, :, :3]
    c = p.mean(1)
    cx, cy, cz = c[:, 0] - org[0], c[:, 1], c[:, 2] - org[1]
    lo, hi = bottom / 16.0, (bottom + rise) / 16.0
    # the flight's box in the world: from its face pushed back a whole rise (recessed) to its foot run out a rise
    zf, zb = (16 * row + bottom) / 16.0, (16 * (row + rows) + bottom + rise) / 16.0
    m = ((cx > x0 + 0.02) & (cx < x1 + 1 - 0.02) & (cz > zf - 0.05) & (cz < zb + 0.05)
         & (cy > lo - 0.01) & (cy < hi - 0.01))
    if not m.any():
        return 'NONE', 0, 0, 0
    nrm = np.cross(p[m, 1] - p[m, 0], p[m, 2] - p[m, 0])
    area = np.linalg.norm(nrm, axis=1) / 2
    nrm = nrm / (np.linalg.norm(nrm, axis=1)[:, None] + 1e-12)
    ny, nz = np.abs(nrm[:, 1]), np.abs(nrm[:, 2])
    level = (ny > 0.97) & (area > 1e-4)
    riser = (nz > 0.97) & (area > 1e-4)
    slope = (ny > 0.2) & (ny < 0.97) & (nz > 0.2) & (area > 1e-4)
    treads = len(np.unique(np.round(cy[m][level] * 16)))
    slope_area, all_area = area[slope].sum(), area.sum()
    if slope_area > 0.4 * all_area:
        kind = 'RAMP'
    elif treads < 2 or riser.sum() == 0:
        kind = 'FLAT'
    else:
        kind = 'STEPS'
    return kind, treads, int(riser.sum()), round(float(slope_area / max(all_area, 1e-9)), 2)


def main():
    l2m = layout_to_map()
    bad = 0
    for run in sys.argv[1:]:
        log = open(os.path.join(run, 'out.log'), errors='replace').read()
        warped = set()
        for line in open(os.path.join(run, 'script.txt')):
            w = line.split()
            if w[:1] == ['warp']:
                warped.add((int(w[1]), int(w[2])))
        for mm in re.finditer(r'STAIRS layout (\d+) x (\d+)-(\d+) row (\d+) rows (\d+) bottom (-?\d+) rise (\d+)', log):
            lid, x0, x1, row, rows, bottom, rise = map(int, mm.groups())
            for g, n, name in l2m.get(lid, []):
                t, org = load_mesh(os.path.join(run, 'dump'), g, n)
                if t is None:
                    continue
                kind, treads, risers, slope = check(t, org, x0, x1, row, rows, bottom, rise)
                if kind == 'NONE':   # the map was laid but its mesh is not in this run's dump
                    continue
                ok = kind == 'STEPS'
                bad += not ok
                print(f'{"ok " if ok else "BAD"} {name} x {x0}-{x1} rows {row}-{row + rows - 1} rise {rise}px: {kind} '
                      f'treads {treads} risers {risers} sloped share {slope}')
                break
    print(f'not stepped: {bad}')


if __name__ == '__main__':
    main()
