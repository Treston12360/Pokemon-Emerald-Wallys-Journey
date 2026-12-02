#!/usr/bin/env python3
"""qabatch.py - Project QA: geometry check of one finished game batch, and the summary over all batches.

usage: qabatch.py batch NN [--res /home/claude/qa/res1080] [--plan /home/claude/qa/plan] [--out /home/claude/qa/geom]
       qabatch.py summary [--out ...]
       qabatch.py loop [--first NN ...]      poll for finished batches and do each once (then the summary)

For batch NN (RES/batchNN with its file 'finished'):
  1. unpacks RES/batchNN/dump.tar.xz to a temporary folder (deleted afterwards);
  2. runs geomcheck on the batch's home maps (the maps PLAN/batchNN.txt warps to), their dumped neighbours loaded
     for the seams;
  3. explains every gap-test hole (RES/batchNN/gaps.json) from the mesh with holecheck.py (each picture's own
     camera, map origins and belt);
  4. cuts full-resolution close-ups (crops/) of the holes and of the top findings, from the batch's pictures where
     the spot is in view and not covered (tested against the mesh drawn on that picture's frame);
  5. writes OUT/batchNN.json ({"findings": [...], "counts": {...}, "holes": [...]}) and OUT/batchNN.md.
"""
import argparse
import json
import math
import os
import shutil
import sys
import tarfile
import tempfile
import time
import traceback

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import geomcheck  # noqa: E402
import holecheck  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
PER_MAP = 60
SUSP_EXTRA = 40
TJ_MAX = 10


def log(*a):
    print(time.strftime('%H:%M:%S'), *a, file=sys.stderr, flush=True)


def home_maps(plan, nn):
    keys = []
    with open(os.path.join(plan, 'batch%02d.txt' % nn)) as fh:
        for line in fh:
            p = line.split()
            if len(p) >= 3 and p[0] == 'warp':
                k = '%s_%s' % (p[1], p[2])
                if k not in keys:
                    keys.append(k)
    return keys


def unpack(tarpath, dest):
    with tarfile.open(tarpath) as t:
        try:
            t.extractall(dest, filter='data')
        except TypeError:
            t.extractall(dest)
    d = os.path.join(dest, 'dump')
    return d if os.path.isdir(d) else dest


def fmt_pos(f):
    return '%.2f, %.2f (height %.2f)' % (f['x'], f['z'], f['y'])


def plain_text(f, members):
    t = f['text']
    row = f['z'] - f['y']
    t = ('Map tile about %d, %d (x, row; drawn at x %.2f, z %.2f, height %.2f). ' %
         (math.floor(f['x']), math.floor(row), f['x'], f['z'], f['y'])) + t
    if len(members) > 1:
        xs = [m['x'] for m in members]
        zs = [m['z'] for m in members]
        t += (' %d findings of this kind in a group here (x %.1f-%.1f, z %.1f-%.1f); this is the most visible one.'
              % (len(members), min(xs), max(xs), min(zs), max(zs)))
    return t


def select_findings(F, home):
    """cluster, keep visible ones (and the SUSPECTED fill_poke / seam ones), cap per map"""
    out, unrated = [], []
    groups = geomcheck.cluster_findings([f for f in F if f['map'] in home or f.get('partner_map') in home])
    per = {}
    for best, members in groups:
        k = best['map'] if best['map'] in home else best.get('partner_map')
        per.setdefault(k, []).append((best, members))
    vis_counts = {}
    for k, gl in per.items():
        vc = vis_counts.setdefault(k, {'CONFIRMED': 0, 'SUSPECTED': 0, 'T_JUNCTION': 0})
        for best, members in gl:
            v = max((m.get('visible') or 0) for m in members)
            if v > 0 and best['label'] in ('CONFIRMED', 'SUSPECTED'):
                vc['T_JUNCTION' if 't_junction' in best['check'] else best['label']] += 1
        gl.sort(key=lambda bm: -bm[0]['score'])
        vis, extra, tj = [], [], 0
        for best, members in gl:
            v = best.get('visible')
            susp = best['label'] == 'SUSPECTED' and (best['check'] == 'fill_poke' or best['check'].startswith('seam'))
            if v is None and not susp:
                if best['label'] != 'INFO' and len(unrated) < 200:
                    unrated.append(slim(best, members, k))
                continue
            if v is not None and v > 0 and len(vis) < PER_MAP:
                if 't_junction' in best['check']:
                    if tj >= TJ_MAX:
                        continue
                    tj += 1
                vis.append(slim(best, members, k))
            elif susp and len(extra) < SUSP_EXTRA:
                extra.append(slim(best, members, k))
        out.extend(vis + extra)
    out.sort(key=lambda f: -f['score'])
    return out, unrated, vis_counts


def slim(f, members, home_key):
    d = dict(map=f['map'], map_name=f['map_name'], check=f['check'], label=f['label'], layer=f['layer'],
             x=f['x'], y=f['y'], z=f['z'], pos=fmt_pos(f), size=round(float(f['size']), 4),
             size_text=f.get('size_text', ''), score=f['score'],
             visible=f.get('visible', 0.0) if f.get('visible') is not None else 0.0,
             text=plain_text(f, members), tri=f.get('tri', -1), group_count=len(members))
    for k in ('partner_map', 'partner_layer', 'partner_tri', 'behind', 'separation'):
        if k in f:
            d[k] = f[k]
    if f.get('visible') is None:
        d['visible_tested'] = False
    return d


# ------------------------------------------------------------------------------------------------ holes
class Frames:
    """cache: one scene/raster per picture"""

    def __init__(self, dump, shots, alpha):
        self.dump, self.shots, self.alpha, self.cache = dump, shots, alpha, {}

    def get(self, name):
        if name not in self.cache:
            fr = holecheck.load_frame(self.shots, name)
            if fr['pic'] is None:
                self.cache[name] = None
            else:
                from PIL import Image
                with Image.open(fr['pic']) as im:
                    SW, SH = im.size
                sc = holecheck.Scene(self.dump, fr)
                self.cache = {name: (fr, sc, holecheck.Raster(sc, fr, SW, SH, self.alpha))}   # keep one (memory)
        return self.cache[name]


def shot_home(name, home, presets_by_name):
    base = name.rsplit('_', 1)[0]
    return presets_by_name.get(base) or (home[0] if home else None)


def kind_of(d):
    return 'belt' if d['map'] == 'belt' else d['map']


def hole_text(h, fr):
    """plain explanation of one analysed hole"""
    if h['verdict'] == 'covered':
        c = h['covering'][0] if h['covering'] else None
        return ('The mesh dump covers this spot, even at 64 samples a pixel (%s, %s): the hole is not in the dumped '
                'map/belt ground. Not verified: it may be a far-background tree (belt trees are not dumped), an '
                'object, the far haze, or the picture and the dump are from different moments.'
                % (c['kind'], c['where']) if c else 'The mesh covers this spot.')
    parts = []
    if h.get('fine_sampling'):
        parts.append('At 4 samples a pixel the mesh covers this spot, but at 64 samples a pixel %d of them are empty: '
                     'a sub-pixel opening (thinner than a pixel), so it shows as single pixels that come and go.'
                     % h['empty_samples'])
    else:
        parts.append('Nothing is drawn here in the mesh either: %d of the %d pixels in the box are empty (sky/clear '
                     'colour), as the gap test found.' % (h['empty_pixels'], h['box_pixels']))
    b = h['border']
    if b:
        parts.append('It is bordered by ' + '; '.join(
            '%s (%s, cells %s, height %s)' % (s['source'], s['kind'], ' '.join(s['cells'][:5]),
                                               '/'.join('%g' % v for v in s['heights'][:4])) for s in b[:3]) + '.')
    g = h.get('gap')
    if g:
        A, B = g['a'], g['b']
        rel = {frozenset(['belt']): 'inside the belt (far ground ring) itself, between two of its pieces',
               }.get(frozenset([kind_of(A), kind_of(B)]))
        if rel is None:
            if 'belt' in (kind_of(A), kind_of(B)):
                m = A if B['map'] == 'belt' else B
                rel = 'between map %s\'s edge and the belt (far ground ring past the maps\' edges)' % m['map']
            elif A['map'] != B['map']:
                rel = 'between maps %s and %s (a seam)' % (A['map'], B['map'])
            else:
                rel = 'inside map %s, between its %s and its %s' % (A['map'], A['kind'], B['kind'])
        if g['width'] > 0.0005:
            wtxt = ('Their nearest open edges are %.3f tiles apart (%.0f/512 tile; height difference %.3f), at %s and '
                    '%s (home-map cells x, height, z)' % (g['width'], g['width_512'], g['dy'], g['a_point_home'],
                                                          g['b_point_home']))
        else:
            wtxt = ('Their open edges touch at one corner (%s, home-map cells x, height, z) and open out from it: a '
                    'wedge-shaped opening' % (g['a_point_home'],))
        wtxt += ('; across the line of sight through the hole the opening is %.3f tiles (%.1f texture pixels)'
                 % (g['across_line_of_sight'], g['across_line_of_sight'] * 16))
        parts.append('The gap is %s: %s (%s, triangle %d) and %s (%s, triangle %d). %s.'
                     % (rel, A['where'], A['kind'], A['tri'], B['where'], B['kind'], B['tri'], wtxt))
        if not (g['a_open'] and g['b_open']):
            parts.append('(One side has no open edge near the hole: its triangle edge is shared, so the opening is '
                         'between surfaces that cross rather than edges that fail to meet.)')
    return ' '.join(parts)


BIG_EDGE = 20000     # edge areas this big (px) are the space beyond the map/room: listed, not analysed
HOLES_NEED_V3 = set()     # batches whose holes are only explained from gap test version 3 on (--holes-need-v3)


def analyse_holes(B, dump, home, presets_by_name, out_crops, nn, alpha):
    gp = os.path.join(B, 'gaps.json')
    if not os.path.exists(gp):
        return [], ['no gaps.json']
    gaps = json.load(open(gp))
    if nn in HOLES_NEED_V3:
        vers = [v.get('version', 0) for v in gaps.values() if isinstance(v, dict)]
        if not vers or min(vers) < 3:
            return [], ['hole explanations skipped: gaps.json is from the old gap test (version %s), which had '
                        'false alarms in caves; waiting for the re-run' % (min(vers) if vers else '?')]
    shots = os.path.join(B, 'shots')
    frames = Frames(dump, shots, alpha)
    res, notes = [], []
    for name, v in gaps.items():
        boxes = [('hole', h) for h in v.get('holes', [])] + [('edge_area', e) for e in v.get('edge_areas', [])]
        if not boxes:
            continue
        if not os.path.exists(os.path.join(shots, name + '.mvp')):
            notes.append('%s: no camera matrix saved' % name)
            continue
        try:
            got = frames.get(name)
        except Exception as e:      # noqa: BLE001
            notes.append('%s: frame not loaded (%s)' % (name, e))
            continue
        if got is None:
            notes.append('%s: no picture' % name)
            continue
        fr, sc, R = got
        hk = shot_home(name, home, presets_by_name)
        for kind, h in boxes:
            px, x0, y0, x1, y1 = h[:5]
            if kind == 'edge_area' and px >= BIG_EDGE:
                res.append(dict(shot=name, kind=kind, box=[x0, y0, x1, y1], gap_px=px, home=hk, skipped=True,
                                samples=[dict(verdict='skipped')],
                                text='Large area reaching the picture\'s edge (%d px): the empty space beyond the '
                                     'map or room, seen past its edge. Not analysed (far too big to be a gap; in '
                                     'caves and rooms nothing is built outside the walls).' % px))
                continue
            subs = []
            if kind == 'edge_area' or (x1 - x0 + 1) * (y1 - y0 + 1) > 4000:
                # big area: test a sparse grid of single pixels against the mesh (rendering the whole area is far
                # too slow for screen-sized areas), then analyse 3 empty points along it
                area = (x1 - x0 + 1) * (y1 - y0 + 1)
                step = max(4, int(math.sqrt(area / 400.0)))
                ys_l, xs_l = [], []
                for py in range(y0 + step // 2, y1 + 1, step):
                    for px_ in range(x0 + step // 2, x1 + 1, step):
                        rr = R.render(px_, py, px_, py)
                        if (~np.isfinite(rr['depth'])).mean() >= 0.5:
                            ys_l.append(py - y0)
                            xs_l.append(px_ - x0)
                ys, xs = np.array(ys_l, int), np.array(xs_l, int)
                info = dict(mesh_empty_pixels=int(len(ys) * step * step), grid_step=step)
                if len(ys):
                    order = np.argsort(ys)
                    for q in (0.15, 0.5, 0.85):
                        i = order[int(q * (len(order) - 1))]
                        cx, cy = x0 + xs[i], y0 + ys[i]
                        subs.append((max(0, cx - 6), max(0, cy - 3), min(R.SW - 1, cx + 6), min(R.SH - 1, cy + 3)))
                else:
                    subs.append((max(0, (x0 + x1) // 2 - 6), max(0, (y0 + y1) // 2 - 3),
                                 min(R.SW - 1, (x0 + x1) // 2 + 6), min(R.SH - 1, (y0 + y1) // 2 + 3)))
            else:
                info = {}
                subs.append((x0, y0, x1, y1))
            parts = []
            for sb in subs:
                try:
                    a = holecheck.analyse_hole(R, sc, sb, hk)
                except Exception as e:     # noqa: BLE001
                    a = dict(verdict='error', error=repr(e), box=list(sb))
                parts.append(a)
            if all(a.get('verdict') == 'covered' for a in parts) and (x1 - x0 + 1) * (y1 - y0 + 1) <= 400:
                # nothing empty at 2x2 samples a pixel: look for a sub-pixel opening at 8x8 (a thin crack or a
                # T-junction 'sparkle' covers part of a pixel only)
                keep = R.sub
                R.sub = 8
                try:
                    fine = holecheck.analyse_hole(R, sc, subs[0], hk, pad=3)
                    fine['fine_sampling'] = True
                    parts.append(fine)
                except Exception as e:     # noqa: BLE001
                    notes.append('%s fine sampling failed: %r' % (name, e))
                finally:
                    R.sub = keep
            best = parts[0]
            for a in parts:
                if a.get('verdict') == 'empty' and best.get('verdict') != 'empty':
                    best = a
            item = dict(shot=name, kind=kind, box=[x0, y0, x1, y1], gap_px=px, home=hk, samples=parts, **info)
            if best.get('verdict') in ('empty', 'covered'):
                item['text'] = hole_text(best, fr)
                if len(parts) > 1:
                    ws = ['%.3f (opening %.3f) at %s' % (p['gap']['width'], p['gap']['across_line_of_sight'],
                                                         p['gap']['a_point_home']) for p in parts if p.get('gap')]
                    if ws:
                        item['text'] += (' Checked at %d points along the area: nearest edges %s tiles.' %
                                         (len(parts), '; '.join(ws)))
            else:
                item['text'] = 'Could not analyse: %s' % best.get('error')
            # crop from the picture (full resolution, marked box)
            try:
                item['crop'] = crop_box(fr['pic'], (x0, y0, x1, y1), out_crops,
                                        'b%02d_%s_%s_%d_%d' % (nn, name, kind, x0, y0))
            except Exception as e:     # noqa: BLE001
                notes.append('crop failed %s: %s' % (name, e))
            res.append(item)
    return res, notes


def crop_box(pic, box, outdir, stem, pad=60):
    from PIL import Image, ImageDraw
    os.makedirs(outdir, exist_ok=True)
    with Image.open(pic) as im:
        im = im.convert('RGB')
        W, H = im.size
        x0, y0, x1, y1 = box
        cx0, cy0 = max(0, x0 - pad), max(0, y0 - pad)
        cx1, cy1 = min(W, x1 + pad + 1), min(H, y1 + pad + 1)
        if cx1 - cx0 < 160:
            cx0, cx1 = max(0, (x0 + x1) // 2 - 80), min(W, (x0 + x1) // 2 + 80)
        if cy1 - cy0 < 160:
            cy0, cy1 = max(0, (y0 + y1) // 2 - 80), min(H, (y0 + y1) // 2 + 80)
        c = im.crop((cx0, cy0, cx1, cy1))
        d = ImageDraw.Draw(c)
        # a magenta frame 3 px outside the box (the box itself untouched)
        d.rectangle([x0 - cx0 - 3, y0 - cy0 - 3, x1 - cx0 + 3, y1 - cy0 + 3], outline=(255, 0, 255), width=1)
        p = os.path.join(outdir, stem + '.png')
        c.save(p)
    return p


def crop_findings(findings, B, dump, out_crops, nn, alpha, top=8):
    """for the top findings: the batch picture where the spot is in view, nearest the centre and not covered"""
    shots = os.path.join(B, 'shots')
    names = sorted(set(f[:-4] for f in os.listdir(shots) if f.endswith('.mvp')))
    cand = [f for f in findings if f['visible'] >= 0.6 and f['label'] != 'INFO'
            and 't_junction' not in f['check']][:top]
    if not cand:
        return
    frames = Frames(dump, shots, alpha)
    place = {id(f): [] for f in cand}
    for name in names:
        try:
            fr = holecheck.load_frame(shots, name)
        except Exception:      # noqa: BLE001   (a camera file cut short: skip that picture)
            continue
        if fr['pic'] is None:
            continue
        inview = []
        for f in cand:
            o = fr['origins'].get(f['map'])
            if o is None:
                continue
            p = np.array([f['x'] + o[0], f['y'], f['z'] + o[1], 1.0]) @ fr['M'].T
            if p[3] <= 0:
                continue
            nx, ny, nz = p[:3] / p[3]
            if -0.95 < nx < 0.95 and -0.95 < ny < 0.95 and -1 < nz < 1:
                inview.append((f, nx, ny, nz))
        if not inview:
            continue
        got = frames.get(name)
        if got is None:
            continue
        _, sc, R = got
        for f, nx, ny, nz in inview:
            px, py = (nx + 1) / 2 * R.SW, (ny + 1) / 2 * R.SH
            ix, iy = int(px), int(py)
            r = R.render(ix, iy, ix, iy)
            dz = float(np.min(r['depth']))
            # the spot's own surface is drawn at about its depth; a much nearer surface covers it
            covered = np.isfinite(dz) and dz < nz - 2e-4
            if not covered:
                place[id(f)].append((abs(nx) + abs(ny), name, fr['pic'], px, py))
    for i, f in enumerate(cand):
        if not place[id(f)]:
            continue
        place[id(f)].sort()
        _, name, pic, px, py = place[id(f)][0]
        from PIL import Image, ImageDraw
        with Image.open(pic) as im:
            im = im.convert('RGB')
            h = 100
            c = im.crop((int(px) - h, int(py) - h, int(px) + h, int(py) + h))
            d = ImageDraw.Draw(c)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                d.line([(h + dx * 10, h + dy * 10), (h + dx * 18, h + dy * 18)], fill=(255, 0, 255), width=1)
            p = os.path.join(out_crops, 'b%02d_find%02d_%s_%s_%s_%d_%d.png' % (nn, i, f['check'], f['map'], name,
                                                                              int(px), int(py)))
            c.save(p)
        f['crop'] = p
        f['crop_picture'] = name
        f['crop_pixel'] = [round(px), round(py)]


def do_batch(nn, res_dir, plan, out):
    B = os.path.join(res_dir, 'batch%02d' % nn)
    if not os.path.exists(os.path.join(B, 'finished')):
        raise SystemExit('batch%02d not finished' % nn)
    home = home_maps(plan, nn)
    presets = json.load(open(os.path.join(plan, 'presets.json')))['maps']
    by_name = {m['name']: '%d_%d' % (m['group'], m['num']) for m in presets}
    names = {'%d_%d' % (m['group'], m['num']): m['name'] for m in presets}
    out_crops = os.path.join(out, 'crops')
    tmp = tempfile.mkdtemp(prefix='geom%02d_' % nn, dir=os.path.join(out, 'tmp'))
    notes = []
    t0 = time.time()
    try:
        dump = unpack(os.path.join(B, 'dump.tar.xz'), tmp)
        all_keys = geomcheck.list_map_keys(dump)
        missing = [k for k in home if k not in all_keys]
        if missing:
            notes.append('home maps not in the dump: %s' % ', '.join(missing))
        keys = [k for k in home if k in all_keys]
        F, counts, seams = [], {}, []
        if keys:
            r = geomcheck.run(dump, keys=keys, repo=REPO, quiet=True)
            F = r['findings']
            notes += r['notes']
            seams = r['seams']
            for f in F:
                k = f['map'] if f['map'] in keys else f.get('partner_map')
                if k not in keys:
                    continue
                c = counts.setdefault(k, {}).setdefault(f['check'], {'CONFIRMED': 0, 'SUSPECTED': 0, 'INFO': 0})
                c[f['label']] += 1
        log('batch%02d geomcheck %d findings (%.0fs)' % (nn, len(F), time.time() - t0))
        sel, unrated, vcounts = select_findings(F, set(keys))
        del F
        alpha = holecheck.load_tree_alpha(REPO)
        holes, hn = analyse_holes(B, dump, home, by_name, out_crops, nn, alpha)
        notes += hn
        log('batch%02d holes %d (%.0fs)' % (nn, len(holes), time.time() - t0))
        try:
            crop_findings(sel, B, dump, out_crops, nn, alpha)
        except Exception as e:      # noqa: BLE001
            notes.append('finding crops failed: %r' % e)
        # holes as findings too (for the report tool)
        for h in holes:
            if h.get('skipped'):
                continue
            best = next((s for s in h['samples'] if s.get('verdict') == 'empty'), h['samples'][0])
            g = best.get('gap') or {}
            mp = h['home'] or (home[0] if home else '?')
            x = y = z = 0.0
            if g:
                A, Bb = g['a'], g['b']
                own = A if A['map'] != 'belt' else (Bb if Bb['map'] != 'belt' else None)
                pt = g['a_point'] if own is A else g['b_point']
                if own is not None:
                    fr = holecheck.load_frame(os.path.join(B, 'shots'), h['shot'])
                    o = fr['origins'].get(own['map'], (0, 0))
                    mp = own['map']
                    x, y, z = pt[0] - o[0], pt[1], pt[2] - o[1]
                else:
                    x, y, z = g['a_point_home']
            elif best.get('los_point_home'):
                x, y, z = best['los_point_home']
            sel.append(dict(map=mp, map_name=names.get(mp, mp), check='gap_hole',
                            label='CONFIRMED' if best.get('verdict') == 'empty' else 'SUSPECTED',
                            layer=(g.get('a', {}).get('source', '-') + ' / ' + g.get('b', {}).get('source', '-'))
                            if g else '-',
                            x=round(x, 3), y=round(y, 3), z=round(z, 3),
                            pos='%.2f, %.2f (height %.2f)' % (x, z, y), size=g.get('width', 0.0),
                            size_text='%d px in picture %s; gap %.3f tiles' % (h['gap_px'], h['shot'],
                                                                                g.get('width', 0.0)),
                            score=round(100 + min(h['gap_px'], 5000) / 10.0, 1), visible=1.0,
                            text='Gap test %s in %s (%d px at %s). %s' % (h['kind'].replace('_', ' '), h['shot'],
                                                                          h['gap_px'], h['box'], h['text']),
                            crop=h.get('crop')))
        sel.sort(key=lambda f: -f['score'])
        js = dict(batch=nn, home_maps=keys, home_names={k: names.get(k, '?') for k in keys},
                  findings=sel, counts=counts, vis_counts=vcounts, holes=holes, unrated=unrated[:100],
                  seams=[{k: s[k] for k in s if k in ('maps', 'names', 'border', 'length', 'steps_open',
                                                       'steps_closed_by_wall', 'max_step', 'crack', 't_junction',
                                                       'coplanar_overlaps')}
                         for s in seams] if seams else [],
                  notes=notes[:60], seconds=round(time.time() - t0, 1))
        with open(os.path.join(out, 'batch%02d.json' % nn), 'w') as fh:
            json.dump(js, fh, indent=0, default=lambda o: sorted(o) if isinstance(o, set) else str(o))
        write_batch_md(js, os.path.join(out, 'batch%02d.md' % nn))
        log('batch%02d done (%.0fs)' % (nn, time.time() - t0))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def vis_counts(js):
    out = {}
    for f in js['findings']:
        if f['visible'] > 0 or f['check'] == 'gap_hole':
            c = out.setdefault(f['map'], {'CONFIRMED': 0, 'SUSPECTED': 0})
            if f['label'] in c:
                c[f['label']] += 1
    return out


def write_batch_md(js, path):
    L = ['# Geometry check, batch %02d\n' % js['batch']]
    L.append('Home maps: %s. Time %.0f s. CONFIRMED = proven by the numbers; SUSPECTED = rule of thumb, needs a '
             'look; "visible" = share of usual camera angles from which nothing covers the spot.\n' %
             (', '.join('%s %s' % (k, v) for k, v in js['home_names'].items()), js['seconds']))
    L.append('| map | check | CONFIRMED | SUSPECTED | INFO |\n|---|---|---|---|---|')
    for k, cc in sorted(js['counts'].items()):
        for chk, c in sorted(cc.items()):
            L.append('| %s %s | %s | %d | %d | %d |' % (k, js['home_names'].get(k, ''), chk, c['CONFIRMED'],
                                                        c['SUSPECTED'], c['INFO']))
    L.append('')
    if js['holes']:
        L.append('## Gap-test holes explained from the mesh\n')
        for h in js['holes']:
            L.append('- **%s** %s %s (%d px): %s%s' % (h['shot'], h['kind'].replace('_', ' '), h['box'], h['gap_px'],
                                                      h['text'], (' Crop: `%s`' % h['crop']) if h.get('crop') else ''))
        L.append('')
    L.append('## Top findings (visible from the camera)\n')
    n = 0
    for f in js['findings']:
        if f['check'] == 'gap_hole' or f['visible'] <= 0:
            continue
        n += 1
        L.append('%d. %s **%s** %s %s, %s, size %s, visible %.2f, score %.1f. %s%s' % (
            n, f['label'], f['check'], f['map'], f['map_name'], f['pos'], f['size_text'], f['visible'], f['score'],
            f['text'], (' Crop: `%s`' % f['crop']) if f.get('crop') else ''))
        if n >= 20:
            break
    if js['notes']:
        L.append('\n## Notes\n')
        L += ['- ' + x for x in js['notes'][:20]]
    with open(path, 'w') as fh:
        fh.write('\n'.join(L) + '\n')


EXTRA_RESULTS = ('frontier.json',)     # merged results of small re-run batches (qamulti.py), summarised like a batch


def blab(js):
    """label of one result file in the summary: its batch number, or its own label (e.g. 'frontier')"""
    if js.get('label'):
        return js['label']
    b = js['batch']
    return '%02d' % b if isinstance(b, int) else 'x'


def summary(out, extra_problems=()):
    batches = []
    for f in sorted(os.listdir(out)):
        if (f.startswith('batch') and f.endswith('.json')) or f in EXTRA_RESULTS:
            try:
                batches.append(json.load(open(os.path.join(out, f))))
            except ValueError:
                pass
    per = {}
    allf = []
    holes_by_map = {}
    for js in batches:
        for f in js['findings']:
            if f['check'] == 'gap_hole':
                hb = holes_by_map.setdefault(f['map'], [f['map_name'], 0, set()])
                hb[1] += 1
                hb[2].add(blab(js))
    for js in batches:
        vc = js.get('vis_counts') or vis_counts(js)
        for k in js['home_maps']:
            per[k] = dict(name=js['home_names'].get(k, '?'), batch=blab(js),
                          C=vc.get(k, {}).get('CONFIRMED', 0), S=vc.get(k, {}).get('SUSPECTED', 0),
                          T=vc.get(k, {}).get('T_JUNCTION', 0),
                          holes=holes_by_map.get(k, [0, 0])[1])
    for k, (nm, n, bs) in holes_by_map.items():
        if k not in per:
            per[k] = dict(name=nm, batch='(seen in %s)' % ','.join(sorted(bs)), C='-', S='-', T='-', holes=n)
    for js in batches:
        for f in js['findings']:
            if f['visible'] > 0 and f['label'] != 'INFO':
                g = dict(f)
                g['batch'] = blab(js)
                allf.append(g)
    def eff(f):
        # a crack with another surface right behind it (< 0.05 tile) shows that surface, not the sky: ranked low
        b = f.get('behind')
        s = f['score']
        if isinstance(b, dict) and b.get('distance', 9) < 0.05:
            s *= 0.2
        return s * f['visible']
    notes_p = os.path.join(out, 'hole_notes.json')
    hnotes = json.load(open(notes_p)) if os.path.exists(notes_p) else {}
    for f in allf:
        if f['check'] == 'gap_hole':
            # 'Gap test hole in NAME (N px at [x0, y0, x1, y1])' -> key NAME|x0,y0
            try:
                nm = f['text'].split(' in ', 1)[1].split(' ', 1)[0]
                bx = f['text'].split(' at [', 1)[1].split(']', 1)[0].split(',')
                f['note_key'] = '%s|%s,%s' % (nm, bx[0].strip(), bx[1].strip())
                f['px'] = int(f['text'].split(' (', 1)[1].split(' px', 1)[0])
            except (IndexError, ValueError):
                f['px'] = 0
    # edge areas in caves/rooms (map groups other than 0) are the space beyond the room: INFO, not in the top list
    info_p = os.path.join(out, 'info_maps.txt')     # maps whose picture holes are design space (e.g. between cabins)
    info_maps = set(l.split()[0] for l in open(info_p) if l.strip() and not l.startswith('#')) \
        if os.path.exists(info_p) else set()
    big = sorted([f for f in allf if f['check'] == 'gap_hole' and f.get('px', 0) >= 20 and f['map'] not in info_maps
                  and not ('Gap test edge area' in f['text'] and not f['map'].startswith('0_'))
                  and 'covers this spot' not in f['text']], key=lambda f: -f['px'])
    rest = sorted([f for f in allf if f['check'] != 'gap_hole'], key=lambda f: -eff(f))
    allf = big + rest
    L = ['# Project QA - geometry summary\n']
    L.append('Updated %s. Batches checked: %s.\n' % (time.strftime('%Y-%m-%d %H:%M'),
                                                    ', '.join(blab(js) for js in batches)))
    L.append('Counts are groups of findings visible from at least one usual camera angle (neighbouring findings of the '
             'same kind within 1.6 tiles form one group). CONFIRMED = proven by the numbers (cracks, overlaps, ...; '
             'T-junctions counted apart: they are a very small risk), SUSPECTED = rule of thumb. Gap-test holes are '
             'counted under the map whose edge leaves them open (a hole inside the far ground ring itself is counted under the map the picture was taken on).\n')
    L.append('| map | name | batch | visible CONFIRMED | visible SUSPECTED | visible T-junctions | gap-test holes |\n'
             '|---|---|---|---|---|---|---|')

    def mk(k):
        try:
            return (0,) + tuple(int(x) for x in k.split('_'))
        except ValueError:
            return (1, k)
    for k in sorted(per, key=mk):
        p = per[k]
        L.append('| %s | %s | %s | %s | %s | %s | %s |' % (k, p['name'], p['batch'], p['C'], p['S'], p['T'],
                                                          p['holes']))
    pat = os.path.join(out, 'patterns.md')
    if os.path.exists(pat):
        L.append('')
        L.append(open(pat).read().strip())
    deep = os.path.join(out, 'deep.md')
    if os.path.exists(deep):
        L.append('')
        L.append(open(deep).read().strip())
    L.append('\n## Gap-test holes and what the mesh says (all, automatic)\n')
    nskip = nsmall = 0
    for js in batches:
        for h in js['holes']:
            if h.get('skipped') or (h['kind'] == 'edge_area' and h['gap_px'] >= BIG_EDGE):
                nskip += 1
                continue
            if h['gap_px'] < 5:
                nsmall += 1
                continue
            L.append('- batch %s **%s** %s %s (%d px): %s' % (blab(js), h['shot'], h['kind'].replace('_', ' '),
                                                               h['box'], h['gap_px'], h['text']))
    if nsmall:
        L.append('- (%d holes of 1-4 px are not listed here; they are in each batchNN.json / batchNN.md.)' % nsmall)
    if nskip:
        L.append('- (%d large areas at picture edges, %d px or more, are the empty space beyond a map or room and '
                 'are not listed.)' % (nskip, BIG_EDGE))
    L.append('\n## Top 30 findings across Hoenn (most visible first)\n')
    L.append('Gap-test holes of 20 px or more first (seen in a real 1920x1080 picture, biggest first; explained in the '
             'sections above), then the checker\'s findings by visible x score (a crack with another surface less than '
             '0.05 tile behind it counts a fifth: it shows that surface, not the sky). Positions: x, z as drawn '
             '(height); the map row is z minus the height.\n')
    for i, f in enumerate(allf[:30]):
        if f['check'] == 'gap_hole':
            txt = hnotes.get(f.get('note_key', ''), f['text'])
            L.append('%d. **%s %s** (batch %s), gap-test hole, %s: %d px in picture %s. %s%s' % (
                i + 1, f['map'], f['map_name'], f['batch'], f['label'], f['px'], f.get('note_key', '?').split('|')[0],
                txt, (' Crop: `%s`' % f['crop']) if f.get('crop') else ''))
        else:
            L.append('%d. **%s %s** (batch %s), %s %s (%s), at %s, size %s, visible %.2f. %s%s' % (
                i + 1, f['map'], f['map_name'], f['batch'], f['check'], f['label'], f['layer'], f['pos'],
                f['size_text'], f['visible'], f['text'], (' Crop: `%s`' % f['crop']) if f.get('crop') else ''))
    L.append('\n## Top 15 checker findings (no picture needed; visible x score)\n')
    for i, f in enumerate(rest[:15]):
        L.append('%d. **%s %s** (batch %s), %s %s (%s), at %s, size %s, visible %.2f. %s%s' % (
            i + 1, f['map'], f['map_name'], f['batch'], f['check'], f['label'], f['layer'], f['pos'],
            f['size_text'], f['visible'], f['text'], (' Crop: `%s`' % f['crop']) if f.get('crop') else ''))
    probs = list(extra_problems)
    for js in batches:
        probs += ['batch %s: %s' % (blab(js), n) for n in js['notes'] if 'not' in n or 'fail' in n][:5]
    pp = os.path.join(out, 'problems.txt')
    if os.path.exists(pp):
        probs += [l.strip() for l in open(pp) if l.strip()]
    if probs:
        L.append('\n## Problems / not verified\n')
        L += ['- ' + p for p in probs[:60]]
    with open(os.path.join(out, 'SUMMARY.md'), 'w') as fh:
        fh.write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['batch', 'summary', 'loop'])
    ap.add_argument('nn', nargs='*', type=int)
    ap.add_argument('--res', default='/home/claude/qa/res1080')
    ap.add_argument('--plan', default='/home/claude/qa/plan')
    ap.add_argument('--out', default='/home/claude/qa/geom')
    ap.add_argument('--order', default='06,00,01,02,03,04,05,07-33')
    ap.add_argument('--poll', type=int, default=120)
    ap.add_argument('--holes-need-v3', default='', help='batches (e.g. 14,15,16) whose holes are explained only '
                    'when their gaps.json is version 3 or newer')
    a = ap.parse_args()
    HOLES_NEED_V3.update(int(x) for x in a.holes_need_v3.split(',') if x.strip())
    os.makedirs(os.path.join(a.out, 'tmp'), exist_ok=True)
    if a.cmd == 'batch':
        for nn in a.nn:
            do_batch(nn, a.res, a.plan, a.out)
        summary(a.out)
    elif a.cmd == 'summary':
        summary(a.out)
    else:
        order = []
        for part in a.order.split(','):
            if '-' in part:
                lo, hi = part.split('-')
                order += list(range(int(lo), int(hi) + 1))
            else:
                order.append(int(part))
        done_marker = lambda nn: os.path.join(a.out, 'batch%02d.json' % nn)   # noqa: E731

        def valid(nn):
            # a result counts only if made after the batch's 'finished' file (batches can be re-run)
            j = done_marker(nn)
            fin = os.path.join(a.res, 'batch%02d' % nn, 'finished')
            if not os.path.exists(j):
                return False
            return not os.path.exists(fin) or os.path.getmtime(j) > os.path.getmtime(fin)
        while True:
            todo = [nn for nn in order if not valid(nn)]
            if not todo:
                break
            ready = [nn for nn in todo if os.path.exists(os.path.join(a.res, 'batch%02d' % nn, 'finished'))]
            if not ready:
                time.sleep(a.poll)
                continue
            nn = ready[0]
            try:
                do_batch(nn, a.res, a.plan, a.out)
            except Exception:      # noqa: BLE001
                msg = 'batch%02d failed: %s' % (nn, traceback.format_exc().strip().splitlines()[-1])
                log(msg)
                with open(os.path.join(a.out, 'problems.txt'), 'a') as fh:
                    fh.write(msg + '\n')
                with open(done_marker(nn), 'w') as fh:
                    json.dump(dict(batch=nn, home_maps=[], home_names={}, findings=[], counts={}, holes=[],
                                   notes=[msg], failed=True), fh)
            summary(a.out)
        log('all batches done')


if __name__ == '__main__':
    main()
