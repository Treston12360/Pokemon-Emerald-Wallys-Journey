#!/usr/bin/env python3
"""cmp1440.py - Project QA: compare the 2560x1440 gap-test pass with the 1920x1080 pass, stop by stop.

usage: cmp1440.py batch NN [NN ...]   compare these finished 1440 batches
       cmp1440.py loop [--order 00-33]  poll for finished 1440 batches ('finished') and do each once
       cmp1440.py summary               rebuild OUT/../res1440.md only

Both passes use the same plan (/home/claude/qa/plan: same stops, same picture names) and the same game build, so a
picture NAME at 1440 shows the same view as NAME at 1080, 4/3 larger. For each picture taken in both passes:
  - every opening the gap test found (holes, and edge areas under 20,000 px) at 1080 is scaled by 4/3 and matched
    with the 1440 openings (boxes overlapping when grown by a few pixels);
  - 'new' = only at 1440, 'gone' = only at 1080;
  - every new opening is explained from the mesh with the 1440 picture's own camera (qabatch.analyse_holes:
    what borders it, the nearest open edges); then the same 3D spot is drawn with the 1080 picture's camera at
    64 samples a pixel: if some samples are empty there too, the opening exists at 1080 but is thinner than the
    pixel grid catches (a sub-pixel opening); if none are, it is not open from the 1080 view;
  - every gone opening gets the 1080 pass's own mesh verdict (from /home/claude/qa/geom/batchNN.json).
Note: the 1080 batches 00-13 were measured with gap test version 2, which kept some false alarms that version 3
(used at 1440) drops; a 'gone' opening there whose 1080 mesh verdict was 'covered' is most likely that, not the
resolution.
Writes OUT/batchNN.json and /home/claude/qa/geom/res1440.md; close-ups to /home/claude/qa/geom/crops/res1440/.
"""
import argparse
import json
import math
import os
import shutil
import sys
import tempfile
import time
import traceback

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import holecheck  # noqa: E402
import qabatch  # noqa: E402

REPO = qabatch.REPO
log = qabatch.log
BIG = qabatch.BIG_EDGE
TOL = 6          # px at 1440 a box is grown by before matching
SCALE = 2560 / 1920.0   # picture size of the 1440 pass over the 1080 pass (--scale)


def openings(v):
    out = [('hole', h) for h in v.get('holes', [])]
    out += [('edge_area', e) for e in v.get('edge_areas', []) if e[0] < BIG]
    return out


def grow(b, t):
    return (b[0] - t, b[1] - t, b[2] + t, b[3] + t)


def inter(a, b):
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def mesh_1080(geom, nn):
    p = os.path.join(geom, 'batch%02d.json' % nn)
    if not os.path.exists(p):
        return {}
    out = {}
    for h in json.load(open(p)).get('holes', []):
        v = ','.join(sorted(set(s.get('verdict', '?') for s in h.get('samples', []))))
        out.setdefault(h['shot'], []).append(dict(box=h['box'], px=h['gap_px'], kind=h['kind'], verdict=v,
                                                  text=h.get('text', ''), crop=h.get('crop')))
    return out


def world_point(item, fr14):
    # the point where the line of sight through the hole's emptiest pixel passes its nearest bordering edge (on
    # the line of sight, so it projects into the hole); else the middle of the nearest open edges
    best = next((s for s in item['samples'] if s.get('verdict') == 'empty'), item['samples'][0])
    lp = best.get('los_point_home')
    if lp:
        o = fr14['origins'].get(item['home'], (0, 0))
        return [lp[0] + o[0], lp[1], lp[2] + o[1]], best
    g = best.get('gap')
    if g:
        return [(g['a_point'][i] + g['b_point'][i]) / 2 for i in range(3)], best
    return None, best


def check_1080(dump, shots10, name, wp, home, alpha, box14=None, S=4 / 3.0):
    """draw the 3D spot wp (world, 1440 frame) with the 1080 picture's camera; empty samples round it"""
    if not os.path.exists(os.path.join(shots10, name + '.mvp')):
        return dict(note='no 1080 camera file')
    fr = holecheck.load_frame(shots10, name)
    # world -> the 1080 frame's world: maps can sit at other origins on the other frame; go through the home map
    fr14o = check_1080.origins14
    o14 = fr14o.get(home)
    o10 = fr['origins'].get(home)
    if o14 is None or o10 is None:
        return dict(note='home map not on both frames')
    p = np.array([wp[0] - o14[0] + o10[0], wp[1], wp[2] - o14[1] + o10[1], 1.0]) @ fr['M'].T
    if p[3] <= 0:
        return dict(note='behind the 1080 camera')
    nx, ny = p[0] / p[3], p[1] / p[3]
    SW, SH = 1920, 1080
    if fr['pic']:
        from PIL import Image
        with Image.open(fr['pic']) as im:
            SW, SH = im.size
    px, py = (nx + 1) / 2 * SW, (ny + 1) / 2 * SH
    same = bool(np.allclose(fr['M'], check_1080.M14, atol=1e-4))
    if same and box14 is not None:
        # same camera: the 1440 box scaled to 1080, grown by one pixel
        x0, y0 = max(0, int(box14[0] / S) - 1), max(0, int(box14[1] / S) - 1)
        x1, y1 = min(SW - 1, int(math.ceil(box14[2] / S)) + 1), min(SH - 1, int(math.ceil(box14[3] / S)) + 1)
    else:
        if not (0 <= px < SW and 0 <= py < SH):
            return dict(note='outside the 1080 picture', px=round(px, 1), py=round(py, 1), same_camera=same)
        x0, y0 = max(0, int(px) - 4), max(0, int(py) - 4)
        x1, y1 = min(SW - 1, int(px) + 4), min(SH - 1, int(py) + 4)
    if (x1 - x0 + 1) * (y1 - y0 + 1) > 3000:
        return dict(note='too big to draw at 64 samples a pixel', same_camera=same)
    sc = holecheck.Scene(dump, fr)
    R = holecheck.Raster(sc, fr, SW, SH, alpha)
    # first at the game's own sample points (the render size over the picture size: what the 1080 picture shows),
    # then 3 times finer (an odd multiple keeps the game's points among them): open only there = thinner than the
    # game's sample grid at 1080
    out = dict(px=round(px, 1), py=round(py, 1), belt_1080=bool(fr['belt']), same_camera=same,
               box_1080=[x0, y0, x1, y1])
    k0 = R.sub
    for tag, k in (('game', k0), ('fine', 3 * k0)):
        R.sub = k
        r = R.render(x0, y0, x1, y1)
        e = ~np.isfinite(r['depth'])
        pe = e.reshape(e.shape[0] // k, k, e.shape[1] // k, k).mean(axis=(1, 3))
        out[tag] = dict(sub=k, empty_samples=int(e.sum()), samples=int(e.size),
                        pixels_half_empty=int((pe >= 0.5).sum()))
    R.sub = k0
    return out


def do_batch(nn, r14, r10, plan, geom, out):
    B14 = os.path.join(r14, 'batch%02d' % nn)
    B10 = os.path.join(r10, 'batch%02d' % nn)
    g14 = json.load(open(os.path.join(B14, 'gaps.json'))) if os.path.exists(os.path.join(B14, 'gaps.json')) else {}
    g10 = json.load(open(os.path.join(B10, 'gaps.json'))) if os.path.exists(os.path.join(B10, 'gaps.json')) else {}
    home = qabatch.home_maps(plan, nn)
    presets = json.load(open(os.path.join(plan, 'presets.json')))['maps']
    by_name = {m['name']: '%d_%d' % (m['group'], m['num']) for m in presets}
    m10 = mesh_1080(geom, nn)
    v10 = sorted(set(v.get('version', 0) for v in g10.values() if isinstance(v, dict)))
    res = dict(batch=nn, version_1080=v10, pictures_1440=len(g14), pictures_1080=len(g10), only_1440=[],
               only_1080=[], new=[], gone=[], matched=[], notes=[])
    both = [n for n in g14 if n in g10]
    res['only_1440'] = sorted(n for n in g14 if n not in g10)
    res['only_1080'] = sorted(n for n in g10 if n not in g14)
    # the scale between the passes' pictures (gap boxes are in saved-picture pixels). Not the cameras' render sizes:
    # Brennan's settings draw both passes at 3840x2160 and save them at 1920x1080 / 2560x1440
    S = SCALE
    res['scale'] = S
    new_by_pic = {}
    for name in both:
        o14 = openings(g14[name])
        o10 = openings(g10[name])
        used10 = set()
        for k14, b14 in o14:
            bb = grow(b14[1:5], TOL)
            hit = [i for i, (k10, b10) in enumerate(o10)
                   if inter(bb, (b10[1] * S, b10[2] * S, b10[3] * S, b10[4] * S))]
            if hit:
                used10.update(hit)
                res['matched'].append(dict(shot=name, kind=k14, box=b14[1:5], px=b14[0],
                                           px_1080=[o10[i][1][0] for i in hit]))
            else:
                new_by_pic.setdefault(name, []).append((k14, b14))
        for i, (k10, b10) in enumerate(o10):
            if i in used10:
                continue
            mv = [x for x in m10.get(name, []) if x['box'][:2] == b10[1:3]]
            res['gone'].append(dict(shot=name, kind=k10, box_1080=b10[1:5], px_1080=b10[0],
                                    mesh_1080=mv[0]['verdict'] if mv else 'not analysed',
                                    text_1080=(mv[0]['text'][:700] if mv else ''),
                                    crop_1080=mv[0].get('crop') if mv else None))
    # explain the new ones from the mesh
    if new_by_pic:
        tmp = tempfile.mkdtemp(prefix='c14_%02d_' % nn, dir=os.path.join(geom, 'tmp'))
        try:
            dump = qabatch.unpack(os.path.join(B14, 'dump.tar.xz'), os.path.join(tmp, 'd'))
            fb = os.path.join(tmp, 'B')
            os.makedirs(fb)
            os.symlink(os.path.join(B14, 'shots'), os.path.join(fb, 'shots'))
            sub = {}
            for name, lst in new_by_pic.items():
                v = dict(g14[name])
                v['holes'] = [b for k, b in lst if k == 'hole']
                v['edge_areas'] = [b for k, b in lst if k == 'edge_area']
                sub[name] = v
            json.dump(sub, open(os.path.join(fb, 'gaps.json'), 'w'))
            alpha = holecheck.load_tree_alpha(REPO)
            crops = os.path.join(geom, 'crops', 'res1440')
            items, notes = qabatch.analyse_holes(fb, dump, home, by_name, crops, nn, alpha)
            res['notes'] += notes
            for it in items:
                it['batch'] = nn
                try:
                    fr14 = holecheck.load_frame(os.path.join(B14, 'shots'), it['shot'])
                    check_1080.origins14 = fr14['origins']
                    check_1080.M14 = fr14['M']
                    wp, best = world_point(it, fr14)
                    if wp is not None and best.get('verdict') == 'empty':
                        it['at_1080'] = check_1080(dump, os.path.join(B10, 'shots'), it['shot'], wp,
                                                   it['home'] or (home[0] if home else None), alpha,
                                                   box14=it['box'], S=S)
                except Exception as e:      # noqa: BLE001
                    it['at_1080'] = dict(note='not checked: %r' % e)
                res['new'].append(it)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(os.path.join(out, 'batch%02d.json' % nn), 'w'), indent=0,
              default=lambda o: sorted(o) if isinstance(o, set) else str(o))
    log('1440 batch%02d: %d pictures in both, %d matched, %d new, %d gone' % (
        nn, len(both), len(res['matched']), len(res['new']), len(res['gone'])))


def describe_new(it):
    a = it.get('at_1080') or {}
    if 'game' in a:
        g, f = a['game'], a['fine']
        nb = '' if a.get('belt_1080') else (' (the 1080 belt was not kept for that picture: only the maps were '
                                            'drawn there)')
        if g['empty_samples']:
            s = ('At 1080 the mesh is open there too at the game\'s own sample points (%d of %d empty, %d pixel(s) at '
                 'least half empty): it was there at 1080 but the gap test did not count it (too faint, or merged '
                 'with something it ignores).' % (g['empty_samples'], g['samples'], g['pixels_half_empty']))
        elif f['empty_samples']:
            s = ('At 1080 the opening is in the mesh too, but thinner than the game\'s sample grid: 0 of the game\'s '
                 '%d sample points are empty, %d of %d finer ones are. So the 1080 picture cannot show it; the '
                 'finer 1440 grid lands on it.%s' % (g['samples'], f['empty_samples'], f['samples'], nb))
        else:
            s = 'At 1080 the same spot is covered in the mesh, even 3 times finer than the game samples%s.' % nb
        if not a.get('same_camera', True):
            s += ' The two pictures\' cameras differ (the player or camera was not at the same place).'
        return s
    return a.get('note', '')


def summary(out, md):
    rs = []
    for f in sorted(os.listdir(out)):
        if f.startswith('batch') and f.endswith('.json'):
            rs.append(json.load(open(os.path.join(out, f))))
    L = ['# 2560x1440 gap test compared with 1920x1080\n']
    L.append('Updated %s. Batches compared: %s.\n' % (time.strftime('%Y-%m-%d %H:%M'),
                                                     ', '.join('%02d' % r['batch'] for r in rs) or 'none yet'))
    L.append('Same stops, same picture names, same game build; each 1080 opening is scaled by 4/3 and matched with '
             'the 1440 ones. "New" = found only at 1440, "gone" = found only at 1080. Openings are holes and edge '
             'areas under 20,000 px (bigger edge areas are the space past a map or room). New ones are explained '
             'from the mesh with the 1440 picture\'s camera, then the same 3D spot is drawn with the 1080 camera at '
             '64 samples a pixel. CONFIRMED = the mesh is empty there (exact).\n')
    L.append('| batch | pictures (both) | matched | new | new >= 5 px | gone | gone >= 5 px | 1080 gap test version |')
    L.append('|---|---|---|---|---|---|---|---|')
    T = [0] * 6
    for r in rs:
        nb = len(set(m['shot'] for m in r['matched']) | set(n['shot'] for n in r['new'])
                 | set(g['shot'] for g in r['gone']))
        n5 = sum(1 for n in r['new'] if n['gap_px'] >= 5)
        g5 = sum(1 for g in r['gone'] if g['px_1080'] >= 5)
        L.append('| %02d | %d of %d | %d | %d | %d | %d | %d | %s |' % (
            r['batch'], r['pictures_1440'] - len(r['only_1440']), r['pictures_1080'], len(r['matched']),
            len(r['new']), n5, len(r['gone']), g5, '/'.join(str(v) for v in r['version_1080'])))
        for i, v in enumerate((len(r['matched']), len(r['new']), n5, len(r['gone']), g5)):
            T[i] += v
    L.append('| all | | %d | %d | %d | %d | %d | |\n' % tuple(T[:5]))
    L.append('## New at 1440 (5 px or more)\n')
    for r in rs:
        for it in sorted(r['new'], key=lambda x: -x['gap_px']):
            if it['gap_px'] < 5 or it.get('skipped'):
                continue
            v = ','.join(sorted(set(s.get('verdict', '?') for s in it['samples'])))
            L.append('- batch %02d **%s** %s %s (%d px; mesh: %s): %s %s%s' % (
                r['batch'], it['shot'], it['kind'].replace('_', ' '), it['box'], it['gap_px'], v,
                it.get('text', '')[:900], describe_new(it), (' Crop: `%s`' % it['crop']) if it.get('crop') else ''))
    L.append('\n## New at 1440, under 5 px\n')
    small = [(r['batch'], it) for r in rs for it in r['new'] if it['gap_px'] < 5]
    sub = sum(1 for b, it in small if ((it.get('at_1080') or {}).get('fine') or {}).get('empty_samples'))
    L.append('%d openings of 1-4 px (%d of them open at 1080 too in the mesh, at least 3 times finer than the game '
             'samples there). Per '
             'batch: %s.' % (len(small), sub, ', '.join('%02d: %d' % (r['batch'], sum(1 for it in r['new']
                                                                                   if it['gap_px'] < 5))
                                                     for r in rs)))
    L.append('\n## Gone at 1440 (5 px or more at 1080)\n')
    for r in rs:
        for g in sorted(r['gone'], key=lambda x: -x['px_1080']):
            if g['px_1080'] < 5:
                continue
            L.append('- batch %02d **%s** %s %s at 1080 (%d px; 1080 mesh verdict: %s). %s' % (
                r['batch'], g['shot'], g['kind'].replace('_', ' '), g['box_1080'], g['px_1080'], g['mesh_1080'],
                g['text_1080'][:500]))
    L.append('\n## Pictures only in one pass\n')
    for r in rs:
        if r['only_1440'] or r['only_1080']:
            L.append('- batch %02d: only at 1440: %s; only at 1080: %s' % (
                r['batch'], ', '.join(r['only_1440']) or '-', ', '.join(r['only_1080']) or '-'))
    notes = os.path.join(os.path.dirname(md), 'res1440_notes.md')
    if os.path.exists(notes):
        L.append('')
        L.append(open(notes).read().strip())
    with open(md, 'w') as fh:
        fh.write('\n'.join(L) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['batch', 'loop', 'summary'])
    ap.add_argument('nn', nargs='*', type=int)
    ap.add_argument('--r1440', default='/home/claude/qa/res1440')
    ap.add_argument('--r1080', default='/home/claude/qa/res1080')
    ap.add_argument('--plan', default='/home/claude/qa/plan')
    ap.add_argument('--geom', default='/home/claude/qa/geom')
    ap.add_argument('--out', default='/home/claude/qa/geom/res1440')
    ap.add_argument('--order', default='00-33')
    ap.add_argument('--poll', type=int, default=120)
    ap.add_argument('--scale', type=float, default=2560 / 1920.0)
    a = ap.parse_args()
    global SCALE
    SCALE = a.scale
    md = os.path.join(a.geom, 'res1440.md')
    os.makedirs(os.path.join(a.geom, 'tmp'), exist_ok=True)
    if a.cmd == 'batch':
        for nn in a.nn:
            do_batch(nn, a.r1440, a.r1080, a.plan, a.geom, a.out)
        summary(a.out, md)
    elif a.cmd == 'summary':
        summary(a.out, md)
    else:
        lo, hi = (int(x) for x in a.order.split('-'))
        order = list(range(lo, hi + 1))
        while True:
            todo = []
            for nn in order:
                j = os.path.join(a.out, 'batch%02d.json' % nn)
                pd = os.path.join(a.r1440, 'batch%02d' % nn, 'finished')   # (post_all runs only after the pass)
                if os.path.exists(j) and (not os.path.exists(pd) or os.path.getmtime(j) > os.path.getmtime(pd)):
                    continue
                todo.append(nn)
            if not todo:
                break
            ready = [nn for nn in todo if os.path.exists(os.path.join(a.r1440, 'batch%02d' % nn, 'finished'))]
            if not ready:
                pl = os.path.join(a.r1440, 'progress.log')
                if os.path.exists(pl) and 'all batches done' in open(pl).read():
                    # the run is over: batches that never finished stay undone
                    if not any(os.path.exists(os.path.join(a.r1440, 'batch%02d' % nn, 'finished')) for nn in todo):
                        break
                time.sleep(a.poll)
                continue
            nn = ready[0]
            try:
                do_batch(nn, a.r1440, a.r1080, a.plan, a.geom, a.out)
            except Exception:      # noqa: BLE001
                msg = 'batch%02d failed: %s' % (nn, traceback.format_exc().strip().splitlines()[-1])
                log(msg)
                os.makedirs(a.out, exist_ok=True)
                json.dump(dict(batch=nn, failed=msg, version_1080=[], pictures_1440=0, pictures_1080=0,
                               only_1440=[], only_1080=[], new=[], gone=[], matched=[], notes=[msg]),
                          open(os.path.join(a.out, 'batch%02d.json' % nn), 'w'))
            summary(a.out, md)
        log('1440 comparison: all done')


if __name__ == '__main__':
    main()
