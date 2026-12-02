#!/usr/bin/env python3
"""fillshow.py - where a run-on ground fill (geomcheck's fill_poke) is the front-most surface in real pictures.

usage: fillshow.py DEEPDIR MAP NAME X Y Z [--reach 1.2] [--out DIR]
                   (several spots: repeat NAME X Y Z after MAP)

For every results folder of a deep inspection (tools/qa/deep_map.sh: <size>_angle<N>/batchNN/shots) and every
picture where the spot (map cells x, height, z) is inside the picture, the frame is drawn from the mesh with the
picture's own camera (holecheck.Raster, the game's sample points) in a window round the spot, and the pixels whose
front-most surface is a run-on fill of MAP (geomcheck.fill_triangles' rule: a flat ground square 1, 1.125 or 1.25
tiles across with at least one padded side) lying within `reach` tiles of the spot are counted. Per folder the
picture with the most such pixels is cut out at full resolution, twice side by side: as the game drew it, and with
those pixels outlined in magenta. 0 pixels in every picture of a folder = the fill does not show from that folder's
camera angle / picture size at these stops.
Writes OUT/fill_<NAME>_<folder>_<picture>.png and OUT/fillshow.json.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import holecheck  # noqa: E402
import qabatch  # noqa: E402
import deepcheck  # noqa: E402


def fill_mask(sc, key):
    P = sc.P
    names = [s[1] for s in sc.sources]
    layers = [s[2] for s in sc.sources]
    own = np.array([names[i] == key and str(layers[i]).startswith('page') for i in sc.src])
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    L = np.linalg.norm(n, axis=1)
    flat = (L > 0) & (np.abs(n[:, 0]) < 1e-9 * np.maximum(L, 1)) & (np.abs(n[:, 2]) < 1e-9 * np.maximum(L, 1))
    ex = P[:, :, 0].max(1) - P[:, :, 0].min(1)
    ez = P[:, :, 2].max(1) - P[:, :, 2].min(1)
    pad = lambda e: (np.abs(e - 1.125) < 1e-3) | (np.abs(e - 1.25) < 1e-3)    # noqa: E731
    ok1 = lambda e: (np.abs(e - 1.0) < 1e-3) | pad(e)    # noqa: E731
    return own & flat & ok1(ex) & ok1(ez) & (pad(ex) | pad(ez))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deep')
    ap.add_argument('map')
    ap.add_argument('spots', nargs='+')
    ap.add_argument('--reach', type=float, default=1.2)
    ap.add_argument('--win', type=int, nargs=2, default=(60, 45), help='half size of the drawn window at 1080')
    ap.add_argument('--rim', type=float, default=0.85, help='only pictures where the spot is inside this share of '
                    'the picture (1 = anywhere)')
    ap.add_argument('--out', default='/home/claude/qa/geom/crops/route113/fill')
    ap.add_argument('--tmp', default='/home/claude/qa/geom/tmp')
    a = ap.parse_args()
    spots = {}
    for i in range(0, len(a.spots), 4):
        spots[a.spots[i]] = tuple(float(v) for v in a.spots[i + 1:i + 4])
    os.makedirs(a.out, exist_ok=True)
    alpha = holecheck.load_tree_alpha(qabatch.REPO)
    result = {}
    for lab in deepcheck.folders(a.deep):
        fd = os.path.join(a.deep, lab)
        for nn in deepcheck.batches(fd):
            B = os.path.join(fd, 'batch%02d' % nn)
            if not os.path.exists(os.path.join(B, 'post.done')):
                continue
            tmp = tempfile.mkdtemp(prefix='fill_', dir=a.tmp)
            try:
                dump = qabatch.unpack(os.path.join(B, 'dump.tar.xz'), tmp)
                shots = os.path.join(B, 'shots')
                for f in sorted(os.listdir(shots)):
                    if not f.endswith('.mvp') or '.gap' in f:
                        continue
                    name = f[:-4]
                    fr = holecheck.load_frame(shots, name)
                    if fr['pic'] is None or a.map not in fr['origins']:
                        continue
                    kb = os.path.join('/home/claude/qa/geom/tmp/r113belts', lab, name + '.belt')
                    if fr['belt'] is None and os.path.exists(kb):
                        fr['belt'] = kb
                    o = fr['origins'][a.map]
                    from PIL import Image
                    with Image.open(fr['pic']) as im:
                        SW, SH = im.size
                    inview = {}
                    for sn, (x, y, z) in spots.items():
                        p = np.array([x + o[0], y, z + o[1], 1.0]) @ fr['M'].T
                        if p[3] <= 0:
                            continue
                        nx, ny, nz = p[:3] / p[3]
                        if -a.rim < nx < a.rim and -a.rim < ny < a.rim and -1 < nz < 1:
                            inview[sn] = ((nx + 1) / 2 * SW, (ny + 1) / 2 * SH)
                    if not inview:
                        continue
                    sc = holecheck.Scene(dump, fr)
                    R = holecheck.Raster(sc, fr, SW, SH, alpha)
                    fm = fill_mask(sc, a.map)
                    cen = sc.P.mean(1)
                    k = R.sub
                    hw, hh = int(a.win[0] * SW / 1920), int(a.win[1] * SW / 1920)      # drawn window (half size)
                    cw, ch = int(130 * SW / 1920), int(100 * SW / 1920)                # close-up (half size)
                    for sn, (px, py) in inview.items():
                        x, y, z = spots[sn]
                        near = fm & (np.abs(cen[:, 0] - (x + o[0])) <= a.reach) & \
                            (np.abs(cen[:, 2] - (z + o[1])) <= a.reach) & (np.abs(cen[:, 1] - y) <= 0.5)
                        x0, y0 = max(0, int(px) - hw), max(0, int(py) - hh)
                        x1, y1 = min(SW - 1, int(px) + hw), min(SH - 1, int(py) + hh)
                        r = R.render(x0, y0, x1, y1)
                        ids = r['id']
                        hit = np.zeros(ids.shape, bool)
                        okid = ids >= 0
                        hit[okid] = near[ids[okid]]
                        pix = hit.reshape(hit.shape[0] // k, k, hit.shape[1] // k, k).mean(axis=(1, 3)) >= 0.5
                        cnt = int(pix.sum())
                        rec = result.setdefault(sn, {}).setdefault(lab, dict(pictures=0, with_pixels=0, best=None))
                        rec['pictures'] += 1
                        if cnt:
                            rec['with_pixels'] += 1
                        if rec['best'] is None or cnt > rec['best'][1]:
                            rec['best'] = [name, cnt, [x0, y0, x1, y1], fr['pic']]
                            if cnt:
                                cx0 = min(max(0, int(px) - cw), SW - 2 * cw)
                                cy0 = min(max(0, int(py) - ch), SH - 2 * ch)
                                with Image.open(fr['pic']) as im:
                                    c = im.convert('RGB').crop((cx0, cy0, cx0 + 2 * cw, cy0 + 2 * ch))
                                m = c.copy()
                                px_ = m.load()
                                edge = pix & ~(np.roll(pix, 1, 0) & np.roll(pix, -1, 0) & np.roll(pix, 1, 1)
                                               & np.roll(pix, -1, 1))
                                for yy, xx in zip(*np.nonzero(edge)):
                                    qx, qy = int(xx) + x0 - cx0, int(yy) + y0 - cy0
                                    if 0 <= qx < m.width and 0 <= qy < m.height:
                                        px_[qx, qy] = (255, 0, 255)
                                side = Image.new('RGB', (c.width * 2 + 8, c.height), (255, 255, 255))
                                side.paste(c, (0, 0))
                                side.paste(m, (c.width + 8, 0))
                                path = os.path.join(a.out, 'fill_%s_%s_%s.png' % (sn, lab, name))
                                side.save(path)
                                rec['best'].append(path)
                    del R, sc
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
            qabatch.log('%s batch%02d done' % (lab, nn))
    json.dump(result, open(os.path.join(a.out, 'fillshow.json'), 'w'), indent=1)
    for sn, per in result.items():
        for lab, rec in per.items():
            print(sn, lab, 'pictures', rec['pictures'], 'with fill pixels', rec['with_pixels'], 'best', rec['best'][:2],
                  rec['best'][4] if len(rec['best']) > 4 else '')


if __name__ == '__main__':
    main()
