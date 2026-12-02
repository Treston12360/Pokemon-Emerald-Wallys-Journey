#!/usr/bin/env python3
"""usage: plan_presets.py OUT_DIR [--maps NAME,NAME] [--batch N] [--dx TILES --dz TILES]   (run from the repo root)

Project QA: camera stops for every Hoenn map, worked out from the game's own map data (never invented).

The game's camera follows the player and always looks north (src/platform/voxel3d/voxel_camera.c: yaw 0), so a
"camera preset" is a player position: warp there, let the map load, take the picture at the player's own widest
zoom (zoom=7 in the cfg) and the default angle. One picture at 1920x1080 covers about 40 tiles across at the
player's row and about 20 tiles north / 12 south (measured from the camera matrix of Route 113 pictures), so stops
are spaced 30 tiles across and 14 down, which overlaps the pictures.

Each stop is the passable tile (map.bin collision bits 0) nearest the grid point; a map with no passable tile
uses the grid point itself (noted). Writes OUT_DIR/presets.json and OUT_DIR/batchNN.txt test-script bodies for
tools/qa/run3d.sh. Each stop takes a normal picture and a gap-test picture (F7: magenta wherever nothing is
drawn), and logs where the player really is (objcount: a map script may have moved them)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from map_info import grid  # noqa: E402

DX, DZ = 30, 14
KANTO_FIRST_GROUP = 34   # gMapGroup_Link_Frlg and after are Kanto (Treston's): left out ("hoenn for now")
SKIP_GROUPS = {27}       # gMapGroup_IndoorRoute104Prototype: never used by the game


def axis(n, step):
    if n <= step:
        return [n // 2]
    first, last = step // 2, n - 1 - step // 2
    k = max(1, round((last - first) / step))
    return sorted({first + round(i * (last - first) / k) for i in range(k + 1)})


def stops(L):
    G = grid(L)
    w, h = L['width'], L['height']
    ok = [(x, y) for y in range(h) for x in range(w) if (G[y][x] >> 10) & 3 == 0]
    out = []
    for gy in axis(h, DZ):
        for gx in axis(w, DX):
            if ok:
                x, y = min(ok, key=lambda p: (p[0] - gx) ** 2 + (p[1] - gy) ** 2)
                out.append({'x': x, 'y': y, 'grid': [gx, gy], 'passable': True})
            else:
                out.append({'x': gx, 'y': gy, 'grid': [gx, gy], 'passable': False})
    # `warp` (SetWarpDestination) takes x and y as s8 (-128..127): a stop past row/column 127 cannot be warped to.
    # Such stops move to 127; the picture still shows about 12 rows south of the player (Route 111/119: rows to 139).
    for s in out:
        if s['x'] > 127 or s['y'] > 127:
            s['x'], s['y'] = min(s['x'], 127), min(s['y'], 127)
            s['clamped'] = True
            s['passable'] = (G[s['y']][s['x']] >> 10) & 3 == 0
    uniq, seen = [], set()
    for s in out:
        if (s['x'], s['y']) not in seen:
            seen.add((s['x'], s['y']))
            uniq.append(s)
    return uniq


def main():
    out_dir = sys.argv[1]
    only = None
    if '--maps' in sys.argv:
        only = set(sys.argv[sys.argv.index('--maps') + 1].split(','))
    per_batch = int(sys.argv[sys.argv.index('--batch') + 1]) if '--batch' in sys.argv else 40
    global DX, DZ
    if '--dx' in sys.argv:
        DX = int(sys.argv[sys.argv.index('--dx') + 1])
    if '--dz' in sys.argv:
        DZ = int(sys.argv[sys.argv.index('--dz') + 1])
    groups = json.load(open('data/maps/map_groups.json'))
    lay = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
    maps, skipped = [], []
    for g, gname in enumerate(groups['group_order'][:KANTO_FIRST_GROUP]):
        for n, m in enumerate(groups[gname]):
            if only and m not in only:
                continue
            if g in SKIP_GROUPS or 'Unused' in m:
                skipped.append(m)
                continue
            mj = json.load(open(f'data/maps/{m}/map.json'))
            L = lay[mj['layout']]
            maps.append({'name': m, 'group': g, 'num': n, 'w': L['width'], 'h': L['height'],
                         'type': mj.get('map_type'), 'stops': stops(L)})
    # order: towns and routes, caves and underwater, special areas, indoors, secret bases last
    rank = {0: 0, 24: 1, 26: 2, 25: 4}
    maps.sort(key=lambda m: (rank.get(m['group'], 3), m['group'], m['num']))
    os.makedirs(out_dir, exist_ok=True)
    json.dump({'maps': maps, 'skipped': skipped}, open(os.path.join(out_dir, 'presets.json'), 'w'), indent=1)
    batches, cur, count = [], [], 0
    for m in maps:
        if cur and count + len(m['stops']) > per_batch:
            batches.append(cur)
            cur, count = [], 0
        cur.append(m)
        count += len(m['stops'])
    if cur:
        batches.append(cur)
    if '--one-batch-per-map' in sys.argv:
        batches = [[m] for m in maps]
    for i, b in enumerate(batches):
        with open(os.path.join(out_dir, 'batch%02d.txt' % i), 'w') as f:
            for m in b:
                for k, s in enumerate(m['stops']):
                    tag = '%s_%02d' % (m['name'], k)
                    f.write('warp %d %d %d %d\nwaitfor free 1500\nwait 240\n' % (m['group'], m['num'], s['x'], s['y']))
                    f.write('winshot shots/%s.png\nobjcount %s\nwait 40\n' % (tag, tag))
                    f.write('fxkey 7\nwait 8\nwinshot shots/%s.gap.png\nwait 40\nfxkey 7\nwait 20\n' % tag)
    total = sum(len(m['stops']) for m in maps)
    print('%d maps, %d stops, %d batches; left out: %d (%s)' % (len(maps), total, len(batches), len(skipped),
                                                               ', '.join(skipped)))


if __name__ == '__main__':
    main()
