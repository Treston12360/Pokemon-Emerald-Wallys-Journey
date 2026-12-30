#!/usr/bin/env python3
"""Put models made in Blender (.glb) into the game's 3D data (pc_data/voxel/buildings.bin). Needs no Blender.

usage: glb_to_game.py PLACES.json [--buildings IN.bin] [--out OUT.bin] [--only NAME,...] [--check]

PLACES.json: a list of
  {"prop": "chair_east",            props/chair_east.glb (or a path to any .glb)
   "map": "RustboroCity_CuttersHouse",   the map's layout, by name without _Layout or number
   "at": [[10, 4], [10, 5]],        the cells its north-west corner stands on
   "ground": "32C",                 the floor drawn under it (a metatile of the map); without it the floor of the model
                                    taken away at the same cell stays
   "floors": {"0,1": "32B"},        ... another one under single cells (column, row of the model)
   "drop": [[10, 4]],               models that start at these cells are taken away first ("*": every one that starts in
                                    the prop's own cells); [x, y, model] takes only that one
   "onto": [[1, 26]],               instead of "at": set on the model that starts at this cell (domes on a house's roof), which
                                    stays; once only - to change it start again from the buildings.bin before it
   "without": [[x0, z0, x1, z1, low, high]],   ... first take the old model's own faces out that lie wholly in these boxes (the
                                    map's tiles and heights): a new front for an old house
   "push": [dx, dy, dz],            moved, in pixels
   "note": "why"}
A model already put there by this tool is replaced, so it can be run again after every change. The .glb: a tile a unit, x
east, y up, z south (what Blender writes for x east, y north, z up); the picture is its material's, read without smoothing.
A face is as bright as the game's own furniture facing its way (south and up full, west 0.80, east 0.72, north 0.66),
rounded where the shape is. Unused models, pages and vertices of the file are dropped on the way (--keep-unused: not).
"""
import json
import math
import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from splice_buildings import parse, write, u16, u32, read_anim, write_anim  # noqa: E402
from metatile_art import metatile_image, ROOT  # noqa: E402

BUILDINGS = os.path.join(ROOT, 'pc_data', 'voxel', 'buildings.bin')
MADE = os.path.join(HERE, 'placed.json')     # what this tool has put into the file: [layout, x, y, prop]
STATIC = 0x80000000


# --- a .glb ----------------------------------------------------------------------------------------------------------
def read_glb(path):
    """-> (triangles Nx3x3 in tiles, uv Nx3x2 in the picture's pixels, picture RGBA, {custom properties})"""
    b = open(path, 'rb').read()
    assert b[:4] == b'glTF', path + ' is not a .glb'
    n = struct.unpack_from('<I', b, 12)[0]
    g = json.loads(b[20:20 + n])
    o = 20 + n
    bn = struct.unpack_from('<I', b, o)[0]
    blob = b[o + 8:o + 8 + bn]

    def view(i):
        v = g['bufferViews'][i]
        s = v.get('byteOffset', 0)
        return blob[s:s + v['byteLength']], v.get('byteStride', 0)

    def acc(i):
        a = g['accessors'][i]
        dt = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        d, stride = view(a['bufferView'])
        s = np.dtype(dt).itemsize * k
        off = a.get('byteOffset', 0)
        if stride and stride != s:
            rows = [np.frombuffer(d, dt, k, off + stride * j) for j in range(a['count'])]
            r = np.array(rows)
        else:
            r = np.frombuffer(d, dt, k * a['count'], off).reshape(-1, k)
        if a.get('normalized') and dt != '<f4':
            r = r / float(np.iinfo(np.dtype(dt)).max)
        return r

    def matrix(nd):
        if 'matrix' in nd:
            return np.array(nd['matrix'], float).reshape(4, 4).T
        m = np.eye(4)
        x, y, z, w = nd.get('rotation', (0, 0, 0, 1))
        r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                      [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                      [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        m[:3, :3] = r * np.array(nd.get('scale', (1, 1, 1)))
        m[:3, 3] = nd.get('translation', (0, 0, 0))
        return m

    images = {}

    def material(i):
        """its picture (RGBA) - its texture, or its flat colour"""
        if i in images:
            return images[i]
        m = g['materials'][i] if i is not None and 'materials' in g else {}
        p = m.get('pbrMetallicRoughness', {})
        t = p.get('baseColorTexture')
        if t is not None:
            src = g['images'][g['textures'][t['index']]['source']]
            import io
            im = Image.open(io.BytesIO(view(src['bufferView'])[0])).convert('RGBA')
        else:
            c = p.get('baseColorFactor', (1, 1, 1, 1))
            f = lambda v: int(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)))
            im = Image.new('RGBA', (4, 4), (f(c[0]), f(c[1]), f(c[2]), 255))
        images[i] = im
        return im

    tris, uvs, mats, extras = [], [], [], {}

    def walk(i, m):
        nd = g['nodes'][i]
        m = m @ matrix(nd)
        extras.update(nd.get('extras', {}))
        if 'mesh' in nd:
            for pr in g['meshes'][nd['mesh']]['primitives']:
                assert pr.get('mode', 4) == 4, 'triangles only'
                p = acc(pr['attributes']['POSITION']).astype(float)
                p = p @ m[:3, :3].T + m[:3, 3]
                k = acc(pr['indices']).reshape(-1).astype(int) if 'indices' in pr else np.arange(len(p))
                im = material(pr.get('material'))
                if 'TEXCOORD_0' in pr['attributes']:
                    uv = acc(pr['attributes']['TEXCOORD_0']).astype(float) * (im.width, im.height)
                else:
                    uv = np.tile([im.width / 2.0, im.height / 2.0], (len(p), 1))
                t = p[k].reshape(-1, 3, 3)
                if np.linalg.det(m[:3, :3]) < 0:
                    t, k = t[:, ::-1], k.reshape(-1, 3)[:, ::-1].reshape(-1)
                tris.append(t)
                uvs.append(uv[k].reshape(-1, 3, 2))
                mats.extend([pr.get('material')] * len(t))
        for c in nd.get('children', []):
            walk(c, m)

    sc = g['scenes'][g.get('scene', 0)]
    for r in sc['nodes']:
        walk(r, np.eye(4))
    tris, uvs = np.concatenate(tris), np.concatenate(uvs)
    # one picture for the model: its materials' pictures one over the other
    keys = list(dict.fromkeys(mats))
    w = max(images[k].width for k in keys)
    at, y = {}, 0
    for k in keys:
        at[k] = y
        y += images[k].height
    pic = Image.new('RGBA', (w, y), (0, 0, 0, 0))
    for k in keys:
        pic.paste(images[k], (0, at[k]))
    for i, k in enumerate(mats):
        uvs[i, :, 1] += at[k]
    return tris, uvs, pic, extras


def shades(tris):
    """how bright each corner is: by where its face looks, smoothed over a rounded shape"""
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    area = np.linalg.norm(n, axis=1)
    n = n / np.maximum(area, 1e-12)[:, None]
    at = {}
    for i, t in enumerate(tris):
        for j in range(3):
            at.setdefault(tuple(np.round(t[j] * 64).astype(int)), []).append(i)
    out = np.ones((len(tris), 3))
    for i, t in enumerate(tris):
        for j in range(3):
            near = [k for k in at[tuple(np.round(t[j] * 64).astype(int))] if n[k] @ n[i] > 0.80] or [i]
            v = sum(n[k] * area[k] for k in near)
            v = v / max(np.linalg.norm(v), 1e-12)
            h = math.hypot(v[0], v[2])
            if h > 1e-6:
                a, b = v[0] / h, v[2] / h
                side = (0.72 if a > 0 else 0.80) * a * a + (1.0 if b > 0 else 0.66) * b * b
            else:
                side = 1.0
            up = v[1] * v[1]
            out[i, j] = side * (1 - up) + (1.0 if v[1] > 0 else 0.60) * up
    return out, n


# --- buildings.bin ---------------------------------------------------------------------------------------------------
def spread(x, y, w):
    return ((y // 8) * (w // 8) + x // 8) * 64 + ((x & 1) | ((y & 1) << 1) | ((x & 2) << 1)
                                                  | ((y & 2) << 2) | ((x & 4) << 2) | ((y & 4) << 3))


def pack(c):
    return 0 if c[3] < 128 else ((c[0] >> 3) << 11) | ((c[1] >> 3) << 6) | ((c[2] >> 3) << 1) | 1


class Game:
    def __init__(self, path=BUILDINGS):
        self.f = parse(path)
        self.V = [bytes(v) for v in self.f['verts']]
        self.models, self.pics = {}, {}
        self.shelf = {}       # page -> [x, y, height] of the shelf being filled
        ls = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
        self.layouts = ls

    def layout(self, name):
        for i, l in enumerate(self.layouts):
            if l and (str(name) == str(i + 1) or l.get('name', '').replace('_Layout', '') == str(name)):
                return i + 1, l
        raise KeyError(name)

    def page_of(self, lid):
        for p in self.f['places']:
            if u16(p, 0) == lid:
                return u16(self.f['pms'][u16(p, 2)], 2)
        # a map without any model yet: a page of its own
        self.f['pages'].append(bytearray(struct.pack('<HHI', 256, 8, 0)))
        self.f['texels'].append(bytes(256 * 8 * 2))
        return len(self.f['pages']) - 1

    def picture(self, page, im):
        """lay a picture on a page's free foot; -> its place"""
        key = (page, im.size, im.tobytes())
        if key in self.pics:
            return self.pics[key]
        pg = self.f['pages'][page]
        w, hh = u16(pg, 0), u16(pg, 2)
        h, glow = hh & 0x7FFF, hh & 0x8000
        W, H = im.width + 2, im.height + 2          # (a clear pixel round it: nothing bleeds in)
        assert W <= w, 'a picture %d wide on a page %d wide' % (im.width, w)
        x, y, sh = self.shelf.get(page, (0, h, 0))
        if x + W > w:
            x, y, sh = 0, y + sh, 0
        sh2 = max(sh, H)
        need = (y + sh2 + 7) // 8 * 8
        t = bytearray(self.f['texels'][page])
        tex, gl = t[:w * h * 2], t[w * h * 2:]
        if need > h:
            assert need <= 4096, 'page %d is full' % page
            tex += bytes(w * (need - h) * 2)
            if glow:
                gl += bytes(w * (need - h))
            h = need
        px = im.load()
        for j in range(im.height):
            for i in range(im.width):
                struct.pack_into('<H', tex, 2 * spread(x + 1 + i, y + 1 + j, w), pack(px[i, j]))
        self.f['texels'][page] = bytes(tex + gl)
        struct.pack_into('<HH', pg, 0, w, h | glow)
        self.shelf[page] = (x + W, y, sh2)
        self.pics[key] = (x + 1, y + 1)
        return self.pics[key]

    def model(self, key, tris, uvs, w, h):
        """tris in tiles from the model's corner, uvs in its picture's pixels; -> its number"""
        if key in self.models:
            return self.models[key]
        sh, n = shades(tris)
        first = len(self.f['verts'])
        for t, uv, s, nn in zip(tris, uvs, sh, n):
            # (the game's own furniture: upright faces wound outwards, tops the other way round)
            order = (0, 2, 1) if nn[1] > 0.7 else (0, 1, 2)
            for j in order:
                self.f['verts'].append(struct.pack('<6f', *t[j], *uv[j], s[j]))
        at = len(self.f['heights'])
        for cy in range(h):
            for cx in range(w):
                lo = [cx + 1e-3, cy + 1e-3]
                hi = [cx + 1 - 1e-3, cy + 1 - 1e-3]
                over = (tris[:, :, 0].max(1) > lo[0]) & (tris[:, :, 0].min(1) < hi[0]) \
                    & (tris[:, :, 2].max(1) > lo[1]) & (tris[:, :, 2].min(1) < hi[1])
                top = int(round(16 * min(tris[over][:, :, 1].max(), 15.0))) if over.any() else 0
                self.f['heights'].append(min(max(top, 0), 254))
                self.f['foot'].append(self.mask(tris, cx, cy) if over.any() and top > 0 else 0xFFFF)
                self.f['quarters'].append(0)
        self.f['models'].append(bytearray(struct.pack('<BBHIII', w, h, 0, first, len(self.f['verts']) - first, at)))
        self.models[key] = len(self.f['models']) - 1
        return self.models[key]

    def mask(self, tris, cx, cy):
        """which pixels of the cell the shape stands over (its shadow)"""
        m = np.zeros((16, 16), bool)
        P = (tris[:, :, (0, 2)] - (cx, cy)) * 16
        g = np.stack(np.meshgrid(np.arange(16) + .5, np.arange(16) + .5), -1)
        for t in P[(P.max(1) > 0).all(1) & (P.min(1) < 16).all(1)]:
            a, b, c = t
            d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(d) < 1e-6:
                continue
            u = ((g[..., 0] - a[0]) * (c[1] - a[1]) - (g[..., 1] - a[1]) * (c[0] - a[0])) / d
            v = ((b[0] - a[0]) * (g[..., 1] - a[1]) - (b[1] - a[1]) * (g[..., 0] - a[0])) / d
            m |= (u >= 0) & (v >= 0) & (u + v <= 1)
        rows = [sum(1 << x for x in range(16) if m[y, x]) for y in range(16)]
        r = bytearray(struct.pack('<16H', *rows))
        for i, k in enumerate(self.f['masks']):
            if k == r:
                return i
        self.f['masks'].append(r)
        return len(self.f['masks']) - 1

    def page_model(self, model, page, ox, oy):
        r = bytearray(struct.pack('<HHhh', model, page, ox, oy))
        for i, p in enumerate(self.f['pms']):
            if p == r:
                return i
        self.f['pms'].append(r)
        return len(self.f['pms']) - 1

    def floor(self, page, sets, mts):
        """ground patches: [(column, row, metatile)] -> (count, first vertex)"""
        if not mts:
            return 0, 0
        first = len(self.f['verts'])
        for cx, cy, mt in mts:
            ox, oy = self.picture(page, metatile_image(sets[0], sets[1], mt))
            a = (cx, 0.01, cy, ox, oy, 1.0)
            b = (cx + 1, 0.01, cy, ox + 16, oy, 1.0)
            c = (cx + 1, 0.01, cy + 1, ox + 16, oy + 16, 1.0)
            d = (cx, 0.01, cy + 1, ox, oy + 16, 1.0)
            for v in (a, b, c, a, c, d):
                self.f['verts'].append(struct.pack('<6f', *v))
        return len(self.f['verts']) - first, first

    def drop(self, which):
        """take placements away; which(i, layout, model, x, y) says so"""
        old = self.f['places']
        keep, new = [], {}
        gone = []
        for i, p in enumerate(old):
            a = (u16(p, 0), u16(self.f['pms'][u16(p, 2)], 0), u16(p, 4), u16(p, 6))
            if which(i, *a):
                gone.append(a)
            else:
                new[i] = len(keep)
                keep.append(p)
        conds = []
        for c in self.f['conds']:
            if u16(c, 0) in new:
                c = bytearray(c)
                struct.pack_into('<H', c, 0, new[u16(c, 0)])
                conds.append(c)
        self.f['places'], self.f['conds'] = keep, conds
        return gone

    def onto(self, lid, x, y, tris, uvs, pic, without=()):
        """set more triangles on the model that stands at x, y (a roof's domes on its house): its own faces, cells and floor stay,
        but for those of its faces that lie wholly in one of the boxes `without`"""
        rows = [q for q in self.f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)]
        assert len(rows) == 1, '%d models start at %d,%d on layout %d' % (len(rows), x, y, lid)
        pm = self.f['pms'][u16(rows[0], 2)]
        old, page = self.f['models'][u16(pm, 0)], u16(pm, 2)
        ox, oy = struct.unpack_from('<hh', pm, 4)
        px, py = self.picture(page, pic)
        w, h, fv, vc, at = old[0], old[1], u32(old, 4), u32(old, 8), u32(old, 12)
        first = len(self.f['verts'])
        gone = 0
        for t in range(fv, fv + (vc & 0x7FFFFFFF), 3):
            q = [struct.unpack('<6f', self.f['verts'][t + j]) for j in range(3)]
            if any(all(b[0] <= x + v[0] <= b[2] and b[1] <= y + v[2] <= b[3] and b[4] <= v[1] <= b[5] for v in q) for b in without):
                gone += 1
            else:
                self.f['verts'] += self.f['verts'][t:t + 3]
        if without:
            print('  %d of its own triangles taken out' % gone)
        sh, n = shades(tris)
        for t, uv, s, nn in zip(tris, uvs, sh, n):
            for j in ((0, 2, 1) if nn[1] > 0.7 else (0, 1, 2)):
                self.f['verts'].append(struct.pack('<6f', *t[j], uv[j][0] + px - ox, uv[j][1] + py - oy, s[j]))
        to = len(self.f['heights'])
        for k in range(w * h):
            cx, cy = k % w, k // w
            over = (tris[:, :, 0].max(1) > cx + 1e-3) & (tris[:, :, 0].min(1) < cx + 1 - 1e-3) \
                & (tris[:, :, 2].max(1) > cy + 1e-3) & (tris[:, :, 2].min(1) < cy + 1 - 1e-3)
            top = int(round(16 * tris[over][:, :, 1].max())) if over.any() else 0
            was = self.f['heights'][at + k]
            self.f['heights'].append(was if was == 0xFF or was == 0 else min(max(was, top), 254))
            self.f['foot'].append(self.f['foot'][at + k])
            self.f['quarters'].append(self.f['quarters'][at + k])
        m = bytearray(old)
        struct.pack_into('<III', m, 4, first, (len(self.f['verts']) - first) | (vc & STATIC), to)
        self.f['models'].append(m)
        struct.pack_into('<H', rows[0], 2, self.page_model(len(self.f['models']) - 1, page, ox, oy))

    def place(self, lid, pm, x, y, ground, extra):
        row = bytearray(struct.pack('<6HI', lid, pm, x, y, ground, extra[0], extra[1]))
        at = 0
        while at < len(self.f['places']) and u16(self.f['places'][at], 0) <= lid:
            at += 1
        # (first of its map, so that it owns its cells before a wall's rectangle does)
        while at > 0 and u16(self.f['places'][at - 1], 0) == lid:
            at -= 1
        self.f['places'].insert(at, row)
        for c in self.f['conds']:
            if u16(c, 0) >= at:
                struct.pack_into('<H', c, 0, u16(c, 0) + 1)

    def compact(self):
        """leave out what no placement uses"""
        f = self.f
        pm = sorted({u16(p, 2) for p in f['places']})
        mo = sorted({u16(f['pms'][i], 0) for i in pm})
        pg = sorted({u16(f['pms'][i], 2) for i in pm})
        npm, nmo, npg = ({k: i for i, k in enumerate(v)} for v in (pm, mo, pg))
        verts, heights, foot, quarters, models = [], bytearray(), [], bytearray(), []
        hs = {}
        for i in mo:
            m = bytearray(f['models'][i])
            fv, vc, h, n = u32(m, 4), u32(m, 8), u32(m, 12), m[0] * m[1]
            struct.pack_into('<I', m, 4, len(verts))
            verts += f['verts'][fv:fv + (vc & 0x7FFFFFFF)]
            k = (bytes(f['heights'][h:h + n]), tuple(f['foot'][h:h + n]), bytes(f['quarters'][h:h + n]))
            if k not in hs:
                hs[k] = len(heights)
                heights += k[0]
                foot += k[1]
                quarters += k[2]
            struct.pack_into('<I', m, 12, hs[k])
            models.append(m)
        ex = {}
        for p in f['places']:
            n, a = u16(p, 10), u32(p, 12)
            if n:
                if (a, n) not in ex:
                    ex[(a, n)] = len(verts)
                    verts += f['verts'][a:a + n]
                struct.pack_into('<I', p, 12, ex[(a, n)])
            else:
                struct.pack_into('<I', p, 12, 0)
            struct.pack_into('<H', p, 2, npm[u16(p, 2)])
        ma = sorted({k for k in foot if k != 0xFFFF})
        nma = {k: i for i, k in enumerate(ma)}
        pms = []
        for i in pm:
            r = bytearray(f['pms'][i])
            struct.pack_into('<HH', r, 0, nmo[u16(r, 0)], npg[u16(r, 2)])
            pms.append(r)
        if f['anim'] is not None:
            runs, _ = read_anim(f['anim'])
            runs = [[npg[r[0]]] + list(r[1:]) for r in runs if r[0] in npg]
            f['anim'] = write_anim(runs) if runs else None
        f['masks'] = [f['masks'][i] for i in ma]
        f['foot'] = [k if k == 0xFFFF else nma[k] for k in foot]
        f['pms'], f['models'], f['verts'], f['heights'], f['quarters'] = pms, models, verts, heights, quarters
        f['pages'], f['texels'] = [f['pages'][i] for i in pg], [f['texels'][i] for i in pg]

    def write(self, path):
        for k, lim in (('models', 65535), ('pms', 65535), ('places', 65535), ('heights', 65535), ('masks', 65534)):
            assert len(self.f[k]) <= lim, k
        return write(self.f, path)


def main():
    a = sys.argv[1:]

    def opt(name, default=None):
        if name in a:
            i = a.index(name)
            v = a[i + 1]
            del a[i:i + 2]
            return v
        return default
    src, dst, only = opt('--buildings', BUILDINGS), opt('--out'), opt('--only')
    check, keepu = '--check' in a, '--keep-unused' in a
    a = [v for v in a if not v.startswith('--')]
    from wjkit import folder
    g = Game(src)
    made = json.load(open(MADE)) if os.path.exists(MADE) else []
    n = 0
    for path in a:
        for e in json.load(open(path)):
            if only and e['prop'] not in only.split(','):
                continue
            p = e['prop'] if e['prop'].endswith('.glb') else os.path.join(HERE, 'props', e['prop'] + '.glb')
            name = os.path.basename(p)[:-4]
            lid, L = g.layout(e['map'])
            sets = folder(L['primary_tileset']), folder(L['secondary_tileset'])
            tris, uvs, pic, ex = read_glb(p)
            w, h = (int(v) for v in ex.get('wj_cells', (math.ceil(tris[:, :, 0].max() - .01),
                                                       math.ceil(tris[:, :, 2].max() - .01))))
            push = e.get('push', (0, 0, 0))
            if any(push):
                tris = tris + np.array(push) / 16.0
            ground = e.get('ground', ex.get('wj_ground'))
            for x, y in e.get('onto', []):
                assert [lid, x, y, name] not in made, '%s is on the model at %d,%d already: start from the buildings.bin before it' % (name, x, y)
                g.onto(lid, x, y, tris, uvs, pic, e.get('without', ()))
                made.append([lid, x, y, name])
                n += 1
                print('%s set on the model at %d,%d on %s (layout %d)' % (name, x, y, e['map'], lid))
            for x, y in e.get('at', []):
                old = [q for q in g.f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)]
                old = [q for q in old if tuple(g.f['models'][u16(g.f['pms'][u16(q, 2)], 0)][:2]) == (w, h)] or old
                mine = [m for m in made if m[0] == lid and m[1] == x and m[2] == y]
                g.drop(lambda i, l, m, px, py: l == lid and [l, px, py] in [k[:3] for k in mine] and
                       i in [j for j, q in enumerate(g.f['places']) if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)][:len(mine)])
                made = [m for m in made if m not in mine]
                d = e.get('drop', [])
                gone = g.drop(lambda i, l, m, px, py: l == lid and (
                    (d == '*' and x <= px < x + w and y <= py < y + h) or
                    (d != '*' and any((px, py) == tuple(q[:2]) and (len(q) < 3 or q[2] == m) for q in d))))
                page = g.page_of(lid)
                ox, oy = g.picture(page, pic)
                m = g.model((name, tuple(push)), tris, uvs, w, h)
                fl = [(int(k.split(',')[0]), int(k.split(',')[1]), int(v, 16)) for k, v in e.get('floors', {}).items()]
                if ground is None:
                    assert old, '%s at %d,%d on %s: no ground given and no model there to take it from' % (name, x, y, e['map'])
                    gr, extra = u16(old[0], 8), (u16(old[0], 10), u32(old[0], 12))
                else:
                    gr, extra = int(str(ground), 16), None
                g.place(lid, g.page_model(m, page, ox, oy), x, y, gr, extra if extra and not fl else g.floor(page, sets, fl))
                made.append([lid, x, y, name])
                n += 1
                print('%s at %d,%d on %s (layout %d, page %d)%s' % (name, x, y, e['map'], lid, page,
                      ', took away ' + ', '.join('model %d at %d,%d' % q[1:] for q in gone) if gone else ''))
    if check:
        return
    if not keepu:
        g.compact()
    out = dst or src
    print('%d placed; %d bytes -> %s' % (n, g.write(out), out))
    if out == BUILDINGS or dst is None:
        json.dump(sorted(made), open(MADE, 'w'), indent=0)


if __name__ == '__main__':
    main()
