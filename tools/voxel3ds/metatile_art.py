#!/usr/bin/env python3
"""Draw a metatile (or a block of them) from this repo's own tileset files - no 3ds_port, no build needed.

metatile_image(primary, secondary, mt, layers=(0, 1)) -> 16x16 RGBA (PIL); colour 0 of each tile is clear.
primary / secondary: folder names under data/tilesets/primary|secondary (e.g. 'general', 'mossdeep').
layers: 0 = the bottom layer, 1 = the top layer (each metatile is 2 layers of 2x2 8x8 tiles).
Tile ids < 512 are the primary set's, >= 512 the secondary's; palettes 0-5 the primary's, 6-12 the secondary's.

Session 014PwRDj, 2026-12-12 (Project QA Change 9: Mossdeep's own trees as 3D cards).
"""
import os
import struct

from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
_cache = {}


def _set(kind, name):
    key = (kind, name)
    if key not in _cache:
        d = os.path.join(ROOT, 'data', 'tilesets', kind, name)
        tiles = Image.open(os.path.join(d, 'tiles.png'))
        pals = []
        for i in range(16):
            p = os.path.join(d, 'palettes', '%02d.pal' % i)
            cols = []
            if os.path.exists(p):
                lines = open(p).read().split('\n')[3:19]
                cols = [tuple(int(v) for v in l.split()[:3]) for l in lines if l.strip()]
            pals.append(cols)
        meta = open(os.path.join(d, 'metatiles.bin'), 'rb').read()
        _cache[key] = (tiles, pals, meta)
    return _cache[key]


def metatile_image(primary, secondary, mt, layers=(0, 1)):
    pt, ppals, pmeta = _set('primary', primary)
    st, spals, smeta = _set('secondary', secondary)
    meta = pmeta if mt < 512 else smeta
    off = (mt if mt < 512 else mt - 512) * 16
    ents = struct.unpack_from('<8H', meta, off)
    out = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    for layer in layers:
        for k in range(4):
            e = ents[layer * 4 + k]
            tid, hf, vf, pal = e & 0x3FF, (e >> 10) & 1, (e >> 11) & 1, e >> 12
            tiles = pt if tid < 512 else st
            t = tid if tid < 512 else tid - 512
            cols = (ppals if pal < 6 else spals)[pal]
            tw = tiles.width // 8
            tx, ty = (t % tw) * 8, (t // tw) * 8
            if ty >= tiles.height:
                continue
            for y in range(8):
                for x in range(8):
                    sx, sy = (7 - x if hf else x), (7 - y if vf else y)
                    idx = tiles.getpixel((tx + sx, ty + sy)) & 15
                    if idx == 0 or idx >= len(cols):
                        continue
                    out.putpixel(((k & 1) * 8 + x, (k >> 1) * 8 + y), cols[idx] + (255,))
    return out


def block_image(primary, secondary, rows, layers=(0, 1)):
    """rows: [[mt, mt, ...], ...] -> an RGBA picture of the block."""
    h, w = len(rows), len(rows[0])
    out = Image.new('RGBA', (16 * w, 16 * h), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, mt in enumerate(r):
            out.alpha_composite(metatile_image(primary, secondary, mt, layers), (16 * x, 16 * y))
    return out
