#!/usr/bin/env python3
"""Project ARIA K7: judge the part of Route 23's stair walls drawn in Indigo Plateau.

usage: stairs_seam_check.py SCRIPTS_DIR [OUT.png]
SCRIPTS_DIR is Emerald 3DS's 3ds_port/scripts with k7_kanto.patch applied (see README.md). Indigo Plateau's stairs
cross the seam into Route 23: kanto_specs.indigo_stairs stands Indigo's part, kanto_specs.indigo_stairs_end Route
23's - its walls' tops reach back over the seam, their first STAIR_WALL_H (11) pixels drawn in Indigo's last 11
rows, so its texture holds those rows of Indigo's drawing over Route 23's. The generator's --verify judges each part
on its own map's drawing (Indigo's part leaves out those rows of its walls, spec "exact"); this judges what Route
23's part draws over the seam: the model moved 11 south (so that v = z - y + 11 is the texture's own row) against
the texture's first rows (Indigo's), over the walls' columns. Prints wrong / missing / extra pixels: all must be 0.
"""
import contextlib, io, os, sys, types

S = os.path.abspath(sys.argv[1])
os.environ['KANTO_ONLY'] = '1'
os.environ['KANTO_INTERIORS'] = '0'
sys.path.insert(0, S)
os.chdir(S)
import gen_voxel_buildings as g, voxel_building as vb, kanto_specs as k  # noqa: E402

with contextlib.redirect_stdout(io.StringIO()):
    models = g.build_models('kanto_indigo_stairs_end')
m = [x for x in models if x.name == 'kanto_indigo_stairs_end'][0]
T = k.STAIR_WALL_H
mesh = vb.Mesh()
for (tri, shade, tag) in m.mesh.tris:
    mesh.tri(*[(x, y, z + T, u, v) for (x, y, z, u, v) in tri], shade=shade, tag=tag)
judged = types.SimpleNamespace(art=m.art, mesh=mesh, name=m.name)
W = m.art.size[0]
H = m.art.size[1] // 2 - T
w, mi, ex = vb.ortho_check(judged, sys.argv[2] if len(sys.argv) > 2 else None,
                           exact=[(a, 0, b, T) for (a, b) in k.STAIR_WALLS],
                           reference=m.art.crop((0, 0, W, T + H)))
print("kanto_indigo_stairs_end, Indigo's drawing over the seam: wrong=%d missing=%d extra=%d" % (w, mi, ex))
sys.exit(1 if w + mi + ex else 0)
