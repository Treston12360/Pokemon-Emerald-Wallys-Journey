"""A small modelling kit for Wally's Journey's furniture, on top of Blender (bpy).

Everything is in the game's pixels: 16 to a tile, x east, y up, z south, from the model's north-west corner - so a model is
drawn over the 2D map it stands on. A Prop collects shapes (box, cylinder, lathe, prism, sloped block ...), each face with a
piece of the prop's own little picture; pieces are cut from the game's own drawings (Art) or are one flat colour of them.
save() builds it as a Blender mesh with a nearest-sampled picture and writes props/NAME.glb, which opens in Blender and
Godot and which glb_to_game.py puts into the game. A model edited by hand in Blender and exported again as .glb goes the
same way: nothing here has to know about it.

Session of 2026-12-29 (Brennan: "look into 3D programs Godot and blender for help with 3D").
"""
import json
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from metatile_art import metatile_image, ROOT  # noqa: E402

PROPS = os.path.join(HERE, 'props')


def folder(tileset):
    """gTileset_GenericBuilding -> generic_building (the folder under data/tilesets)"""
    s = tileset.replace('gTileset_', '')
    out = ''
    for i, ch in enumerate(s):
        if ch.isupper() and i and (not s[i - 1].isupper() or (i + 1 < len(s) and s[i + 1].islower())):
            out += '_'
        out += ch.lower()
    for kind in ('primary', 'secondary'):
        d = os.path.join(ROOT, 'data/tilesets', kind)
        for name in os.listdir(d):
            if name.replace('_', '') == out.replace('_', ''):
                return name
    raise KeyError(tileset)


_LAYOUTS = None


def layout(name):
    """(number, layout) of a map's layout, by name without _Layout or by number"""
    global _LAYOUTS
    if _LAYOUTS is None:
        _LAYOUTS = json.load(open(os.path.join(ROOT, 'data/layouts/layouts.json')))['layouts']
    for i, l in enumerate(_LAYOUTS):
        if l and (str(name) == str(i + 1) or l.get('name', '').replace('_Layout', '') == str(name)):
            return i + 1, l
    raise KeyError(name)


class Art:
    """The drawing of one map, in its own pixels."""

    def __init__(self, name):
        self.number, l = layout(name)
        self.w, self.h = l['width'], l['height']
        self.sets = folder(l['primary_tileset']), folder(l['secondary_tileset'])
        d = open(os.path.join(ROOT, l['blockdata_filepath']), 'rb').read()
        self.ids = [(d[2 * i] | d[2 * i + 1] << 8) & 0x3FF for i in range(self.w * self.h)]
        self._c = {}

    def tile(self, mt, layers=(0, 1)):
        k = (mt, layers)
        if k not in self._c:
            self._c[k] = metatile_image(self.sets[0], self.sets[1], mt, layers)
        return self._c[k]

    def cut(self, x0, y0, x1, y1, layers=(0, 1)):
        """the map's pixels x0..x1, y0..y1 (RGBA; clear where nothing is drawn)"""
        out = Image.new('RGBA', (x1 - x0, y1 - y0), (0, 0, 0, 0))
        for cy in range(y0 // 16, (y1 - 1) // 16 + 1):
            for cx in range(x0 // 16, (x1 - 1) // 16 + 1):
                if 0 <= cx < self.w and 0 <= cy < self.h:
                    out.paste(self.tile(self.ids[cy * self.w + cx], layers), (16 * cx - x0, 16 * cy - y0))
        return out

    def pixel(self, x, y, layers=(0, 1)):
        return self.cut(x, y, x + 1, y + 1, layers).getpixel((0, 0))


ALL = {}


def prop(f):
    """@prop before a function that makes a Prop: make_props.py knows it by its name"""
    ALL[f.__name__] = f
    return f


def paint(text, **pal):
    """a little picture from letters: one line a row of pixels, pal: letter = '#rrggbb'; '.' clear"""
    rows = [r.strip() for r in text.strip().split('\n')]
    w = max(len(r) for r in rows)
    im = Image.new('RGBA', (w, len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != '.':
                v = pal[c]
                im.putpixel((x, y), (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16), 255))
    return im


def tiles(sets, spec):
    """metatiles of a tile set put together: sets (primary, secondary), spec '26E,26F;276,277' (rows; '-' none)"""
    rows = [r.split(',') for r in spec.split(';')]
    im = Image.new('RGBA', (16 * max(map(len, rows)), 16 * len(rows)))
    for y, r in enumerate(rows):
        for x, m in enumerate(r):
            if m != '-':
                im.paste(metatile_image(sets[0], sets[1], int(m, 16)), (16 * x, 16 * y))
    return im


class Rect:
    """a piece of the prop's picture: x0, y0 (top left) to x1, y1; .flip() mirrors it, .turn() stands it on its side"""

    def __init__(self, x0, y0, x1, y1, uv=None):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.uv = uv or [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]   # top left, top right, bottom right, bottom left

    def flip(self):
        a, b, c, d = self.uv
        return Rect(self.x0, self.y0, self.x1, self.y1, [b, a, d, c])

    def turn(self):
        a, b, c, d = self.uv
        return Rect(self.x0, self.y0, self.x1, self.y1, [d, a, b, c])

    def at(self, s, t):
        """the place s across (0..1), t down (0..1)"""
        a, b, c, d = self.uv
        return tuple((a[k] * (1 - s) + b[k] * s) * (1 - t) + (d[k] * (1 - s) + c[k] * s) * t for k in (0, 1))

    def part(self, s0, t0, s1, t1):
        return Rect(0, 0, 0, 0, [self.at(s0, t0), self.at(s1, t0), self.at(s1, t1), self.at(s0, t1)])


class Prop:
    def __init__(self, name, w, h, ground=None):
        """w, h: the cells it stands on; ground: the floor metatile under it (None: given where it is placed)"""
        self.name, self.w, self.h, self.ground = name, w, h, ground
        self.pieces, self.faces, self.extras = [], [], {}
        self._size = (0, 0)
        self._colors = {}
        self._shelf = (0, 0, 0)   # x, y, height of the shelf being filled

    # --- the picture ---------------------------------------------------------------------------------------------
    def add(self, im):
        """put a piece of drawing into the prop's picture"""
        im = im.convert('RGBA')
        x, y, sh = self._shelf
        if x and x + im.width > 124:             # (some of the game's pages are only 128 wide, a clear pixel round each picture)
            x, y, sh = 0, y + sh, 0
        self.pieces.append((im, x, y))
        self._shelf = (x + im.width, y, max(sh, im.height))
        self._size = (max(self._size[0], x + im.width), max(self._size[1], y + im.height))
        return Rect(x, y, x + im.width, y + im.height)

    def color(self, c):
        """one flat colour, (r, g, b) or '#rrggbb'"""
        if isinstance(c, str):
            c = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        c = tuple(c[:3])
        if c not in self._colors:
            self._colors[c] = self.add(Image.new('RGBA', (2, 2), c + (255,)))
        r = self._colors[c]
        return Rect(0, 0, 0, 0, [(r.x0 + 1, r.y0 + 1)] * 4)

    def picture(self):
        w, h = 8, 8
        while w < self._size[0]:
            w *= 2
        while h < self._size[1]:
            h += 8
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        for p, x, y in self.pieces:
            im.paste(p, (x, y))
        return im

    # --- faces ---------------------------------------------------------------------------------------------------
    def quad(self, a, b, c, d, tex, shade=None):
        """corners seen from outside: top left, top right, bottom right, bottom left; tex a Rect (None: no face)"""
        if tex is None:
            return
        uv = tex.uv if isinstance(tex, Rect) else tex
        self.faces.append(([a, b, c, d], list(uv), shade))

    def tri(self, a, b, c, uv, shade=None):
        self.faces.append(([a, b, c], list(uv), shade))

    def box(self, x0, y0, z0, x1, y1, z1, front=None, top=None, left=None, right=None, back=None, bottom=None, shade=None):
        """a block from (x0, y0, z0) to (x1, y1, z1); front looks south, left west, right east; a side left out is open"""
        self.quad((x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1), front, shade)
        self.quad((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), top, shade)
        self.quad((x0, y1, z0), (x0, y1, z1), (x0, y0, z1), (x0, y0, z0), left, shade)
        self.quad((x1, y1, z1), (x1, y1, z0), (x1, y0, z0), (x1, y0, z1), right, shade)
        self.quad((x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0), back, shade)
        self.quad((x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0), bottom, shade)

    def face(self, im, x0, y0, z, holes=(), inside=None):
        """a front (looking south) at z, the picture `im` on it a pixel a pixel, its foot at height y0, its west end at x0. holes:
        (hx0, hy0, hx1, hy1, depth, back) in the picture's pixels, y down: an opening `depth` deep - back: the picture at its
        end (None: the picture's own piece there, set back) -, its sides in the colour `inside`"""
        w, h = im.size
        tex = self.add(im)
        xs = sorted({0, w} | {v for q in holes for v in (q[0], q[2])})
        ys = sorted({0, h} | {v for q in holes for v in (q[1], q[3])})
        for a, b in zip(ys, ys[1:]):
            run = None
            for c, d in list(zip(xs, xs[1:])) + [(w, w)]:
                solid = c < w and not any(q[0] <= c < q[2] and q[1] <= a < q[3] for q in holes)
                if solid and run is None:
                    run = c
                if not solid and run is not None:
                    self.quad((x0 + run, y0 + h - a, z), (x0 + c, y0 + h - a, z), (x0 + c, y0 + h - b, z), (x0 + run, y0 + h - b, z),
                              tex.part(run / w, a / h, c / w, b / h))
                    run = None
        for q in holes:
            l, t, r, b, deep = q[:5]
            back = q[5] if len(q) > 5 else None
            back = self.add(back) if isinstance(back, Image.Image) else back or tex.part(l / w, t / h, r / w, b / h)
            X0, X1, Y0, Y1, Z = x0 + l, x0 + r, y0 + h - b, y0 + h - t, z - deep
            self.quad((X0, Y1, Z), (X1, Y1, Z), (X1, Y0, Z), (X0, Y0, Z), back)
            if inside is not None:
                self.quad((X0, Y0, Z), (X1, Y0, Z), (X1, Y0, z), (X0, Y0, z), inside)          # its floor
                self.quad((X0, Y1, z), (X1, Y1, z), (X1, Y1, Z), (X0, Y1, Z), inside)          # its ceiling
                self.quad((X0, Y1, z), (X0, Y1, Z), (X0, Y0, Z), (X0, Y0, z), inside)          # its west side, looking east
                self.quad((X1, Y1, Z), (X1, Y1, z), (X1, Y0, z), (X1, Y0, Z), inside)

    def prism(self, poly, y0, y1, side, top=None, bottom=None):
        """a post: poly [(x, z), ...] clockwise seen from above (north-west first), side: a Rect for every edge or a list"""
        n = len(poly)
        for i in range(n):
            a, b = poly[(i + 1) % n], poly[i]
            t = side[i] if isinstance(side, (list, tuple)) else side
            self.quad((a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]), (a[0], y0, a[1]), t)
        for lid, y in ((top, y1), (bottom, y0)):
            if lid is None:
                continue
            xs, zs = [p[0] for p in poly], [p[1] for p in poly]
            f = lambda p: lid.at((p[0] - min(xs)) / (max(xs) - min(xs)), (p[1] - min(zs)) / (max(zs) - min(zs)))
            for i in range(1, n - 1):
                t = (poly[0], poly[i], poly[i + 1])
                t = t if y == y1 else t[::-1]
                self.tri(*[(p[0], y, p[1]) for p in t], uv=[f(p) for p in t])

    def lathe(self, cx, cz, rings, tex, seg=16, cap=None, depth=1.0, project=True, floor=None):
        """turned round an upright line through (cx, cz): rings [(radius, y, t), ...] from the top down, t how far down
        `tex` (0..1) that ring reads. project: tex is the drawing seen from the front, laid on from there (its columns
        where they are drawn; the back mirrors the front); else tex is wound once round. depth: flattened north-south.
        cap: a Rect laid on the top ring; floor: one on the bottom ring, seen from above (the inside of a bin)"""
        def pt(r, y, k):
            a = 2 * math.pi * k / seg
            return (cx + r * math.sin(a), y, cz + r * math.cos(a) * depth)
        big = max(r for r, _, _ in rings) or 1.0

        def uv(r, t, k):
            if project:
                return tex.at(min(max(0.5 + 0.5 * r / big * math.sin(2 * math.pi * k / seg), 0.004), 0.996), t)
            return tex.at(k / seg, t)
        for (r0, y0, t0), (r1, y1, t1) in zip(rings, rings[1:]):
            for k in range(seg):
                q = [pt(r0, y0, k), pt(r0, y0, k + 1), pt(r1, y1, k + 1), pt(r1, y1, k)]
                u = [uv(r0, t0, k), uv(r0, t0, k + 1), uv(r1, t1, k + 1), uv(r1, t1, k)]
                if r0 < 1e-6:
                    self.tri(q[0], q[2], q[3], [uv(r0, t0, k + .5), u[2], u[3]])
                elif r1 < 1e-6:
                    self.tri(q[0], q[1], q[2], [u[0], u[1], uv(r1, t1, k + .5)])
                else:
                    self.faces.append((q, u, None))
        for lid, (r, y, _) in ((cap, rings[0]), (floor, rings[-1])):
            if lid is None:
                continue
            for k in range(seg):
                p, q = pt(r, y, k), pt(r, y, k + 1)
                f = lambda v: lid.at(0.5 + 0.5 * (v[0] - cx) / r * 0.98, 0.5 + 0.5 * (v[2] - cz) / (r * depth) * 0.98)
                self.tri((cx, y, cz), q, p, [f((cx, y, cz)), f(q), f(p)])

    def cylinder(self, cx, cz, r, y0, y1, side, top=None, seg=16, depth=1.0, project=True):
        self.lathe(cx, cz, [(r, y1, 0.0), (r, y0, 1.0)], side, seg, top, depth, project)

    def tube(self, points, r, tex, seg=8, ends=None):
        """a bent pipe along points [(x, y, z), ...]"""
        rings = []
        up = (0.0, 1.0, 0.0)
        last = None                              # (carried along the pipe, so that it does not twist where it turns upright)
        for i, p in enumerate(points):
            a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
            d = [b[k] - a[k] for k in range(3)]
            n = math.sqrt(sum(v * v for v in d)) or 1.0
            d = [v / n for v in d]
            ref = last or (up if abs(d[1]) < 0.95 else (0.0, 0.0, -1.0))
            s = (d[1] * ref[2] - d[2] * ref[1], d[2] * ref[0] - d[0] * ref[2], d[0] * ref[1] - d[1] * ref[0])
            n = math.sqrt(sum(v * v for v in s)) or 1.0
            s = [v / n for v in s]
            t = (s[1] * d[2] - s[2] * d[1], s[2] * d[0] - s[0] * d[2], s[0] * d[1] - s[1] * d[0])
            last = t
            rings.append([tuple(p[k] + r * (math.cos(2 * math.pi * j / seg) * t[k] + math.sin(2 * math.pi * j / seg) * s[k])
                                for k in range(3)) for j in range(seg)])
        for i in range(len(rings) - 1):
            for j in range(seg):
                a, b = rings[i], rings[i + 1]
                t0, t1 = i / (len(rings) - 1), (i + 1) / (len(rings) - 1)
                self.quad(a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j],
                          [tex.at(j / seg, t0), tex.at((j + 1) / seg, t0), tex.at((j + 1) / seg, t1), tex.at(j / seg, t1)])
        for e, ring in ((0, rings[0]), (1, rings[-1])):
            if ends is not None:
                for j in range(1, seg - 1):
                    t = (ring[0], ring[j], ring[j + 1])
                    self.tri(*(t if e else t[::-1]), uv=[ends.at(.5, .5)] * 3)

    def moved(self, dx=0, dy=0, dz=0, turn=0, about=None, mirror=False):
        """the shapes added so far, moved, and turned `turn` quarters clockwise (seen from above) about (x, z)"""
        ax, az = about or (8 * self.w, 8 * self.h)
        for f in self.faces:
            vs = []
            for x, y, z in f[0]:
                if mirror:
                    x = 2 * ax - x
                for _ in range(turn % 4):
                    x, z = ax - (z - az), az + (x - ax)
                vs.append((x + dx, y + dy, z + dz))
            if mirror:
                vs.reverse()
                f[1].reverse()
            f[0][:] = vs
        return self

    # --- to Blender and to a .glb --------------------------------------------------------------------------------
    def to_blender(self, collection=None):
        import bpy
        im = self.picture()
        png = os.path.join(bpy.app.tempdir or '/tmp', self.name + '.png')
        im.save(png)
        img = bpy.data.images.load(png)
        img.name = self.name
        img.pack()
        mat = bpy.data.materials.new(self.name)
        mat.use_nodes = True
        nt = mat.node_tree
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image, tex.interpolation = img, 'Closest'
        bsdf = nt.nodes.get('Principled BSDF')
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        nt.links.new(tex.outputs['Alpha'], bsdf.inputs['Alpha'])
        bsdf.inputs['Roughness'].default_value = 1.0
        # Blender's axes: x east, y north, z up, a tile a unit
        vs, fs, uvs = [], [], []
        for face, uv, _ in self.faces:
            fs.append(list(range(len(vs), len(vs) + len(face))))
            vs += [(x / 16.0, -z / 16.0, y / 16.0) for x, y, z in face]
            uvs += [(u / im.width, 1.0 - v / im.height) for u, v in uv]
        # (seen from outside a face runs counter-clockwise in Blender; ours run clockwise)
        fs = [f[::-1] for f in fs]
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(vs, [], fs)
        layer = me.uv_layers.new(name='UVMap')
        for loop in me.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
        me.materials.append(mat)
        me.validate()
        ob = bpy.data.objects.new(self.name, me)
        ob['wj_cells'] = [self.w, self.h]
        for k, v in self.extras.items():
            ob['wj_' + k] = v
        (collection or bpy.context.scene.collection).objects.link(ob)
        return ob

    def save(self, folder=PROPS):
        import bpy
        ob = self.to_blender()
        for o in bpy.context.scene.objects:
            o.select_set(o is ob)
        bpy.context.view_layer.objects.active = ob
        out = os.path.join(folder, self.name + '.glb')
        bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_extras=True,
                                  export_yup=True, export_apply=True, export_normals=False, export_materials='EXPORT')
        print('%s: %d faces, picture %dx%d -> %s' % ((self.name, len(self.faces)) + self.picture().size
                                                     + (os.path.relpath(out, ROOT),)))
        return out
