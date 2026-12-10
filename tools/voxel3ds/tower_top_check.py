#!/usr/bin/env python3
"""Project ARIA K7: judge the Pokemon Tower's part drawn in Route 10.

usage: tower_top_check.py SCRIPTS_DIR [OUT.png]
SCRIPTS_DIR is Emerald 3DS's 3ds_port/scripts with k7_kanto.patch applied (see README.md). The tower stands whole
in Lavender (kanto_specs.lavender_tower); its texture holds Route 10's drawing (rows 0-128) over Lavender's. The
generator's --verify judges it on Lavender's drawing only (spec "drawing"): what of it is drawn above Lavender's
row 0 - its upper storeys, roof, dome, lantern and spire - is judged here: the model moved 128 south (so that
v = z - y + 128 is the texture's own row) against Route 10's drawing, inside kanto_specs.TOWER_TOP_EXACT (the grass
and rock round the tower are Route 10's). Prints wrong / missing / extra pixels: all must be 0.
"""
import contextlib, io, os, sys, types

S = os.path.abspath(sys.argv[1])
os.environ['KANTO_ONLY'] = '1'
os.environ['KANTO_INTERIORS'] = '0'
sys.path.insert(0, S)
os.chdir(S)
import gen_voxel_buildings as g, voxel_building as vb, kanto_specs as k  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    models = g.build_models('kanto_lavender_tower')
m = [x for x in models if x.name == 'kanto_lavender_tower'][0]
mesh = vb.Mesh()
for (tri, shade, tag) in m.mesh.tris:
    mesh.tri(*[(x, y, z + k.TOWER_DV, u, v) for (x, y, z, u, v) in tri], shade=shade, tag=tag)
judged = types.SimpleNamespace(art=m.art, mesh=mesh, name=m.name)
w, mi, ex = vb.ortho_check(judged, sys.argv[2] if len(sys.argv) > 2 else None, exact=k.TOWER_TOP_EXACT,
                           reference=m.art.crop((0, 0, 112, k.TOWER_DV)))
print("kanto_lavender_tower, Route 10's drawing: wrong=%d missing=%d extra=%d" % (w, mi, ex))
sys.exit(1 if w + mi + ex else 0)
