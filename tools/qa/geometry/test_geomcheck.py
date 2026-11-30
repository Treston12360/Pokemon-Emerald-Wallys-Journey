#!/usr/bin/env python3
"""Synthetic tests for geomcheck.py: small hand-made meshes in the game's dump format that prove each check fires
when it should and stays quiet on clean geometry.  Run:  python3 tools/qa/geometry/test_geomcheck.py"""
import json
import os
import shutil
import sys
import tempfile
import unittest
import warnings

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import geomcheck as gc  # noqa: E402

SLOT_U = (0.5 / 512, 15.5 / 512)        # inside atlas slot 0
SLOT_V = (1 - 15.5 / 256, 1 - 0.5 / 256)
SLOT2_U = (16.5 / 512, 31.5 / 512)      # slot 1 (a different picture)


def q(x):
    """Round to the game's 1/512 grid, as QuantisePos does."""
    return np.floor(np.asarray(x, np.float64) * 512 + 0.5) / 512


def quad(a, b, c, d, uv=None, shade=1.0):
    """Two triangles A B C / A C D like VoxelBuilder_Quad. a..d are (x,y,z)."""
    u0, u1 = (uv or SLOT_U)
    v0, v1 = SLOT_V
    tex = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    P = [a, b, c, d]
    out = []
    for i, j, k in ((0, 1, 2), (0, 2, 3)):
        for n in (i, j, k):
            out.append(list(q(P[n])) + list(tex[n]) + [shade])
    return out


def top(x0, z0, x1, z1, y, **kw):
    return quad((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), **kw)


def grid(W, H, y=0.0, step=1.0, x0=0.0, z0=0.0):
    tris = []
    nx, nz = int(round(W / step)), int(round(H / step))
    for i in range(nx):
        for j in range(nz):
            tris += top(x0 + i * step, z0 + j * step, x0 + (i + 1) * step, z0 + (j + 1) * step, y)
    return tris


def box(x0, z0, x1, z1, y0, y1):
    """A closed box (6 faces) welded at its corners."""
    t = []
    t += top(x0, z0, x1, z1, y1)
    t += top(x0, z0, x1, z1, y0)
    t += quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))   # south
    t += quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0))   # north
    t += quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0))   # west
    t += quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1))   # east
    return t


def wjson(obj, path):
    with open(path, 'w') as fh:
        json.dump(obj, fh)


class Fixture:
    """A temporary 'repo' (map_groups.json, map.json, layouts.json) and a dump directory."""

    def __init__(self, maps):
        """maps: list of (name, w, h, connections[(direction, other_name, offset)])"""
        self.root = tempfile.mkdtemp(prefix='geomtest_')
        self.repo = os.path.join(self.root, 'repo')
        self.dump = os.path.join(self.root, 'dump')
        os.makedirs(os.path.join(self.repo, 'data/maps'))
        os.makedirs(os.path.join(self.repo, 'data/layouts'))
        os.makedirs(self.dump)
        names = [m[0] for m in maps]
        wjson({'group_order': ['gMapGroup_Test'], 'gMapGroup_Test': names},
              os.path.join(self.repo, 'data/maps/map_groups.json'))
        lays = []
        for name, w, h, conns in maps:
            os.makedirs(os.path.join(self.repo, 'data/maps', name))
            wjson({'id': 'MAP_' + name.upper(), 'layout': 'LAYOUT_' + name.upper(),
                   'connections': [{'direction': d, 'map': 'MAP_' + o.upper(), 'offset': off}
                                   for d, o, off in conns] or None},
                  os.path.join(self.repo, 'data/maps', name, 'map.json'))
            lays.append({'id': 'LAYOUT_' + name.upper(), 'width': w, 'height': h})
        wjson({'layouts': lays}, os.path.join(self.repo, 'data/layouts/layouts.json'))
        self.key = {n: '0_%d' % i for i, n in enumerate(names)}

    def write(self, name, layer, tris, origin=(0, 0)):
        k = self.key[name]
        np.asarray(tris, '<f4').tofile(os.path.join(self.dump, '%s.%s' % (k, layer)))
        with open(os.path.join(self.dump, k + '.origin'), 'w') as f:
            f.write('%d %d\n' % origin)

    def run(self, **kw):
        return gc.run(self.dump, repo=self.repo, quiet=True, **kw)

    def close(self):
        shutil.rmtree(self.root)


def bad(res, check=None):
    """Findings that are not INFO (optionally of one check)."""
    return [f for f in res['findings'] if f['label'] != 'INFO' and (check is None or f['check'] == check)]


class T(unittest.TestCase):
    def setUp(self):
        self.fx = None

    def tearDown(self):
        if self.fx:
            self.fx.close()
            self.fx = None

    def one_map(self, tris, layer='0', W=10, H=10, extra=()):
        self.fx = Fixture([('Alpha', W, H, [])])
        self.fx.write('Alpha', layer, tris)
        for lay, t in extra:
            self.fx.write('Alpha', lay, t)
        return self.fx.run()

    # ------------------------------------------------------------------ quiet on clean geometry
    def test_clean_grid_is_quiet(self):
        res = self.one_map(grid(10, 10))
        self.assertEqual(bad(res), [], bad(res))

    def test_clean_grid_with_box_and_tree_card_is_quiet(self):
        t = grid(10, 10) + box(2, 2, 3, 3, 0, 1)
        card = quad((5, 0, 5), (6, 0, 5), (6, 2, 5), (5, 2, 5), uv=SLOT2_U)   # a flat tree card standing up
        res = self.one_map(t, extra=[('trees', card)])
        self.assertEqual(bad(res), [], bad(res))

    def test_wall_on_subdivided_ground_is_not_a_crack(self):
        # ground in half cells; a 1-wide wall standing on it: the wall's foot has a ground corner in its middle
        # but the ground goes on under and past it, so there is no hole
        t = grid(4, 4, step=0.5) + quad((1, 0, 2), (2, 0, 2), (2, 1, 2), (1, 1, 2), uv=SLOT2_U)
        res = self.one_map(t)
        self.assertEqual(bad(res, 't_junction') + bad(res, 'crack'), [])

    def test_decal_on_ground_is_not_a_crack(self):
        t = grid(4, 4) + top(1, 1, 2, 2, 0.02, uv=SLOT2_U)
        res = self.one_map(t)
        self.assertEqual(bad(res, 'crack') + bad(res, 't_junction'), [])
        # 0.02 apart: listed as near-coplanar, but INFO (the depth buffer separates it)
        near = [f for f in res['findings'] if f['check'] == 'coplanar']
        self.assertTrue(near and all(f['label'] == 'INFO' for f in near), near)

    # ------------------------------------------------------------------ check 1
    def test_nan_found(self):
        t = grid(3, 3)
        t[4][1] = float('nan')
        res = self.one_map(t)
        self.assertTrue(bad(res, 'bad_number'))
        self.assertEqual(bad(res, 'bad_number')[0]['label'], 'CONFIRMED')

    def test_far_vertex_found(self):
        t = grid(3, 3)
        t[4][0] = 300.0
        res = self.one_map(t)
        f = bad(res, 'out_of_bounds')
        self.assertTrue(f and f[0]['label'] == 'CONFIRMED' and f[0]['size'] > 200, f)

    def test_small_overhang_is_info(self):
        t = grid(3, 3) + top(3, 0, 4, 1, 0.0)    # one cell past the edge
        res = self.one_map(t, W=3, H=3)
        self.assertEqual(bad(res, 'out_of_bounds'), [])
        self.assertTrue([f for f in res['findings'] if f['check'] == 'out_of_bounds' and f['label'] == 'INFO'])

    def test_drawn_map_shift_is_not_out_of_bounds(self):
        # on a drawn map a point at height 5 is 5 rows further south (z = row + height)
        t = grid(3, 3) + top(0, 2 + 5, 1, 3 + 5, 5.0)
        res = self.one_map(t, W=3, H=3)
        self.assertEqual(bad(res, 'out_of_bounds'), [])

    # ------------------------------------------------------------------ check 2
    def test_degenerate_and_needles(self):
        t = grid(3, 3)
        t += [[1, 0, 1, 0, 0, 1], [1, 0, 1, 0, 0, 1], [2, 0, 1, 0, 0, 1]]           # repeated corner
        t += [[0, 1, 0, 0, 0, 1], [1, 1, 0, 0, 0, 1], [2, 1, 0, 0, 0, 1]]           # all on a line
        t += [[0, 2, 5, 0, 0, 1], [3, 2, 5, 0, 0, 1], [3, 2 + 1 / 512, 5, 0, 0, 1]]  # free-standing needle
        res = self.one_map(t)
        deg = [f for f in res['findings'] if f['check'] == 'degenerate']
        self.assertEqual(len(deg), 2)
        self.assertTrue(all(f['label'] == 'INFO' for f in deg))
        sl = bad(res, 'sliver')
        self.assertEqual(len(sl), 1)
        self.assertEqual(sl[0]['label'], 'SUSPECTED')

    def test_needle_inside_closed_surface_is_info(self):
        # a strip split by a needle: corners welded, all edges shared -> harmless
        y = 0.0
        a, b, c, d = (0, y, 0), (2, y, 0), (2, y, 1), (0, y, 1)
        m = (1, y, 1 / 512)  # almost on the north edge
        t = []
        for P in ((a, m, d), (m, c, d), (m, b, c), (a, b, m)):
            t += [list(q(p)) + [0.01, 0.99, 1] for p in P]
        # the last one (a,b,m) is the needle; its long edge a-b is open (map edge) -> that is a free edge
        res = self.one_map(t, W=2, H=1)
        sl = [f for f in res['findings'] if f['check'] == 'sliver']
        self.assertEqual(len(sl), 1)

    # ------------------------------------------------------------------ checks 3 / 4
    def test_crack_found_with_gap(self):
        t = grid(2, 2) + grid(2, 2, x0=2.01)
        res = self.one_map(t)
        cr = bad(res, 'crack')
        self.assertTrue(cr, res['findings'][:5])
        self.assertTrue(all(f['label'] == 'CONFIRMED' for f in cr))
        self.assertAlmostEqual(max(f['gap'] for f in cr), q(2.01) - 2, places=4)
        self.assertTrue(all(abs(f['x'] - 2.005) < 0.01 for f in cr))

    def test_crack_at_cliff_corner(self):
        # upper ground ends at z=2 at height 1; the cliff face below starts 0.02 lower than the ground edge
        t = top(0, 0, 2, 2, 1.0) + quad((0, 0, 2), (2, 0, 2), (2, 0.98, 2), (0, 0.98, 2), uv=SLOT2_U)
        res = self.one_map(t)
        self.assertTrue(bad(res, 'crack'))

    def test_wall_poking_above_ground_is_not_a_crack(self):
        t = top(0, 0, 2, 2, 1.0) + quad((0, 0, 2), (2, 0, 2), (2, 1.02, 2), (0, 1.02, 2), uv=SLOT2_U)
        res = self.one_map(t)
        self.assertEqual(bad(res, 'crack'), [])

    def test_overlapping_edges_are_not_a_crack(self):
        t = top(0, 0, 2.01, 2, 0.0) + top(2, 0, 4, 2, 0.0)    # first quad reaches 0.01 over the second
        res = self.one_map(t)
        self.assertEqual(bad(res, 'crack'), [])
        self.assertTrue(bad(res, 'coplanar'))     # but they overlap in one plane -> z-fight check sees it

    def test_t_junction_found(self):
        t = top(0, 0, 1, 2, 0.0) + top(1, 0, 2, 1, 0.0) + top(1, 1, 2, 2, 0.0)
        res = self.one_map(t)
        tj = bad(res, 't_junction')
        self.assertEqual(len(tj), 1, tj)
        self.assertEqual(tj[0]['label'], 'CONFIRMED')
        self.assertAlmostEqual(tj[0]['x'], 1.0, places=3)
        self.assertEqual(bad(res, 'crack'), [])

    def test_vertical_t_junction(self):
        # two wall panels one above the other next to one tall panel
        t = quad((0, 0, 0), (1, 0, 0), (1, 2, 0), (0, 2, 0))
        t += quad((1, 0, 0), (2, 0, 0), (2, 1, 0), (1, 1, 0)) + quad((1, 1, 0), (2, 1, 0), (2, 2, 0), (1, 2, 0))
        res = self.one_map(t)
        self.assertEqual(len(bad(res, 't_junction')), 1)

    # ------------------------------------------------------------------ check 5
    def test_coplanar_overlap_different_picture(self):
        t = grid(4, 4) + top(1.5, 1.5, 2.5, 2.5, 0.0, uv=SLOT2_U)
        res = self.one_map(t)
        cp = bad(res, 'coplanar')
        self.assertTrue(cp and all(f['label'] == 'CONFIRMED' for f in cp), cp)
        self.assertTrue(any(abs(f['x'] - 2) < 0.6 and abs(f['z'] - 2) < 0.6 for f in cp))

    def test_coplanar_vertical_overlap(self):
        t = quad((0, 0, 3), (2, 0, 3), (2, 2, 3), (0, 2, 3)) + \
            quad((1, 1, 3), (3, 1, 3), (3, 3, 3), (1, 3, 3), uv=SLOT2_U)
        res = self.one_map(t)
        self.assertTrue(bad(res, 'coplanar'))

    def test_coplanar_overlap_across_pages(self):
        res = self.one_map(grid(4, 4), extra=[('1', top(0, 0, 1, 1, 0.0))])
        cp = bad(res, 'coplanar')
        self.assertTrue(cp)
        self.assertIn('page', cp[0]['partner_layer'])

    def test_identical_duplicate_is_info(self):
        t = grid(2, 2) + top(0, 0, 1, 1, 0.0)
        res = self.one_map(t)
        self.assertEqual(bad(res, 'coplanar'), [])
        self.assertTrue([f for f in res['findings'] if f['check'] == 'coplanar' and f['label'] == 'INFO'])

    def test_near_coplanar_slope_suspected(self):
        # a steep slope (normal ~ (5,1,0)) and a copy one grid step higher: 1/512/sqrt(26) apart = 0.00038 tiles
        def slope(dy, uv=None):
            return quad((0, 0 + dy, 0), (0.2, -1 + dy, 0), (0.2, -1 + dy, 2), (0, 0 + dy, 2), uv=uv)
        t = slope(0) + slope(1 / 512, uv=SLOT2_U)
        res = self.one_map(t)
        cp = bad(res, 'coplanar')
        self.assertTrue(cp and cp[0]['label'] == 'SUSPECTED', res['findings'])
        self.assertLess(cp[0]['separation'], 0.001)

    # ------------------------------------------------------------------ check 6
    def two_maps(self, a_tris, b_tris, origins=((0, 0), (4, 0))):
        self.fx = Fixture([('Alpha', 4, 4, [('right', 'Beta', 0)]), ('Beta', 4, 4, [('left', 'Alpha', 0)])])
        self.fx.write('Alpha', '0', a_tris, origins[0])
        self.fx.write('Beta', '0', b_tris, origins[1])
        return self.fx.run()

    def test_clean_seam_is_quiet(self):
        res = self.two_maps(grid(4, 4), grid(4, 4))
        self.assertEqual(bad(res), [], bad(res))
        self.assertEqual(len(res['seams']), 1)
        self.assertEqual(res['seams'][0]['open_edges_on_border'], [0, 0])

    def test_seam_crack_found(self):
        res = self.two_maps(grid(4, 4), grid(4 - 0.0078125, 4, x0=0.0078125, step=1.0 - 0.0078125 / 4))
        sc = bad(res, 'seam_crack')
        self.assertTrue(sc, res['findings'][:3])
        self.assertAlmostEqual(sc[0]['gap'], 0.0078125, places=5)
        self.assertEqual(sc[0]['map'], '0_0')
        self.assertEqual(sc[0]['partner_map'], '0_1')

    def test_seam_step_found(self):
        res = self.two_maps(grid(4, 4), grid(4, 4, y=0.5))
        st = bad(res, 'seam_step')
        self.assertTrue(st)
        self.assertEqual(res['seams'][0]['steps_open'], 8)     # 4 edges each side
        self.assertAlmostEqual(res['seams'][0]['max_step'], 0.5)

    def test_seam_t_junction_found(self):
        res = self.two_maps(grid(4, 4), grid(4, 4, step=0.5))
        self.assertTrue(bad(res, 'seam_t_junction'))

    def test_seam_overlap_found(self):
        # Beta's ground reaches one cell back over Alpha's
        res = self.two_maps(grid(4, 4), grid(5, 4, x0=-1))
        self.assertTrue(bad(res, 'seam_coplanar'))

    def test_origin_mismatch_reported(self):
        res = self.two_maps(grid(4, 4), grid(4, 4), origins=((0, 0), (7, 0)))
        self.assertTrue([f for f in res['findings'] if f['check'] == 'origin'])
        # seams still checked at the connection's place: clean
        self.assertEqual(bad(res, 'seam_crack') + bad(res, 'seam_step'), [])

    def test_unconnected_maps_not_paired(self):
        # an indoor room at origin 0,0 must not be compared with an outdoor map also at 0,0
        self.fx = Fixture([('Alpha', 4, 4, []), ('Room', 4, 4, [])])
        self.fx.write('Alpha', '0', grid(4, 4))
        self.fx.write('Room', '0', grid(4, 4, y=0.0) + [])
        res = self.fx.run()
        self.assertEqual(bad(res), [])

    def test_seam_step_closed_by_wall_is_quiet(self):
        # Beta is half a tile higher but stands a wall on its west edge, past both levels (not joined to either)
        wall = quad((0, -0.1, 0), (0, -0.1, 4), (0, 0.6, 4), (0, 0.6, 0), uv=SLOT2_U)
        res = self.two_maps(grid(4, 4), grid(4, 4, y=0.5) + wall)
        self.assertEqual(bad(res, 'seam_step'), [])
        self.assertEqual(res['seams'][0]['steps_open'], 0)
        self.assertGreaterEqual(res['seams'][0]['steps_closed_by_wall'], 8)

    # ------------------------------------------------------------------ visibility
    def test_crack_under_roof_is_hidden(self):
        # a crack in the floor with a big roof 2 tiles above that covers every camera angle
        t = grid(2, 2) + grid(2, 2, x0=2.01) + top(-20, -20, 24, 24, 2.0, uv=SLOT2_U)
        res = self.one_map(t, W=4, H=4)
        cr = bad(res, 'crack')
        self.assertTrue(cr)
        self.assertTrue(all(f['visible'] == 0 for f in cr), [f['visible'] for f in cr])

    def test_crack_in_open_shows_sky_or_backing(self):
        res = self.one_map(grid(2, 2) + grid(2, 2, x0=2.01))
        cr = bad(res, 'crack')
        self.assertTrue(all(f['visible'] == 1 and f['behind'] is None for f in cr))
        # now a floor 0.2 below: the gap shows that floor
        self.tearDown()
        res = self.one_map(grid(2, 2) + grid(2, 2, x0=2.01) + top(0, 0, 4, 4, -0.2, uv=SLOT2_U))
        cr = bad(res, 'crack')
        self.assertTrue(cr and all(f['behind'] and f['behind']['distance'] < 0.5 for f in cr))

    def test_tree_ground_joins_terrain(self):
        # half the ground laid by the tree pass (as voxel_tree.c does for tree cells): no open edges between
        t = grid(2, 4)
        tg = grid(2, 4, x0=2)
        card = quad((2.0, 0, 1.0), (3.0, 0, 1.0), (3.0, 0.766, 1.643), (2.0, 0.766, 1.643), uv=SLOT2_U)
        res = self.one_map(t, W=4, H=4, extra=[('trees', tg + card)])
        self.assertEqual(bad(res), [], bad(res))
        self.assertEqual(res['per_map']['0_0']['open_edges'], 16)    # only the outer border (4 x 4 unit edges)

    def test_fill_poking_out_found(self):
        # a terrace cell at height 1 with its run-on fill 1/8 under it, padded 2/16 south over a LOWER floor:
        # the pad shows above that floor
        t = top(0, 0, 3, 1, 1.0) + top(0, 1, 3, 3, 0.5)
        t += quad((0, 0.5, 1), (3, 0.5, 1), (3, 1.0, 1), (0, 1.0, 1))        # the terrace's face
        fill = top(0.875, -0.125, 2.125, 1.125, 0.875, uv=SLOT2_U)          # 1.25 x 1.25: padded all round
        res = self.one_map(t + fill, W=3, H=3)
        fp = bad(res, 'fill_poke')
        self.assertTrue(fp, [f['check'] for f in bad(res)])
        self.assertTrue(all(1.0 <= f['z'] <= 1.125 for f in fp), [(f['x'], f['z']) for f in fp])

    def test_fill_under_higher_ground_is_quiet(self):
        t = top(0, 0, 3, 3, 1.0) + top(0.875, 0.875, 2.125, 2.125, 0.875, uv=SLOT2_U)
        res = self.one_map(t, W=3, H=3)
        self.assertEqual(bad(res, 'fill_poke'), [])

    # ------------------------------------------------------------------ check 7
    def test_uv_out_of_range(self):
        t = grid(2, 2) + top(0, 0, 1, 1, 0.5, uv=(0.99, 1.2))
        res = self.one_map(t)
        self.assertTrue(bad(res, 'uv_range'))

    # ------------------------------------------------------------------ shotpos.py
    def test_shotpos_projection(self):
        import contextlib
        import io
        import struct
        import shotpos
        d = tempfile.mkdtemp(prefix='geomshot_')
        try:
            M = [0.0] * 16
            M[0 * 4 + 0] = 0.1      # clip x = world x / 10 (column-major, as the game writes it)
            M[2 * 4 + 1] = 0.1      # clip y = world z / 10
            M[3 * 4 + 3] = 1.0
            with open(os.path.join(d, 's.mvp'), 'wb') as fh:
                fh.write(struct.pack('<20f', *(M + [0, 0, 200, 200])))
            with open(os.path.join(d, 's.origins'), 'w') as fh:
                fh.write('0 5 2 1\n')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                shotpos.main(['--point', '0_5', '3', '0', '4', os.path.join(d, 's')])
            # world (5, 0, 5) -> clip (0.5, 0.5) -> pixel x 150, y (1-0.5)/2*200 = 50, flipped as pick.py: 150
            self.assertIn('pixel 150, 150', out.getvalue())
        finally:
            shutil.rmtree(d)

    # ------------------------------------------------------------------ plumbing
    def test_map_filter_and_report(self):
        res = self.two_maps(grid(4, 4), grid(4, 4, x0=0.01))
        out = os.path.join(self.fx.root, 'r.md')
        gc.write_report(res, out)
        with open(out) as fh:
            txt = fh.read()
        self.assertIn('Map seams', txt)
        res2 = gc.run(self.fx.dump, keys=['0_1'], repo=self.fx.repo, quiet=True)
        self.assertEqual(res2['maps_checked'], ['0_1'])
        self.assertTrue(bad(res2, 'seam_crack'))     # neighbour loaded for the seam
        js = os.path.join(self.fx.root, 'r.json')
        gc.main([self.fx.dump, '--repo', self.fx.repo, '--json', js, '--quiet'])
        with open(js) as fh:
            self.assertTrue(json.load(fh)['findings'])

    def test_truncated_file_noted(self):
        self.fx = Fixture([('Alpha', 4, 4, [])])
        self.fx.write('Alpha', '0', grid(2, 2))
        with open(os.path.join(self.fx.dump, '0_0.0'), 'ab') as f:
            f.write(b'\0' * 8)
        res = self.fx.run()
        self.assertTrue(any('whole number' in n for n in res['notes']))


if __name__ == '__main__':
    warnings.simplefilter('ignore', ResourceWarning)
    unittest.main(verbosity=1)
