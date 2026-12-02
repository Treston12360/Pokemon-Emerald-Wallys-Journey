#!/usr/bin/env python3
"""deepcheck.py - Project QA: the deep inspection of one map (tools/qa/deep_map.sh results), checked from the mesh.

usage: deepcheck.py folder DEEPDIR LABEL [--map 0_28] [--out /home/claude/qa/geom/route113]
                                         [--belts /home/claude/qa/geom/tmp/r113belts]
       deepcheck.py report DEEPDIR [--map 0_28] [--out ...]

deep_map.sh leaves DEEPDIR/<size>_angle<N>/batchNN (one results folder per picture size and Options camera angle).

folder: for one results folder LABEL (e.g. 1920x1080_angle0), once its batches are 'finished':
  1. the mesh check of the map (geomcheck, the map and its dumped neighbours for the seams) - done once, from the
     first folder, into OUT/geom.json (the same game build for every folder);
  2. every gap-test hole of every picture explained from the mesh (qabatch.analyse_holes: each picture's own
     camera, map origins and belt), close-ups into /home/claude/qa/geom/crops/<map name>/LABEL/;
  3. for every checker finding: on which pictures it is inside the picture and not covered by something nearer
     (drawn with the picture's own camera), with its pixel;
  4. the belt (far ground ring) of each picture is drawn too, also where the gap test found nothing: needs the belts
     kept by beltkeep.py (run_all.sh deletes the belts of pictures without holes).
  -> OUT/LABEL.json
report: merges OUT/*.json into OUT/auto.md (tables used to write the deep report by hand) and cuts close-ups of the
  main findings, one per folder where the spot is in view, with shotpos.py's projection, into the crops folder.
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

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import geomcheck  # noqa: E402
import holecheck  # noqa: E402
import qabatch  # noqa: E402
import shotpos  # noqa: E402

REPO = qabatch.REPO
CROPS = '/home/claude/qa/geom/crops'
log = qabatch.log


def folders(deep):
    out = []
    for size in ('1920x1080', '2560x1440'):
        for ang in (0, 1, 2):
            lab = '%s_angle%d' % (size, ang)
            if os.path.isdir(os.path.join(deep, lab)):
                out.append(lab)
    return out


def batches(fd):
    return sorted(int(b[5:]) for b in os.listdir(fd) if b.startswith('batch') and b[5:].isdigit()
                  and os.path.isdir(os.path.join(fd, b)))


def folder_done(fd):
    bs = batches(fd)
    return bool(bs) and all(os.path.exists(os.path.join(fd, 'batch%02d' % b, 'post.done')) for b in bs)


def map_info(deep, key):
    for m in json.load(open(os.path.join(deep, 'plan', 'presets.json')))['maps']:
        if '%d_%d' % (m['group'], m['num']) == key:
            return m
    raise SystemExit('map %s not in the plan' % key)


def belt_offgrid(path, bsx, bsz, origin, w, h, reach=12):
    """belt corners off the 1/512 grid, within `reach` tiles of the map (map cells)"""
    raw = np.fromfile(path, '<f4')
    raw = raw[:raw.size // 18 * 18].reshape(-1, 3, 6).astype(np.float64)
    P = raw[:, :, 0:3].reshape(-1, 3).copy()
    q = P * 512.0
    off = np.abs(q - np.round(q)).max(1) > 1e-3
    X = P[:, 0] + bsx - origin[0]
    Z = P[:, 2] + bsz - origin[1]
    near = (X > -reach) & (X < w + reach) & (Z > -reach) & (Z < h + reach + 16)
    sel = off & near
    pts = sorted(set((round(float(x), 3), round(float(y), 3), round(float(z), 3))
                     for x, y, z in zip(X[sel], P[sel, 1], Z[sel])))
    return dict(corners=int(len(P)), near=int(near.sum()), offgrid_near=len(pts), offgrid_all=int(off.sum()),
                sample=pts[:12])


def do_folder(deep, label, key, out, belts):
    fd = os.path.join(deep, label)
    m = map_info(deep, key)
    w, h = m['w'], m['h']
    presets = json.load(open(os.path.join(deep, 'plan', 'presets.json')))['maps']
    by_name = {p['name']: '%d_%d' % (p['group'], p['num']) for p in presets}
    crops = os.path.join(CROPS, m['name'].lower(), label)
    os.makedirs(crops, exist_ok=True)
    os.makedirs(os.path.join(out, 'tmp'), exist_ok=True)
    alpha = holecheck.load_tree_alpha(REPO)
    res = dict(label=label, map=key, holes=[], seen={}, belts={}, notes=[], pictures=[])
    gpath = os.path.join(out, 'geom.json')
    for nn in batches(fd):
        B = os.path.join(fd, 'batch%02d' % nn)
        if not os.path.exists(os.path.join(B, 'finished')):
            res['notes'].append('batch%02d not finished' % nn)
            continue
        tmp = tempfile.mkdtemp(prefix='deep_', dir=os.path.join(out, 'tmp'))
        try:
            dump = qabatch.unpack(os.path.join(B, 'dump.tar.xz'), tmp)
            if not os.path.exists(gpath):
                t0 = time.time()
                r = geomcheck.run(dump, keys=[key], repo=REPO, quiet=True)
                F = r['findings']
                sel, unrated, vc = qabatch.select_findings(F, {key})
                counts = {}
                for f in F:
                    k = f['map'] if f['map'] == key else f.get('partner_map')
                    if k != key:
                        continue
                    c = counts.setdefault(f['check'], {'CONFIRMED': 0, 'SUSPECTED': 0, 'INFO': 0})
                    c[f['label']] += 1
                for i, f in enumerate(sel):
                    f['id'] = i
                seams = [{k2: s[k2] for k2 in s if k2 in ('maps', 'names', 'border', 'length', 'steps_open',
                                                          'steps_closed_by_wall', 'max_step', 'crack', 't_junction',
                                                          'coplanar_overlaps')} for s in r['seams']]
                json.dump(dict(map=key, name=m['name'], findings=sel, counts=counts, vis_counts=vc, seams=seams,
                               notes=r['notes'], from_folder=label, seconds=round(time.time() - t0, 1)),
                          open(gpath, 'w'), indent=0, default=lambda o: sorted(o) if isinstance(o, set) else str(o))
                log('%s geomcheck %d findings, %d kept' % (label, len(F), len(sel)))
                del F
            G = json.load(open(gpath))['findings']
            # openings reaching the picture's top edge are the sky above the horizon at the lower camera angles:
            # listed, not drawn from the mesh (slow and nothing to explain); the rest are analysed
            g0 = json.load(open(os.path.join(B, 'gaps.json')))
            top, sub = [], {}
            for nm, v in g0.items():
                v = dict(v)
                for e in v.get('edge_areas', []):
                    if e[2] == 0:
                        top.append(dict(shot=nm, kind='edge_area', box=e[1:5], gap_px=e[0], home=key, skipped=True,
                                        top_edge=True, samples=[dict(verdict='skipped')],
                                        text='Reaches the top edge of the picture: the sky above the horizon.'))
                v['edge_areas'] = [e for e in v.get('edge_areas', []) if e[2] != 0]
                sub[nm] = v
            fb = os.path.join(tmp, 'B')
            os.makedirs(fb)
            os.symlink(os.path.join(B, 'shots'), os.path.join(fb, 'shots'))
            json.dump(sub, open(os.path.join(fb, 'gaps.json'), 'w'))
            holes, hn = qabatch.analyse_holes(fb, dump, [key], by_name, crops, nn, alpha)
            holes += top
            res['notes'] += hn
            for hh in holes:
                hh['batch'] = nn
            res['holes'] += holes
            log('%s batch%02d holes %d' % (label, nn, len(holes)))
            shots = os.path.join(B, 'shots')
            names = sorted(f[:-4] for f in os.listdir(shots) if f.endswith('.mvp'))
            for name in names:
                try:
                    fr = holecheck.load_frame(shots, name)
                except Exception as e:      # noqa: BLE001
                    res['notes'].append('%s: camera file not read (%s)' % (name, e))
                    continue
                kb = os.path.join(belts, label, name + '.belt') if belts else None
                if fr['belt'] is None and kb and os.path.exists(kb):
                    fr['belt'] = kb
                if fr['belt']:
                    o = fr['origins'].get(key, (0, 0))
                    res['belts'][name] = belt_offgrid(fr['belt'], fr['bsx'], fr['bsz'], o, w, h)
                if fr['pic'] is None:
                    res['notes'].append('%s: no picture' % name)
                    continue
                from PIL import Image
                with Image.open(fr['pic']) as im:
                    SW, SH = im.size
                res['pictures'].append(dict(name=name, batch=nn, pic=fr['pic'], size=[SW, SH],
                                            belt=bool(fr['belt'])))
                sc = holecheck.Scene(dump, fr)
                R = holecheck.Raster(sc, fr, SW, SH, alpha)
                for f in G:
                    o = fr['origins'].get(f['map'])
                    if o is None:
                        continue
                    p = np.array([f['x'] + o[0], f['y'], f['z'] + o[1], 1.0]) @ fr['M'].T
                    if p[3] <= 0:
                        continue
                    nx, ny, nz = p[:3] / p[3]
                    if not (-1 < nx < 1 and -1 < ny < 1 and -1 < nz < 1):
                        continue
                    px, py = (nx + 1) / 2 * SW, (ny + 1) / 2 * SH
                    ix, iy = min(SW - 1, int(px)), min(SH - 1, int(py))
                    rr = R.render(ix, iy, ix, iy)
                    dz = float(np.min(rr['depth']))
                    covered = bool(np.isfinite(dz) and dz < nz - 2e-4)
                    res['seen'].setdefault(str(f['id']), []).append(
                        dict(pic=name, batch=nn, px=round(px, 1), py=round(py, 1), covered=covered,
                             centre=round(abs(nx) + abs(ny), 3)))
                del R, sc
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    json.dump(res, open(os.path.join(out, label + '.json'), 'w'), indent=0,
              default=lambda o: sorted(o) if isinstance(o, set) else str(o))
    log('%s done: %d holes, %d pictures' % (label, len(res['holes']), len(res['pictures'])))


def hole_point(hh):
    best = next((s for s in hh['samples'] if s.get('verdict') == 'empty'), hh['samples'][0])
    g = best.get('gap')
    if g:
        a, b = g['a_point_home'], g['b_point_home']
        return [round((a[i] + b[i]) / 2, 2) for i in range(3)], g, best
    if best.get('los_point_home'):
        return best['los_point_home'], None, best
    return None, None, best


def crop_at(pic, px, py, path, size):
    from PIL import Image, ImageDraw
    with Image.open(pic) as im:
        im = im.convert('RGB')
        hh = size // 2
        c = im.crop((int(px) - hh, int(py) - hh, int(px) - hh + size, int(py) - hh + size))
        d = ImageDraw.Draw(c)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            d.line([(hh + dx * 10, hh + dy * 10), (hh + dx * 18, hh + dy * 18)], fill=(255, 0, 255), width=1)
        c.save(path)


def report(deep, key, out, top):
    m = map_info(deep, key)
    G = json.load(open(os.path.join(out, 'geom.json')))
    F = {str(f['id']): f for f in G['findings']}
    labs = [lab for lab in folders(deep) if os.path.exists(os.path.join(out, lab + '.json'))]
    R = {lab: json.load(open(os.path.join(out, lab + '.json'))) for lab in labs}
    crops = os.path.join(CROPS, m['name'].lower())
    L = ['# %s deep inspection - automatic tables\n' % m['name']]
    L.append('Folders checked: %s.\n' % ', '.join(labs))
    L.append('## Pictures\n')
    for lab in labs:
        r = R[lab]
        L.append('- %s: %d pictures, %d hole boxes (%d analysed), belt kept for %d pictures. Notes: %s' % (
            lab, len(r['pictures']), len(r['holes']), sum(1 for hh in r['holes'] if not hh.get('skipped')),
            len(r['belts']), '; '.join(r['notes'][:5]) or '-'))
    # holes, grouped by place
    L.append('\n## Gap-test holes by place (map cells x, height, z; row = z - height)\n')
    groups = []
    sky = {}
    for lab in labs:
        for hh in R[lab]['holes']:
            if hh.get('top_edge') or (hh['kind'] == 'edge_area' and hh['box'][1] == 0):
                # an opening reaching the picture's top edge: at the lower camera angles the sky above the horizon
                # (listed apart, checked by eye from the pictures)
                sky.setdefault(lab, []).append(hh)
                continue
            if hh.get('skipped'):
                continue
            pt, g, best = hole_point(hh)
            item = dict(lab=lab, hh=hh, pt=pt, g=g, best=best)
            for gr in groups:
                if pt is not None and gr['pt'] is not None and abs(gr['pt'][0] - pt[0]) <= 1.6 \
                        and abs(gr['pt'][2] - pt[2]) <= 1.6 and abs(gr['pt'][1] - pt[1]) <= 1.6:
                    gr['items'].append(item)
                    break
                if pt is None and gr['pt'] is None and gr['items'][0]['hh']['shot'] == hh['shot']:
                    gr['items'].append(item)
                    break
            else:
                groups.append(dict(pt=pt, items=[item]))
    groups.sort(key=lambda gr: -max(it['hh']['gap_px'] for it in gr['items']))
    for i, gr in enumerate(groups):
        it0 = max(gr['items'], key=lambda it: it['hh']['gap_px'])
        pt = gr['pt']
        where = ('x %.2f, height %.2f, z %.2f (tile %d, row %d)' % (pt[0], pt[1], pt[2], math.floor(pt[0]),
                                                                    math.floor(pt[2] - pt[1]))) if pt else '?'
        seen = {}
        for it in gr['items']:
            seen.setdefault(it['lab'], []).append('%s %dpx' % (it['hh']['shot'], it['hh']['gap_px']))
        verdicts = sorted(set(s.get('verdict', '?') for it in gr['items'] for s in it['hh']['samples']))
        L.append('### H%d: %s - biggest %d px (%s, %s)\n' % (i + 1, where, it0['hh']['gap_px'], it0['lab'],
                                                             it0['hh']['shot']))
        L.append('- seen in: ' + '; '.join('%s: %s' % (k, ', '.join(v)) for k, v in seen.items()))
        L.append('- not seen in: ' + (', '.join(lab for lab in labs if lab not in seen) or '-'))
        L.append('- mesh verdicts: %s' % ', '.join(verdicts))
        L.append('- text: ' + it0['hh'].get('text', '')[:1200])
        if it0['hh'].get('crop'):
            L.append('- crop: `%s`' % it0['hh']['crop'])
        L.append('')
    L.append('\n## Openings at the top edge of the picture (sky above the horizon at low camera angles)\n')
    for lab in labs:
        v = sky.get(lab, [])
        if v:
            big = max(v, key=lambda hh: hh['gap_px'])
            L.append('- %s: %d on %d pictures, biggest %d px (%s %s)' % (
                lab, len(v), len(set(hh['shot'] for hh in v)), big['gap_px'], big['shot'], big['box']))
        else:
            L.append('- %s: none' % lab)
    # findings: where seen
    L.append('\n## Checker findings: in which pictures each is in view and not covered\n')
    order = sorted(F.values(), key=lambda f: -f['score'])
    os.makedirs(crops, exist_ok=True)
    for f in order[:top]:
        fid = str(f['id'])
        L.append('### F%s: %s %s %s at %s, size %s, visible %.2f, score %.1f' % (
            fid, f['label'], f['check'], f['map'] + ('/' + f['partner_map'] if f.get('partner_map') else ''),
            f['pos'], f['size_text'], f['visible'], f['score']))
        L.append('- ' + f['text'][:600])
        for lab in labs:
            s = R[lab]['seen'].get(fid, [])
            vis = [x for x in s if not x['covered']]
            cov = [x for x in s if x['covered']]
            line = '- %s: in view and not covered on %d pictures%s; covered on %d' % (
                lab, len(vis), (' (' + ', '.join('%s @%d,%d' % (x['pic'], x['px'], x['py']) for x in
                                                 sorted(vis, key=lambda x: x['centre'])[:4]) + ')') if vis else '',
                len(cov))
            if vis:
                b = min(vis, key=lambda x: x['centre'])
                pic = next((p['pic'] for p in R[lab]['pictures'] if p['name'] == b['pic']), None)
                if pic and os.path.exists(pic):
                    size = 240 if '1920' in lab else 320
                    cp = os.path.join(crops, 'F%s_%s_%s_%s_%d_%d.png' % (fid, f['check'], lab, b['pic'], b['px'],
                                                                       b['py']))
                    crop_at(pic, b['px'], b['py'], cp, size)
                    line += '; crop `%s`' % cp
            L.append(line)
        L.append('')
    # belt: the dump is written before the game rounds the belt to 1/512 (voxel_gl.c), so 'off-grid' corners in
    # the dump say nothing; holecheck rounds the belt as the game does before drawing it
    L.append('\n## Belt\n')
    L.append('- belts kept (drawn in the hole and finding checks): ' + ', '.join(
        '%s %d' % (lab, len(R[lab]['belts'])) for lab in labs))
    L.append('\n## Seams (checker)\n')
    for s in G['seams']:
        L.append('- %s' % json.dumps(s))
    L.append('\n## Checker counts for the map\n')
    for chk, c in sorted(G['counts'].items()):
        L.append('- %s: %s' % (chk, c))
    with open(os.path.join(out, 'auto.md'), 'w') as fh:
        fh.write('\n'.join(L) + '\n')
    log('report written: %s' % os.path.join(out, 'auto.md'))


def poi(deep, key, out, pois, size_1080=(480, 360)):
    """close-ups of points of interest (map cells x, height, z) from every folder: per folder the picture where the
    point is nearest the picture's centre (shotpos.py's projection), whether or not something covers it, with
    every point of the list that falls inside the crop marked. Returns {name: {folder: [crop, picture, px, py]}}."""
    m = map_info(deep, key)
    crops = os.path.join(CROPS, m['name'].lower(), 'poi')
    os.makedirs(crops, exist_ok=True)
    res = {}
    for lab in folders(deep):
        fd = os.path.join(deep, lab)
        for nn in batches(fd):
            shots = os.path.join(fd, 'batch%02d' % nn, 'shots')
            if not os.path.isdir(shots):
                continue
            for f in sorted(os.listdir(shots)):
                if not f.endswith('.mvp') or '.gap' in f:
                    continue
                base, M, (bsx, bsz, W, H), origins, pic = shotpos.load_shot(os.path.join(shots, f[:-4]))
                if pic is None or key not in origins:
                    continue
                o = origins[key]
                for name, (x, y, z) in pois.items():
                    q = shotpos.project(M, W, H, x + o[0], y, z + o[1])
                    if q is None or not (0 <= q[0] < W and 0 <= q[1] < H and 0 <= q[2] <= 1):
                        continue
                    d = abs(q[0] / W - 0.5) + abs(q[1] / H - 0.5)
                    cur = res.setdefault(name, {}).get(lab)
                    if cur is None or d < cur[0]:
                        res[name][lab] = (d, pic, q[0], q[1], W, H, M, o)
    out_map = {}
    from PIL import Image, ImageDraw
    for name, per in res.items():
        for lab, (d, pic, px, py, W, H, M, o) in per.items():
            with Image.open(pic) as im:
                im = im.convert('RGB')
                sx, sy = im.size[0] / W, im.size[1] / H
                cw = int(size_1080[0] * im.size[0] / 1920)
                ch = int(size_1080[1] * im.size[0] / 1920)
                cx, cy = px * sx, py * sy
                bx0 = min(max(0, int(cx) - cw // 2), im.size[0] - cw)      # kept inside the picture
                by0 = min(max(0, int(cy) - ch // 2), im.size[1] - ch)
                box = (bx0, by0, bx0 + cw, by0 + ch)
                c = im.crop(box)
                dr = ImageDraw.Draw(c)
                for n2, (x, y, z) in pois.items():
                    q = shotpos.project(M, W, H, x + o[0], y, z + o[1])
                    if q is None:
                        continue
                    qx, qy = q[0] * sx - box[0], q[1] * sy - box[1]
                    if 0 <= qx < cw and 0 <= qy < ch:
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            dr.line([(qx + dx * 10, qy + dy * 10), (qx + dx * 18, qy + dy * 18)],
                                    fill=(255, 0, 255), width=1)
                path = os.path.join(crops, '%s_%s_%s.png' % (name, lab, os.path.basename(pic).rsplit('.', 1)[0]))
                c.save(path)
            out_map.setdefault(name, {})[lab] = [path, os.path.basename(pic), round(cx), round(cy)]
    json.dump(out_map, open(os.path.join(out, 'poi.json'), 'w'), indent=1)
    return out_map


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['folder', 'report', 'loop', 'poi'])
    ap.add_argument('--poi', action='append', nargs=4, metavar=('NAME', 'X', 'Y', 'Z'))
    ap.add_argument('deep')
    ap.add_argument('label', nargs='?')
    ap.add_argument('--map', default='0_28')
    ap.add_argument('--out', default='/home/claude/qa/geom/route113')
    ap.add_argument('--belts', default='/home/claude/qa/geom/tmp/r113belts')
    ap.add_argument('--top', type=int, default=40)
    ap.add_argument('--poll', type=int, default=120)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.cmd == 'folder':
        do_folder(a.deep, a.label, a.map, a.out, a.belts)
    elif a.cmd == 'report':
        report(a.deep, a.map, a.out, a.top)
    elif a.cmd == 'poi':
        r = poi(a.deep, a.map, a.out, {n: (float(x), float(y), float(z)) for n, x, y, z in a.poi})
        for n, per in r.items():
            for lab, v in per.items():
                print(n, lab, v[1], v[2], v[3], v[0])
    else:
        # every folder once it is done (all batches post-processed); report after each; stop when all 6 are done
        while True:
            pending = []
            for lab in ['%s_angle%d' % (s, n) for s in ('1920x1080', '2560x1440') for n in (0, 1, 2)]:
                fd = os.path.join(a.deep, lab)
                j = os.path.join(a.out, lab + '.json')
                if os.path.exists(j):
                    continue
                if os.path.isdir(fd) and folder_done(fd):
                    try:
                        do_folder(a.deep, lab, a.map, a.out, a.belts)
                    except Exception as e:      # noqa: BLE001
                        log('%s failed: %r' % (lab, e))
                        json.dump(dict(label=lab, failed=repr(e), holes=[], seen={}, belts={}, notes=[repr(e)],
                                       pictures=[]), open(j, 'w'))
                    report(a.deep, a.map, a.out, a.top)
                else:
                    pending.append(lab)
            if not pending:
                break
            time.sleep(a.poll)


if __name__ == '__main__':
    main()
