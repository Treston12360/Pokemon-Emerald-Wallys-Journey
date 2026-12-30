#!/usr/bin/env python3
"""A map as the game draws it, as a .glb to open in Blender or Godot: map_to_glb.py RUN_DIR GROUP_NUM OUT.glb

RUN_DIR: a test run that stood on the map and wrote its meshes and pictures - WJPC_DUMP_TERRAIN_ALL=dump, and in the test
script `atlas shots` (the terrain's picture pages) after the map has loaded. GROUP_NUM: the map, e.g. 0_9 (Littleroot).
The model has four parts - Ground, Trees, Buildings and, if the run wrote it, the land past the edges (Belt) - each with
its own picture, a tile a unit, x east, y up, z south. To look at, to measure in, to build a new prop beside what is there;
it does not go back into the game (props do: glb_to_game.py). High ground stands as far south as it is high, as the game
has it.
"""
import io
import json
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from splice_buildings import parse, u16  # noqa: E402
from metatile_art import ROOT  # noqa: E402


def unspread(tex, w, h):
    """a console-ordered RGBA5551 picture -> RGBA"""
    t = np.frombuffer(tex, '<u2')[:w * h]
    x, y = np.meshgrid(np.arange(w), np.arange(h))
    i = ((y // 8) * (w // 8) + x // 8) * 64 + ((x & 1) | ((y & 1) << 1) | ((x & 2) << 1) | ((y & 2) << 2) | ((x & 4) << 2) | ((y & 4) << 3))
    v = t[i]
    out = np.zeros((h, w, 4), np.uint8)
    for k, s in enumerate((11, 6, 1)):
        c = (v >> s) & 31
        out[..., k] = (c << 3) | (c >> 2)
    out[..., 3] = np.where(v & 1, 255, 0)
    return Image.fromarray(out)


def main():
    run, key, out = sys.argv[1:4]
    meshes = []          # (name, triangles Nx3x6, picture)
    idx = {}
    for l in open(os.path.join(run, 'shots', 'atlas_index.txt')):
        f = l.split()
        idx['%s_%s' % (f[0], f[1])] = int(f[3])
    for p in range(8):
        d = '%s/dump/%s.%d' % (run, key, p)
        a = '%s/shots/atlas%d_p%d.ppm' % (run, idx[key], p)
        if os.path.exists(d) and os.path.exists(a):
            im = Image.open(a).convert('RGBA')
            px = np.asarray(im).copy()
            px[(px[..., 0] == 255) & (px[..., 1] == 0) & (px[..., 2] == 255)] = 0
            meshes.append(('Ground%d' % p, d, Image.fromarray(px)))
    d = '%s/dump/%s.trees' % (run, key)
    if os.path.exists(d):
        t = open(os.path.join(ROOT, 'pc_data/voxel/trees.rgba5551'), 'rb').read()
        meshes.append(('Trees', d, unspread(t, 256, 256)))
    d = '%s/dump/%s.models' % (run, key)
    if os.path.exists(d):
        g, n = (int(v) for v in key.split('_'))
        gr = json.load(open(os.path.join(ROOT, 'data/maps/map_groups.json')))
        name = gr[gr['group_order'][g]][n]
        lay = json.load(open(os.path.join(ROOT, 'data/maps', name, 'map.json')))['layout']
        ls = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
        lid = [i + 1 for i, l in enumerate(ls) if l and l.get('id') == lay][0]
        f = parse(os.path.join(ROOT, 'pc_data/voxel/buildings.bin'))
        for q in f['places']:
            if u16(q, 0) == lid:
                pg = u16(f['pms'][u16(q, 2)], 2)
                w, h = u16(f['pages'][pg], 0), u16(f['pages'][pg], 2) & 0x7FFF
                th = 8
                while th < h:
                    th *= 2
                im = Image.new('RGBA', (w, th), (0, 0, 0, 0))
                im.paste(unspread(f['texels'][pg], w, h), (0, 0))
                meshes.append(('Buildings', d, im))
                break
    J = {'asset': {'version': '2.0', 'generator': 'map_to_glb.py'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [],
         'materials': [], 'textures': [], 'images': [], 'samplers': [{'magFilter': 9728, 'minFilter': 9728}],
         'accessors': [], 'bufferViews': []}
    blob = bytearray()

    def view(b):
        while len(blob) % 4:
            blob.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(b)})
        blob.extend(b)
        return len(J['bufferViews']) - 1

    for name, d, im in meshes:
        t = np.fromfile(d, np.float32)
        t = t[:len(t) // 18 * 18].reshape(-1, 6)
        if not len(t):
            continue
        # (quads of the ground's tops are wound clockwise from above: both sides are drawn)
        pos, uv = t[:, :3].astype('<f4'), t[:, 3:5].astype('<f4').copy()
        uv[:, 1] = 1.0 - uv[:, 1]
        s = np.clip(t[:, 5] % 4.0 if (t[:, 5] >= 4).any() else t[:, 5], 0, 1)
        col = np.stack([s, s, s, np.ones_like(s)], 1).astype('<f4')
        acc = []
        for arr, kind in ((pos, 'VEC3'), (uv, 'VEC2'), (col, 'VEC4')):
            a = {'bufferView': view(arr.tobytes()), 'componentType': 5126, 'count': len(arr), 'type': kind}
            if kind == 'VEC3':
                a['min'], a['max'] = [float(v) for v in arr.min(0)], [float(v) for v in arr.max(0)]
            J['accessors'].append(a)
            acc.append(len(J['accessors']) - 1)
        b = io.BytesIO()
        im.save(b, 'PNG')
        J['images'].append({'bufferView': view(b.getvalue()), 'mimeType': 'image/png', 'name': name})
        J['textures'].append({'source': len(J['images']) - 1, 'sampler': 0})
        J['materials'].append({'name': name, 'pbrMetallicRoughness': {'baseColorTexture': {'index': len(J['textures']) - 1},
                               'metallicFactor': 0, 'roughnessFactor': 1}, 'alphaMode': 'MASK', 'alphaCutoff': 0.5, 'doubleSided': True})
        J['meshes'].append({'name': name, 'primitives': [{'attributes': {'POSITION': acc[0], 'TEXCOORD_0': acc[1], 'COLOR_0': acc[2]},
                                                          'material': len(J['materials']) - 1}]})
        J['nodes'].append({'name': name, 'mesh': len(J['meshes']) - 1})
        J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
        print('%s: %d triangles' % (name, len(t) // 3))
    while len(blob) % 4:
        blob.append(0)
    J['buffers'] = [{'byteLength': len(blob)}]
    j = json.dumps(J).encode()
    j += b' ' * (-len(j) % 4)
    with open(out, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(j) + 8 + len(blob)))
        f.write(struct.pack('<I4s', len(j), b'JSON') + j)
        f.write(struct.pack('<I4s', len(blob), b'BIN\0') + blob)
    print(out, os.path.getsize(out) // 1024, 'kB')


if __name__ == '__main__':
    main()
