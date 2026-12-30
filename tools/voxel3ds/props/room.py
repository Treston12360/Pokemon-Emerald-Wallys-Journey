#!/usr/bin/env python3
"""A map's own 2D drawing with its cells numbered and the models that stand on it outlined - what to model from.

usage: room.py LAYOUT OUT.png [x0 y0 x1 y1] [--scale N] [--ids]      (LAYOUT: its name without _Layout, or its number)

Yellow boxes: the placements of pc_data/voxel/buildings.bin (index / model). --ids writes each cell's metatile number.
"""
import json
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from metatile_art import metatile_image, ROOT  # noqa: E402
from splice_buildings import parse, u16, u32  # noqa: E402

BUILDINGS = os.path.join(ROOT, 'pc_data', 'voxel', 'buildings.bin')


def layouts():
    return json.load(open(os.path.join(ROOT, 'data', 'layouts', 'layouts.json')))['layouts']


def layout_of(name):
    ls = layouts()
    if name.isdigit():
        return int(name), ls[int(name) - 1]
    for i, l in enumerate(ls, 1):
        if l.get('name') in (name + '_Layout', name):
            return i, l
    raise SystemExit('no layout ' + name)


def tileset_dir(kind, label):
    """gTileset_RustboroGym -> rustboro_gym (the folder that exists)"""
    import re
    n = label.replace('gTileset_', '')
    s = re.sub(r'(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])', '_', n).lower()
    d = os.path.join(ROOT, 'data', 'tilesets', kind)
    for c in (s, re.sub(r'(?<=[a-z])(?=[0-9])', '_', s), s.replace('_', '')):
        if os.path.isdir(os.path.join(d, c)):
            return c
    for c in os.listdir(d):
        if c.replace('_', '') == s.replace('_', ''):
            return c
    raise SystemExit('no tileset folder for ' + label)


def cells(l):
    b = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
    v = struct.unpack('<%dH' % (len(b) // 2), b)
    w = l['width']
    return lambda x, y: v[y * w + x] & 0x3FF


def art(l, x0, y0, x1, y1, layers=(0, 1)):
    p, s = tileset_dir('primary', l['primary_tileset']), tileset_dir('secondary', l['secondary_tileset'])
    mt = cells(l)
    im = Image.new('RGBA', ((x1 - x0) * 16, (y1 - y0) * 16), (0, 0, 0, 0))
    for y in range(y0, y1):
        for x in range(x0, x1):
            im.alpha_composite(metatile_image(p, s, mt(x, y), layers), ((x - x0) * 16, (y - y0) * 16))
    return im


def main():
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    scale = int(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 4
    if '--scale' in sys.argv:
        a.remove(str(scale))
    lid, l = layout_of(a[0])
    x0, y0, x1, y1 = [int(v) for v in a[2:6]] if len(a) >= 6 else (0, 0, l['width'], l['height'])
    im = art(l, x0, y0, x1, y1).resize(((x1 - x0) * 16 * scale, (y1 - y0) * 16 * scale), Image.NEAREST).convert('RGB')
    d = ImageDraw.Draw(im)
    k = 16 * scale
    for x in range(x0, x1):
        d.line(((x - x0) * k, 0, (x - x0) * k, im.height), fill=(90, 90, 90))
        d.text(((x - x0) * k + 2, 1), str(x), fill=(255, 0, 255))
    for y in range(y0, y1):
        d.line((0, (y - y0) * k, im.width, (y - y0) * k), fill=(90, 90, 90))
        d.text((2, (y - y0) * k + 1), str(y), fill=(255, 0, 255))
    if '--ids' in sys.argv:
        mt = cells(l)
        for y in range(y0, y1):
            for x in range(x0, x1):
                d.text(((x - x0) * k + 14, (y - y0) * k + k - 13), '%03X' % mt(x, y), fill=(255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0))
    f = parse(BUILDINGS)
    for i, p in enumerate(f['places']):
        pl, pm, x, y, g, ec, ef = struct.unpack_from('<6HI', p, 0)
        if pl != lid:
            continue
        m = f['models'][u16(f['pms'][pm], 0)]
        vc = u32(m, 8)
        d.rectangle(((x - x0) * k + 2, (y - y0) * k + 2, (x + m[0] - x0) * k - 2, (y + m[1] - y0) * k - 2), outline=(255, 255, 0), width=2)
        d.text(((x - x0) * k + 5, (y - y0) * k + 14), '%d/%d' % (i, u16(f['pms'][pm], 0)), fill=(255, 255, 0), stroke_width=1, stroke_fill=(0, 0, 0))
        print('placement %d: model %d page %d at %d,%d size %dx%d, %d vertices%s, %d ground vertices' % (
            i, u16(f['pms'][pm], 0), u16(f['pms'][pm], 2), x, y, m[0], m[1], vc & 0x7FFFFFFF, ' (static)' if vc >> 31 else '', ec))
    im.save(a[1])
    print(lid, l['name'], l['width'], 'x', l['height'], l['primary_tileset'], l['secondary_tileset'], im.size)


if __name__ == '__main__':
    main()
