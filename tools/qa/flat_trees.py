#!/usr/bin/env python3
"""Trees still drawn on the ground: flat_trees.py LOG... [-o SHEET.png] [--all]

Reads the FLATTREE lines of test runs made with WJPC_FLAT_TREE_DUMP=1 (voxel_mesh_builder.c: every square whose ground is drawn
with two or more of the trees' own picture tiles) and draws each tile set's squares of that kind once, with the places that use
it. By eye: a trunk or half a crown is a tree lying on the ground (voxel_tree.c should know it as a tree, or the square be drawn as
its plain ground: kArtSwap); the uppermost row of a crown is hidden behind its own 3D tree; plain soil and rock can be passed over.
Squares drawn as cut pictures (the crown cleared) are not listed. --all: also the squares the tree code itself lays (its trunks)."""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'voxel3ds'))
import metatile_art as ma  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

args = sys.argv[1:]
out = 'flat_trees.png'
if '-o' in args:
    i = args.index('-o')
    out = args[i + 1]
    del args[i:i + 2]
folder = lambda s: re.sub(r'(?<!^)(?=[A-Z])', '_', s.replace('gTileset_', '')).lower()
layouts = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
seen = collections.defaultdict(set)
for path in args:
    for line in open(path, errors='replace'):
        m = re.search(r'FLATTREE (\d+) (-?\d+) (-?\d+) map (\w+) drawn (\w+) tiles (\d+)', line)
        if m:
            lid, x, y = int(m[1]), int(m[2]), int(m[3])
            l = layouts[lid - 1]
            seen[(folder(l['primary_tileset']), folder(l['secondary_tileset']) if int(m[5], 16) >= 0x200 else '-', int(m[5], 16))].add(
                (l['name'].replace('_Layout', ''), x, y, l['secondary_tileset']))
items = sorted(seen.items())
W, C = 9, 200
im = Image.new('RGB', (W * C, (len(items) + W - 1) // W * 96), 'white')
d = ImageDraw.Draw(im)
for k, ((prim, sec, mt), at) in enumerate(items):
    X, Y = k % W * C, k // W * 96
    any_sec = folder(sorted(at)[0][3])
    try:
        c = ma.metatile_image(prim, any_sec, mt).convert('RGBA').resize((64, 64), 0)
        im.paste(c, (X + 2, Y + 12), c)
    except Exception as e:  # (a tile set whose folder has another name)
        d.text((X + 2, Y + 30), 'no picture: %s' % type(e).__name__, fill='red')
    d.text((X + 2, Y), '%s %03X  x%d' % (sec if sec != '-' else prim, mt, len(at)), fill='black')
    names = collections.Counter(a[0] for a in at)
    for r, (n, c) in enumerate(names.most_common(5)):
        first = min((a[1], a[2]) for a in at if a[0] == n)
        d.text((X + 70, Y + 14 + 12 * r), '%s %d,%d%s' % (n[:15], first[0], first[1], ' +%d' % (c - 1) if c > 1 else ''), fill='black')
im.save(out)
print(len(items), 'drawings,', sum(len(v) for v in seen.values()), 'squares ->', out)
