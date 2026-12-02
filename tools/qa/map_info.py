#!/usr/bin/env python3
"""usage: map_info.py MAPNAME [--grid]   (run from the repo root)

Project QA: facts about a map read from the game's own data (never invented): its group/number for `warp`, size,
connections, warps, people, signs, and which tiles the player can stand on (map.bin collision bits = 0 and the
metatile's behaviour not water/ledge-only is NOT checked here - collision 0 is "passable" to the game's own
MapGridGetCollisionAt). --grid prints the passable grid ('.' passable, '#' blocked)."""
import json, struct, sys, os

def load(name):
    groups = json.load(open('data/maps/map_groups.json'))
    lay = {l['id']: l for l in json.load(open('data/layouts/layouts.json'))['layouts'] if 'id' in l}
    for g, gname in enumerate(groups['group_order']):
        for n, m in enumerate(groups[gname]):
            if m == name:
                mj = json.load(open(f'data/maps/{m}/map.json'))
                L = lay[mj['layout']]
                return g, n, mj, L
    sys.exit('no map ' + name)

def grid(L):
    w, h = L['width'], L['height']
    d = open(L['blockdata_filepath'], 'rb').read()
    return [[struct.unpack_from('<H', d, 2 * (y * w + x))[0] for x in range(w)] for y in range(h)]

if __name__ == '__main__':
    g, n, mj, L = load(sys.argv[1])
    G = grid(L)
    print(f"{sys.argv[1]}: warp {g} {n} X Y  size {L['width']}x{L['height']}  type {mj.get('map_type')} weather {mj.get('weather')}")
    for c in mj.get('connections') or []:
        print(f"  connection {c['direction']} {c['map']} offset {c['offset']}")
    for w in mj.get('warp_events', []):
        print(f"  warp-tile ({w['x']},{w['y']}) -> {w['dest_map']}")
    for o in mj.get('object_events', []):
        print(f"  person ({o['x']},{o['y']}) {o.get('graphics_id')}")
    passable = sum(1 for row in G for v in row if (v >> 10) & 3 == 0)
    print(f"  passable tiles {passable} of {L['width']*L['height']}")
    if '--grid' in sys.argv:
        for y, row in enumerate(G):
            print('%3d ' % y + ''.join('.' if (v >> 10) & 3 == 0 else '#' for v in row))
