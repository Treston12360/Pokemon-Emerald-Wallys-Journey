#!/usr/bin/env python3
"""usage: bgcheck.py [RELIEF.bin]   (run from the repo root; RELIEF.bin default pc_data/voxel/relief.bin)

Project QA (Brennan 2026-11-30: "Backgrounds not what the background reflects the same as the surrounding";
11:07 on Mt Pyre outside: "The cyan sea doesn't look real. Have it the same as the outside sea"). Background check:
what a map shows past its edges must match the world round it.

For every outdoor map (route, ocean route, town, city - the types that get a 3D background) that is water-edged:
  shown  = what the 3D view lays past each edge: the relief.bin edge fill for that edge (Emerald 3DS "edges"), else
           the map's border block (the 2D game's background too)
  world  = the sea of the world round the map: its connected neighbours' borders; a map with no connections (an
           island reached by a door: Mt Pyre outside, the summit) is followed through its warps, door by door, to the
           first map that has connections, and that map's border is taken
A water metatile shown past an edge that is not the world's sea metatile is reported (MISMATCH), with both metatiles'
mean colour in the game's own palette (General tileset art) so the size of the difference can be read. Land fills
(trees, rock, sand past an edge) are not judged here: only water against water.
"""
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(ROOT), 'gen3ds', '3ds_port', 'scripts'))
WATER = {0x170, 0x172, 0x174, 0x180, 0x181, 0x189, 0x190, 0x192, 0x198, 0x19A, 0x0A1}
OUTDOOR = {'MAP_TYPE_ROUTE', 'MAP_TYPE_OCEAN_ROUTE', 'MAP_TYPE_TOWN', 'MAP_TYPE_CITY'}


def maps():
    groups = json.load(open(os.path.join(ROOT, 'data/maps/map_groups.json')))
    layouts = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    lay = {l['id']: (i + 1, l) for i, l in enumerate(layouts) if 'id' in l}
    out = {}
    for gname in groups['group_order'][:34]:   # Hoenn (Kanto groups are ARIA's)
        for m in groups[gname]:
            mj = json.load(open(os.path.join(ROOT, f'data/maps/{m}/map.json')))
            out[mj['id']] = (m, mj, *lay[mj['layout']])
    return out


def border(L):
    raw = open(os.path.join(ROOT, L['border_filepath']), 'rb').read()
    return [v & 0x3FF for v in struct.unpack('<%dH' % (len(raw) // 2), raw)]


def edge_fills(path):
    b = open(path, 'rb').read()
    tail = len(b) - 8
    i = b.rfind(b'EDGE', 0, tail)
    n = struct.unpack_from('<H', b, i + 4)[0]
    out = {}
    for k in range(n):
        lid, e, f, first, last, top, *mt = struct.unpack_from('<HBBhhH4H', b, i + 8 + 18 * k)
        out.setdefault(lid, {}).setdefault(e & 0x0F, []).append(mt)   # (0x10: extrude, Change 13)
    return out


def world_sea(mid, M, seen=None):
    seen = seen or set()
    if mid in seen or mid not in M:
        return None, None
    seen.add(mid)
    name, mj, lid, L = M[mid]
    if mj.get('connections'):
        # the neighbours' borders (the sea all round), most common water first
        seas = [m for c in mj['connections'] if c['map'] in M for m in border(M[c['map']][3]) if m in WATER]
        seas += [m for m in border(L) if m in WATER]
        if seas:
            return max(set(seas), key=seas.count), name
        return None, name
    for w in mj.get('warp_events', []):
        s, via = world_sea(w['dest_map'], M, seen)
        if s is not None:
            return s, via
    return None, None


def colour(pair, m):
    if pair is None:
        return None
    px = list(pair.layer_pixels(m, 0).values()) + list(pair.layer_pixels(m, 1).values())
    if not px:
        return None
    return tuple(int(sum(c[k] for c in px) / len(px)) for k in range(3))


def main():
    relief = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'pc_data/voxel/relief.bin')
    M = maps()
    fills = edge_fills(relief)
    try:
        import voxel_art as va
        pair = va.Pair('gTileset_General', 'gTileset_General')
    except Exception:
        pair = None
    bad = 0
    for mid, (name, mj, lid, L) in sorted(M.items(), key=lambda t: t[1][0]):
        if mj.get('map_type') not in OUTDOOR:
            continue
        sea, via = world_sea(mid, M)
        if sea is None:
            continue
        shown = {}
        for e, ename in ((1, 'W'), (2, 'E'), (4, 'N'), (8, 'S')):
            for mt in fills.get(lid, {}).get(e, []) or [border(L)]:
                for m in mt:
                    if m in WATER:
                        shown.setdefault(m, set()).add(ename)
        for m, edges in sorted(shown.items()):
            if m != sea:
                bad += 1
                print(f'MISMATCH {name}: {hex(m)} {colour(pair, m)} past {"".join(sorted(edges))}, '
                      f'world sea {hex(sea)} {colour(pair, sea)} (from {via})')
    print(f'mismatches: {bad}')


if __name__ == '__main__':
    main()
