#!/usr/bin/env python3
"""List the FireRed (Kanto) layouts whose relief records differ between two relief.bin (VXL4) files.

usage: kanto_relief_changed.py OURS.bin DONOR.bin        prints the layout ids, space separated
       kanto_relief_changed.py --drawn                   prints KANTO_DRAWN: every FireRed outdoor layout
                                                         (route, town, city) on gTileset_General_Frlg

Project ARIA K7 (2026-12-09): Kanto's mountains are solved by gen_voxel_relief.py with env KANTO_DRAWN naming
the FireRed layouts (k7_kanto.patch). A whole relief.bin made from our tree does not match pc_data's Hoenn
records (those were spliced from other runs, see README), so only Kanto's records are taken from the new file:
    splice_relief.py pc_data/voxel/relief.bin DONOR OUT $(kanto_relief_changed.py pc_data/voxel/relief.bin DONOR)
A record is its row (offset zeroed), cells, the cut variants its cut cells use, and its edge fills.
"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from splice_relief import parse, lid_of

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def records(f):
    out = {}
    for lid, r, d in f['rows']:
        rr = bytearray(r)
        struct.pack_into('<I', rr, 8, 0)
        out[lid] = [bytes(rr), d]
    for c in f['cells']:
        vi = struct.unpack_from('<H', c, 4)[0]
        cc = bytearray(c)
        struct.pack_into('<H', cc, 4, 0)
        out.setdefault(lid_of(c), [b'', b'']).append((bytes(cc), f['variants'][vi] if vi != 0xFFFF else b''))
    for e in f['edges']:
        out.setdefault(lid_of(e), [b'', b'']).append(bytes(e))
    return out


def drawn():
    import collections, glob
    L = [e for e in json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts'] if e]
    types = collections.defaultdict(set)
    for p in glob.glob(os.path.join(ROOT, 'data/maps/*/map.json')):
        m = json.load(open(p))
        types[m.get('layout')].add(m['map_type'])
    return [e['id'] for e in L if e.get('layout_version') == 'frlg' and e['primary_tileset'] == 'gTileset_General_Frlg'
            and types[e['id']] & {'MAP_TYPE_ROUTE', 'MAP_TYPE_TOWN', 'MAP_TYPE_CITY', 'MAP_TYPE_OCEAN_ROUTE'}]


def main():
    if sys.argv[1] == '--drawn':
        print(','.join(drawn()))
        return
    L = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    frlg = {k + 1 for k, e in enumerate(L) if e and e.get('layout_version') == 'frlg'}
    a, b = records(parse(sys.argv[1])), records(parse(sys.argv[2]))
    print(' '.join(str(l) for l in sorted(l for l in set(a) | set(b) if l in frlg and a.get(l) != b.get(l))))


if __name__ == '__main__':
    main()
