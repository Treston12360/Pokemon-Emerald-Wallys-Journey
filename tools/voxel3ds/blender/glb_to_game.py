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
                                    the prop's own cells); [x, y, model] takes only that one, [x, y, w, h] the one that is
                                    w by h cells ("onto" takes [x, y, w, h] too: a wall and a shelf often start at one cell).
                                    Without a "prop" and "same": only taken away, the squares are the map's own drawing again
   "onto": [[1, 26]],               instead of "at": set on the model that starts at this cell (domes on a house's roof), which
                                    stays; once only - to change it start again from the buildings.bin before it. A fifth number: the
                                    model (list_models.py), where two of a size start at one cell
   "without": [[x0, z0, x1, z1, low, high]],   ... first take the old model's own faces out that lie wholly in these boxes (the
                                    map's tiles and heights): a new front for an old house. The floor drawn under it (flat, on
                                    the ground) stays, unless the box has a seventh number. Without a "prop": they are only taken out
                                    (and with "ground", that is the floor under the model from now on), or make room for a "hang"
   "push": [dx, dy, dz],            moved, in pixels
   "move": [dx, dy, dz],            the old model itself, moved, in pixels ("onto" says which; no "prop")
   "lay": [[x0, z0, x1, z1, "223"]],  floor laid over what is there (the map's tiles; "map" for the map's own drawing; a sixth
                                    number: how high, 0.036; a seventh: on ground raised this many px): a painted shadow or a line gone
   "hang": [[x0, x1, z, low, high, from]],  a piece of wall over the old one, its drawing taken from the map's own at pixel
                                    column `from` (rows as they are there), or `from` "237;227": the foot of these metatiles, side
                                    by side. With "lay" and "hang" the "prop" may be left out. A seventh number: how bright (0.91 as the
                                    old walls that stand back, whose light is 0.8)
   "under": [[x, y, "208"]],        the floor drawn under single cells ("map": the map's own drawing), whatever model has them (all
                                    that have, open or shut): the
                                    old ones have the room's floor there, a white line where it looks out beside their black. No
                                    "prop" and no "at"
   "patch": [[x, y, "318"]],        the floor under single cells of the model that starts at "onto", the whole square of the metatile; its
                                    ground and its other floor pieces stay (the mat before the Battle Tower's door)
   "paint": [[x0, x1, "219;221"]],  the old model's own picture painted over: its columns of squares x0 to x1 (the map's) with these
                                    metatiles, from its picture's top row down: a wall with a cupboard painted on it plain again,
                                    or whole where it had a hole. "onto" says which; no "prop"
   "same": [x, y],                  no "prop": the model that starts at this cell ([x, y, w, h] / [x, y, model] as above) stood at the cells "at"
                                    too, with its floor
   "deck": [[x, y, 6]],             no "prop": who stands on this square stands this many px up (on a stool)
   "when": [c, r, "277"],           the prop is there only while its cell c, r (column, row) holds this metatile (a door a script opens)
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
        box = im.getbbox()
        im = im.crop((0, 0, box[2], box[3]))        # (its clear right and lower edge is not packed)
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

    def size(self, model):
        return tuple(self.f['models'][model][:2])

    def onto(self, lid, x, y, tris, uvs, pic, without=(), size=None):
        """set more triangles on the model that stands at x, y (a roof's domes on its house): its own faces, cells and floor stay,
        but for those of its faces that lie wholly in one of the boxes `without`"""
        rows = [q for q in self.f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)
                and (size is None or self.size(u16(self.f['pms'][u16(q, 2)], 0)) == tuple(size[:2]))
                and (size is None or len(size) < 3 or u16(self.f['pms'][u16(q, 2)], 0) == size[2])]
        assert len(rows) == 1, '%d models start at %d,%d on layout %d' % (len(rows), x, y, lid)
        pm = self.f['pms'][u16(rows[0], 2)]
        old, page = self.f['models'][u16(pm, 0)], u16(pm, 2)
        ox, oy = struct.unpack_from('<hh', pm, 4)
        px, py = self.picture(page, pic) if pic is not None else (0, 0)
        w, h, fv, vc, at = old[0], old[1], u32(old, 4), u32(old, 8), u32(old, 12)
        first = len(self.f['verts'])
        gone = 0
        for t in range(fv, fv + (vc & 0x7FFFFFFF), 3):
            q = [struct.unpack('<6f', self.f['verts'][t + j]) for j in range(3)]
            flat = max(v[1] for v in q) < 0.07 and max(v[1] for v in q) - min(v[1] for v in q) < 1e-3     # its floor
            if any(all(b[0] <= x + v[0] <= b[2] and b[1] <= y + v[2] <= b[3] and b[4] <= v[1] <= b[5] for v in q)
                   and (not flat or len(b) > 6) for b in without):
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

    def set_ground(self, lid, x, y, size, mt):
        """another floor under all of the model that stands at x, y, without the patches it had"""
        self.known(lid, mt)
        for q in self.f['places']:
            if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y) and (not size or self.size(u16(self.f['pms'][u16(q, 2)], 0)) == tuple(size[:2])):
                struct.pack_into('<HHI', q, 8, mt, 0, 0)

    def move(self, lid, x, y, size, by):
        """the model that stands at x, y moved within its cells (a copy: others of its kind stay)"""
        rows = [q for q in self.f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)
                and (size is None or self.size(u16(self.f['pms'][u16(q, 2)], 0)) == tuple(size))]
        assert len(rows) == 1, '%d models start at %d,%d on layout %d' % (len(rows), x, y, lid)
        pm = self.f['pms'][u16(rows[0], 2)]
        m = bytearray(self.f['models'][u16(pm, 0)])
        fv, vc, first = u32(m, 4), u32(m, 8), len(self.f['verts'])
        for i in range(fv, fv + (vc & 0x7FFFFFFF)):
            v = list(struct.unpack('<6f', self.f['verts'][i]))
            self.f['verts'].append(struct.pack('<6f', v[0] + by[0] / 16.0, v[1] + by[1] / 16.0, v[2] + by[2] / 16.0, *v[3:]))
        struct.pack_into('<I', m, 4, first)
        self.f['models'].append(m)
        ox, oy = struct.unpack_from('<hh', pm, 4)
        struct.pack_into('<H', rows[0], 2, self.page_model(len(self.f['models']) - 1, u16(pm, 2), ox, oy))

    def picture_of(self, pm):
        """the picture a placement's model is drawn with, taken from its page -> (picture, its first column and row for the
        model, the model, the page)"""
        pm = self.f['pms'][pm]
        k, page = u16(pm, 0), u16(pm, 2)
        ox, oy = struct.unpack_from('<hh', pm, 4)
        m = self.f['models'][k]
        fv, vc = u32(m, 4), u32(m, 8) & 0x7FFFFFFF
        uv = [struct.unpack_from('<2f', self.f['verts'][i], 12) for i in range(fv, fv + vc)]
        u0, v0 = (math.floor(min(q[j] for q in uv) + .01) for j in (0, 1))
        u1, v1 = (math.ceil(max(q[j] for q in uv) - .01) for j in (0, 1))
        w = u16(self.f['pages'][page], 0)
        im = Image.new('RGBA', (u1 - u0, v1 - v0), (0, 0, 0, 0))
        tex = self.f['texels'][page]
        for j in range(im.height):
            for i in range(im.width):
                c = struct.unpack_from('<H', tex, 2 * spread(ox + u0 + i, oy + v0 + j, w))[0]
                if c & 1:
                    im.putpixel((i, j), tuple((c >> s & 31) * 255 // 31 for s in (11, 6, 1)) + (255,))
        return im, u0, v0, k, page

    def paint(self, lid, x, y, size, jobs, sets):
        """the model's picture taken from its page, painted, put back in a place of its own (others that use it keep theirs)"""
        from wjkit import tiles
        rows = [q for q in self.f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)
                and (size is None or self.size(u16(self.f['pms'][u16(q, 2)], 0)) == tuple(size))]
        assert len(rows) == 1, '%d models start at %d,%d on layout %d' % (len(rows), x, y, lid)
        im, u0, v0, k, page = self.picture_of(u16(rows[0], 2))
        u1, v1 = u0 + im.width, v0 + im.height
        # which row of the map its picture begins at (most at the model's first one): where it looks most like the map's own drawing
        from wjkit import Art
        art = Art(str(lid))
        best = None
        have = np.asarray(im.convert('RGBA')).astype(int)
        for dy in range(-32, 33):
            own = np.asarray(art.cut(16 * x + u0, 16 * y + v0 + dy, 16 * x + u1, 16 * y + v1 + dy).convert('RGBA')).astype(int)
            on = (have[..., 3] > 127) & (own[..., 3] > 127)
            if on.sum() < on.size * .4:
                continue
            miss = (np.abs(have - own)[..., :3].sum(2) > 24)[on].mean() + abs(dy) * 1e-4
            if best is None or miss < best[0]:
                best = (miss, dy)
        dy = best[1] if best and best[0] < .6 else 0
        if dy:
            print('  its picture begins %d rows into the map\'s drawing' % dy)
        for x0, x1, spec in jobs:
            one = tiles(sets, spec)
            for cx in range(x0, x1):
                im.paste(one, (16 * (cx - x) - u0, 0 - v0 - dy), one)
        px, py = self.picture(page, im)
        struct.pack_into('<H', rows[0], 2, self.page_model(k, page, px - u0, py - v0))

    def under(self, lid, sets, cells):
        """another floor under single cells: {(x, y): metatile}, for every model that has the cell; -> how many"""
        n = 0
        for p in self.f['places']:
            if u16(p, 0) != lid:
                continue
            pm = self.f['pms'][u16(p, 2)]
            x, y = u16(p, 4), u16(p, 6)
            w, h = self.size(u16(pm, 0))
            mine = {(cx, cy): cells[x + cx, y + cy] for cy in range(h) for cx in range(w) if (x + cx, y + cy) in cells}
            if not mine:
                continue
            n += len(mine)
            if len(mine) == w * h and len(set(mine.values())) == 1:      # all of it: its own ground
                struct.pack_into('<H', p, 8, next(iter(mine.values())))
                struct.pack_into('<HI', p, 10, 0, 0)
                continue
            # A patch lies a hair over the ground (0.01), which looks out past its edge as a thin line: there the ground is the map's own
            # drawing (0xFFFF), and every cell has its patch: these, the ones it had, and what its ground was
            # (a cell given "map" - 0xFFFF here - needs no patch: the ground is the map's own drawing)
            old, first, had = [], u32(p, 12), set()
            for k in range(first, first + u16(p, 10), 6):
                v = [struct.unpack('<6f', self.f['verts'][k + j]) for j in range(6)]
                c = math.floor(min(q[0] for q in v) + .02), math.floor(min(q[2] for q in v) + .02)
                if c not in mine:
                    old += self.f['verts'][k:k + 6]
                    had.add(c)
            was = u16(p, 8)
            if was != 0xFFFF:
                mine.update({(cx, cy): was for cy in range(h) for cx in range(w) if (cx, cy) not in mine and (cx, cy) not in had})
            a, b = self.floor(u16(pm, 2), sets, [(cx, cy, mt) for (cx, cy), mt in sorted(mine.items()) if mt != 0xFFFF])
            if not a:
                b = len(self.f['verts'])
            self.f['verts'] += old
            struct.pack_into('<H', p, 8, 0xFFFF)
            struct.pack_into('<HI', p, 10, a + len(old), b)
        return n

    def patch(self, lid, x, y, size, sets, cells):
        """the whole square of these metatiles under single cells {(x, y): metatile} of the model that starts at x, y; its ground and its
        other patches stay"""
        n = 0
        for p in self.f['places']:
            if (u16(p, 0), u16(p, 4), u16(p, 6)) != (lid, x, y):
                continue
            pm = self.f['pms'][u16(p, 2)]
            if size and self.size(u16(pm, 0)) != tuple(size):
                continue
            mine = {(cx - x, cy - y): mt for (cx, cy), mt in cells.items()}
            old, first = [], u32(p, 12)
            for k in range(first, first + u16(p, 10), 6):
                v = [struct.unpack('<6f', self.f['verts'][k + j]) for j in range(6)]
                if (math.floor(min(q[0] for q in v) + .02), math.floor(min(q[2] for q in v) + .02)) not in mine:
                    old += self.f['verts'][k:k + 6]
            a, b = self.floor(u16(pm, 2), sets, [(cx, cy, mt) for (cx, cy), mt in sorted(mine.items())])
            self.f['verts'] += old
            struct.pack_into('<HI', p, 10, a + len(old), b)
            n += 1
        return n

    def known(self, lid, mt):
        """the game has only the squares a map is drawn with at hand: a floor under a model that is none of them is not drawn at all"""
        if not hasattr(self, '_drawn'):
            self._drawn = {}
        if lid not in self._drawn:
            l = self.layouts[lid - 1]
            b = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
            self._drawn[lid] = {v & 0x3FF for v in struct.unpack('<%dH' % (len(b) // 2), b[:len(b) // 2 * 2])}
        if mt != 0xFFFF and mt < 0x400 and mt not in self._drawn[lid]:
            print('  NOTE: the floor %03X is on no square of layout %d: the game does not draw it there' % (mt, lid))

    def place(self, lid, pm, x, y, ground, extra):
        self.known(lid, ground)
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

    def when(self, lid, x, y, c, r, mt):
        """the placement just put at x, y (the first of its map) stands only while its cell c, r holds the metatile"""
        i = next(i for i, p in enumerate(self.f['places']) if u16(p, 0) == lid)
        assert (u16(self.f['places'][i], 4), u16(self.f['places'][i], 6)) == (x, y)
        self.f['conds'].append(bytearray(struct.pack('<HHBB', i, mt, c, r)))
        self.f['conds'].sort(key=lambda v: u16(v, 0))

    def same(self, lid, src, x, y):
        """the model that starts at src stood at x, y too"""
        rows = [q for q in self.f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, src[0], src[1])
                and (len(src) != 4 or self.size(u16(self.f['pms'][u16(q, 2)], 0)) == tuple(src[2:]))
                and (len(src) != 3 or u16(self.f['pms'][u16(q, 2)], 0) == src[2])]
        assert len(rows) == 1, '%d models start at %d,%d on layout %d' % (len(rows), src[0], src[1], lid)
        q = rows[0]
        self.place(lid, u16(q, 2), x, y, u16(q, 8), (u16(q, 10), u32(q, 12)))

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


def patches(e, sets, name, origin):
    """the "lay" and "hang" of a place as triangles from the model's corner `origin`, with their picture"""
    from wjkit import Art, tiles
    tris, uvs, pics, y = [], [], {}, 0

    def put(im):
        nonlocal y
        k = (im.size, im.tobytes())
        if k not in pics:
            pics[k] = (im, y)
            y += im.height
        return pics[k][1]

    def quad(p, t):
        for i in ((0, 1, 2), (0, 2, 3)):
            tris.append([p[j] for j in i])
            uvs.append([t[j] for j in i])
    ox, oz = origin
    art = Art(name)
    for q in e.get('lay', []):
        x0, z0, x1, z1, mt = q[:5]
        h = q[5] if len(q) > 5 else 0.036
        for cz in range(math.floor(z0), math.ceil(z1)):
            for cx in range(math.floor(x0), math.ceil(x1)):
                a, b, c, d = max(x0, cx), max(z0, cz), min(x1, cx + 1), min(z1, cz + 1)
                own = art.ids[cz * art.w + cx] if mt == 'map' else int(mt, 16)
                v = put(metatile_image(sets[0], sets[1], own))
                up = (q[6] if len(q) > 6 else 0) / 16.0
                k = 1.36 * h - oz + up   # (seen from the game's camera it lies over the floor `h` below only if it is moved this much)
                t = h + up
                quad([(a - ox, t, b + k), (c - ox, t, b + k), (c - ox, t, d + k), (a - ox, t, d + k)],
                     [(16 * (a - cx), v + 16 * (b - cz)), (16 * (c - cx), v + 16 * (b - cz)),
                      (16 * (c - cx), v + 16 * (d - cz)), (16 * (a - cx), v + 16 * (d - cz))])
    for x0, x1, z, low, high, src, *more in e.get('hang', []):
        w = int(round(16 * (x1 - x0)))
        light = more[0] if more else 1.0
        top, bottom = int(round(16 * (z - high))), int(round(16 * (z - low)))
        if isinstance(src, str):
            one = tiles(sets, src)
            im = Image.new('RGBA', (w, bottom - top))
            for i in range(0, w, one.width):
                im.paste(one.crop((0, one.height - (bottom - top), one.width, one.height)), (i, 0))
        else:
            im = art.cut(src, top, src + w, bottom)
        if light != 1.0:
            im = Image.merge('RGBA', [c.point(lambda q: int(round(q * light))) if i < 3 else c for i, c in enumerate(im.split())])
        v = put(im)
        z += 0.01
        quad([(x0 - ox, high, z - oz), (x1 - ox, high, z - oz), (x1 - ox, low, z - oz), (x0 - ox, low, z - oz)],
             [(0, v), (w, v), (w, v + bottom - top), (0, v + bottom - top)])
    pic = Image.new('RGBA', (max(im.width for im, _ in pics.values()), y), (0, 0, 0, 0))
    for im, at in pics.values():
        pic.paste(im, (0, at))
    # (wound as read_glb gives them: outwards, seen from above or from the south)
    t = np.array(tris, float)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    flip = (n[:, 1] < -1e-9) | ((abs(n[:, 1]) < 1e-9) & (n[:, 2] < 0))
    u = np.array(uvs, float)
    t[flip], u[flip] = t[flip][:, ::-1], u[flip][:, ::-1]
    return t, u, pic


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
            if only and e.get('prop') not in only.split(','):
                continue
            lid, L = g.layout(e['map'])
            sets = folder(L['primary_tileset']), folder(L['secondary_tileset'])
            if 'move' in e:
                for x, y, *size in e['onto']:
                    g.move(lid, x, y, size or None, e['move'])
                    print('the model at %d,%d on %s moved' % (x, y, e['map']))
                    n += 1
                continue
            if 'paint' in e:
                for x, y, *size in e['onto']:
                    g.paint(lid, x, y, size or None, e['paint'], sets)
                    print('the picture of the model at %d,%d on %s painted' % (x, y, e['map']))
                    n += 1
                continue
            if 'deck' in e:
                for x, y, up in e['deck']:
                    g.f['decks'] = [d for d in g.f['decks'] if (u16(d, 0), d[2], d[3]) != (lid, x, y)]
                    g.f['decks'].append(bytearray(struct.pack('<H6B', lid, x, y, up, up, 0, 0)))
                    print('who stands at %d,%d on %s stands %d px up' % (x, y, e['map'], up))
                    n += 1
                g.f['decks'].sort(key=lambda d: (u16(d, 0), d[3], d[2]))
                continue
            if 'same' in e or 'drop' in e and 'prop' not in e:
                d = e.get('drop', [])
                gone = g.drop(lambda i, l, m, px, py: l == lid and any((px, py) == tuple(q[:2]) and (len(q) < 3 or (len(q) == 3 and q[2] == m) or
                                                                       (len(q) == 4 and g.size(m) == tuple(q[2:]))) for q in d))
                if 'same' not in e:
                    print('taken away on %s: ' % e['map'] + ', '.join('model %d at %d,%d' % q[1:] for q in gone))
                    n += 1
                    continue
                for x, y in e['at']:
                    g.same(lid, e['same'], x, y)
                    print('the model at %d,%d on %s at %d,%d too, took away %d' % (e['same'][0], e['same'][1], e['map'], x, y, len(gone)))
                    n += 1
                continue
            if 'under' in e:
                k = g.under(lid, sets, {(x, y): 0xFFFF if mt == 'map' else int(mt, 16) for x, y, mt in e['under']})
                print('another floor under %d cells of models on %s (layout %d)' % (k, e['map'], lid))
                n += 1
                continue
            if 'patch' in e:
                for x, y, *size in e['onto']:
                    k = g.patch(lid, x, y, size or None, sets, {(cx, cy): int(mt, 16) for cx, cy, mt in e['patch']})
                    print('the floor of %d squares under the model at %d,%d on %s: %d' % (len(e['patch']), x, y, e['map'], k))
                    n += 1
                continue
            if 'lay' in e or 'hang' in e:
                x, y, *size = e['onto'][0]
                g.onto(lid, x, y, *patches(e, sets, e['map'], (x, y)), () if e.get('prop') else e.get('without', ()), size or None)
                print('patches on the model at %d,%d on %s (layout %d)' % (x, y, e['map'], lid))
                n += 1
                if not e.get('prop'):
                    continue
            if 'prop' not in e:                      # "without" alone: only taken out
                for x, y, *size in e['onto']:
                    g.onto(lid, x, y, np.zeros((0, 3, 3)), np.zeros((0, 3, 2)), None, e['without'], size or None)
                    if 'ground' in e:
                        g.set_ground(lid, x, y, size, int(e['ground'], 16))
                    print('  of the model at %d,%d on %s (layout %d)' % (x, y, e['map'], lid))
                    n += 1
                continue
            p = e['prop'] if e['prop'].endswith('.glb') else os.path.join(HERE, 'props', e['prop'] + '.glb')
            name = os.path.basename(p)[:-4]
            tris, uvs, pic, ex = read_glb(p)
            w, h = (int(v) for v in ex.get('wj_cells', (math.ceil(tris[:, :, 0].max() - .01),
                                                       math.ceil(tris[:, :, 2].max() - .01))))
            push = e.get('push', (0, 0, 0))
            if any(push):
                tris = tris + np.array(push) / 16.0
            ground = e.get('ground', ex.get('wj_ground'))
            for x, y, *size in e.get('onto', []):
                assert [lid, x, y, name] not in made, '%s is on the model at %d,%d already: start from the buildings.bin before it' % (name, x, y)
                g.onto(lid, x, y, tris, uvs, pic, e.get('without', ()), size or None)
                made.append([lid, x, y, name])
                n += 1
                print('%s set on the model at %d,%d on %s (layout %d)' % (name, x, y, e['map'], lid))
            stood = {}                 # what stood there before anything of this entry was taken away: its floor stays
            for x, y in e.get('at', []):
                old = [q for q in g.f['places'] if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)]
                stood[x, y] = [q for q in old if tuple(g.f['models'][u16(g.f['pms'][u16(q, 2)], 0)][:2]) == (w, h)] or old
            for x, y in e.get('at', []):
                old = stood[x, y]
                mine = [m for m in made if m[0] == lid and m[1] == x and m[2] == y]
                g.drop(lambda i, l, m, px, py: l == lid and [l, px, py] in [k[:3] for k in mine] and
                       i in [j for j, q in enumerate(g.f['places']) if (u16(q, 0), u16(q, 4), u16(q, 6)) == (lid, x, y)][:len(mine)])
                made = [m for m in made if m not in mine]
                d = e.get('drop', []) if e.get('drop') == '*' or [x, y] == list(e['at'][0]) else []      # (named ones once)
                gone = g.drop(lambda i, l, m, px, py: l == lid and (
                    (d == '*' and x <= px < x + w and y <= py < y + h) or
                    (d != '*' and any((px, py) == tuple(q[:2]) and (len(q) < 3 or (len(q) == 3 and q[2] == m) or
                                                                    (len(q) == 4 and g.size(m) == tuple(q[2:]))) for q in d))))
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
                if 'when' in e:
                    g.when(lid, x, y, e['when'][0], e['when'][1], int(e['when'][2], 16))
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
