#!/usr/bin/env python3
"""Project ARIA K7: Kanto's trees in the 3D tree texture.

usage: kanto_trees.py IN_TREES.rgba5551 OUT_TREES.rgba5551 [PREVIEW.png]
The tree texture (voxel/trees.rgba5551, 3ds_port/scripts/gen_voxel_trees.py: RGBA5551 in 8x8 Morton tiles, top row
v=1) is 128x128 and full. This makes it 256x256 (VOXEL_TREE_TEXTURE_DIM 256 in voxel_tree.h): the old 128x128 stays
at 0,0 texel for texel (so every Emerald UV in voxel_tree.c is the same pixel), and FireRed's tree goes at 128,0:
  128,0  32x48  the crown card: the General (FireRed) tileset's lone tree - its tip (00E 00F), its crown (01E 01F)
                and its trunk row over open ground (026 027) - its grass left out (pixels equal to the grass
                metatile 001's at that place); voxel_tree.c kKantoTree
  160,0  32x32  its ground: the grass under it (001 four times)
"""
import os, struct, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OLD, NEW = 128, 256


def morton(x, y, dim):
    m = sum(((x >> b) & 1) << (2 * b) | ((y >> b) & 1) << (2 * b + 1) for b in range(3))
    return ((y // 8) * (dim // 8) + x // 8) * 64 + m


def pal(path):
    L = open(path).read().split('\n')[3:19]
    return [tuple(int(v) for v in l.split()) for l in L]


def tileset(kind, name):
    d = os.path.join(ROOT, 'data/tilesets', kind, name)
    im = Image.open(os.path.join(d, 'tiles.png'))
    return dict(px=im.load(), w=im.size[0] // 8, mt=open(os.path.join(d, 'metatiles.bin'), 'rb').read(),
                pals=[pal(os.path.join(d, 'palettes/%02d.pal' % i)) for i in range(16)])


P = tileset('primary', 'general_frlg')
S = tileset('secondary', 'pallet_town_frlg')
NM, NP = 640, 7


def metatile(mid):
    """A metatile drawn RGBA (both layers, colour 0 clear)."""
    out = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    ts, idx = (P, mid) if mid < NM else (S, mid - NM)
    for layer in range(2):
        for q in range(4):
            e = struct.unpack_from('<H', ts['mt'], (idx * 8 + layer * 4 + q) * 2)[0]
            t, hf, vf, pn = e & 0x3FF, e & 0x400, e & 0x800, e >> 12
            src, ti = (P, t) if t < NM else (S, t - NM)
            pl = (P if pn < NP else S)['pals'][pn]
            tx, ty = (ti % src['w']) * 8, (ti // src['w']) * 8
            for y in range(8):
                for x in range(8):
                    c = src['px'][tx + (7 - x if hf else x), ty + (7 - y if vf else y)] & 15
                    if c:
                        out.putpixel(((q % 2) * 8 + x, (q // 2) * 8 + y), pl[c] + (255,))
    return out


def main():
    old = open(sys.argv[1], 'rb').read()
    img = Image.new('RGBA', (NEW, NEW), (0, 0, 0, 0))
    for y in range(OLD):
        for x in range(OLD):
            v = struct.unpack_from('<H', old, 2 * morton(x, y, OLD))[0]
            img.putpixel((x, y), (((v >> 11) & 31) << 3, ((v >> 6) & 31) << 3, ((v >> 1) & 31) << 3, 255 * (v & 1)))
    tree = Image.new('RGBA', (32, 48)); grass = Image.new('RGBA', (32, 48))
    for i, m in enumerate((0x00E, 0x00F, 0x01E, 0x01F, 0x026, 0x027)):
        tree.paste(metatile(m), ((i % 2) * 16, (i // 2) * 16))
        grass.paste(metatile(0x001), ((i % 2) * 16, (i // 2) * 16))
    tp, gp = tree.load(), grass.load()
    crown = Image.new('RGBA', (32, 48), (0, 0, 0, 0))
    # the tufts drawn round the tip are the grass's colours at other places than 001 draws them
    grass_colours = {gp[x, y] for y in range(16) for x in range(16)}
    for y in range(48):
        for x in range(32):
            if tp[x, y] != gp[x, y] and tp[x, y] not in grass_colours:
                crown.putpixel((x, y), tp[x, y])
    img.paste(crown, (128, 0)); img.paste(grass.crop((0, 0, 32, 32)), (160, 0))
    out = bytearray(NEW * NEW * 2)
    px = img.load()
    for y in range(NEW):
        for x in range(NEW):
            r, g, b, a = px[x, y]
            struct.pack_into('<H', out, 2 * morton(x, y, NEW), (r >> 3) << 11 | (g >> 3) << 6 | (b >> 3) << 1 | int(a >= 128))
    open(sys.argv[2], 'wb').write(out)
    if len(sys.argv) > 3:
        bg = Image.new('RGBA', (NEW, NEW), (255, 0, 255, 255)); bg.alpha_composite(img)
        bg.resize((NEW * 2, NEW * 2), Image.NEAREST).save(sys.argv[3])


if __name__ == '__main__':
    main()
