#!/usr/bin/env python3
"""meshholes.py - look for holes in the drawn shapes themselves, independent of the gap test.

usage: meshholes.py DEEPDIR [--step 4] [--belts /home/claude/qa/geom/tmp/r113belts] [--out OUT.json]

For every picture of a deep inspection (tools/qa/deep_map.sh results), the whole frame is drawn from the mesh dump
with the picture's own camera, one sample per STEP x STEP picture pixels, and the empty areas that do not touch the
picture's border (enclosed: not the sky round the scene) are listed. Each is compared with the gap test's openings
of that picture (gaps.json). An enclosed empty area the gap test did not report is either covered in the game by
something not in the dump (belt trees, people, objects) or missed by the gap test: it is listed with what borders
it, for a look. Openings narrower than about STEP pixels can be missed by this coarse drawing.
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

import numpy as np
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import holecheck  # noqa: E402
import qabatch  # noqa: E402
import deepcheck  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deep')
    ap.add_argument('--step', type=int, default=4)
    ap.add_argument('--belts', default='/home/claude/qa/geom/tmp/r113belts')
    ap.add_argument('--folders', default='')
    ap.add_argument('--out', default='/home/claude/qa/geom/route113/meshholes.json')
    a = ap.parse_args()
    alpha = holecheck.load_tree_alpha(qabatch.REPO)
    res = json.load(open(a.out)) if os.path.exists(a.out) else {}
    labs = [x for x in a.folders.split(',') if x] or deepcheck.folders(a.deep)
    for lab in labs:
        if lab in res and res[lab].get('done'):
            continue
        fd = os.path.join(a.deep, lab)
        out = res.setdefault(lab, dict(pictures={}, done=False))
        for nn in deepcheck.batches(fd):
            B = os.path.join(fd, 'batch%02d' % nn)
            gaps = json.load(open(os.path.join(B, 'gaps.json')))
            tmp = tempfile.mkdtemp(prefix='mh_', dir='/home/claude/qa/geom/tmp')
            try:
                dump = qabatch.unpack(os.path.join(B, 'dump.tar.xz'), tmp)
                shots = os.path.join(B, 'shots')
                for f in sorted(os.listdir(shots)):
                    if not f.endswith('.mvp') or '.gap' in f:
                        continue
                    name = f[:-4]
                    if name in out['pictures']:
                        continue
                    fr = holecheck.load_frame(shots, name)
                    kb = os.path.join(a.belts, lab, name + '.belt')
                    if fr['belt'] is None and os.path.exists(kb):
                        fr['belt'] = kb
                    if fr['pic'] is None:
                        continue
                    from PIL import Image
                    with Image.open(fr['pic']) as im:
                        SW, SH = im.size
                    W, H = SW // a.step, SH // a.step
                    sc = holecheck.Scene(dump, fr)
                    R = holecheck.Raster(sc, fr, W, H, alpha)
                    R.sub = 1
                    r = R.render(0, 0, W - 1, H - 1)
                    empty = ~np.isfinite(r['depth'])
                    lab_, n = ndimage.label(empty)
                    border = set(np.unique(np.concatenate([lab_[0], lab_[-1], lab_[:, 0], lab_[:, -1]]))) - {0}
                    g = gaps.get(name, {})
                    known = [b[1:5] for b in g.get('holes', [])] + [b[1:5] for b in g.get('edge_areas', [])]
                    found = []
                    for i, sl in enumerate(ndimage.find_objects(lab_), 1):
                        if i in border:
                            continue
                        size = int((lab_[sl] == i).sum())
                        box = [sl[1].start * a.step, sl[0].start * a.step, sl[1].stop * a.step, sl[0].stop * a.step]
                        hit = any(not (box[2] + 8 < k[0] or k[2] + 8 < box[0] or box[3] + 8 < k[1] or k[3] + 8 < box[1])
                                  for k in known)
                        # what borders it
                        m = lab_ == i
                        grow = ndimage.binary_dilation(m, iterations=1) & ~m
                        ids = r['id'][grow]
                        srcs = sorted(set(sc.sources[sc.src[t]][0] for t in ids[ids >= 0]))
                        found.append(dict(box=box, samples=size, approx_px=size * a.step * a.step, in_gap_test=hit,
                                          bordered_by=srcs[:6]))
                    out['pictures'][name] = dict(belt=bool(fr['belt']), enclosed=found)
                    del R, sc
                    json.dump(res, open(a.out, 'w'), indent=0)
            finally:
                shutil.rmtree(tmp, ignore_errors=True)
        out['done'] = True
        json.dump(res, open(a.out, 'w'), indent=0)
        tot = [e for p in out['pictures'].values() for e in p['enclosed']]
        qabatch.log('%s: %d pictures, %d enclosed empty areas, %d not in the gap test' % (
            lab, len(out['pictures']), len(tot), sum(1 for e in tot if not e['in_gap_test'])))


def sky_like(px):
    """the clear colour as the game shows it on these maps (sampled in confirmed holes: about (128-145, 164-181,
    183-200), lighter or darker with the picture's light)"""
    r, g, b = px[..., 0].astype(int), px[..., 1].astype(int), px[..., 2].astype(int)
    return (b >= 160) & (b <= 225) & (g >= 140) & (g <= 205) & (r >= 105) & (r <= 170) & (b - r >= 30) & (g - r >= 20)


def classify(path, deep):
    """for each enclosed empty area: how many picture pixels in its box show the sky colour (seen in the game)"""
    from PIL import Image
    res = json.load(open(path))
    for lab, out in res.items():
        fd = os.path.join(deep, lab)
        for name, v in out['pictures'].items():
            pic = None
            for b in deepcheck.batches(fd):
                for ext in ('.png', '.jpg'):
                    q = os.path.join(fd, 'batch%02d' % b, 'shots', name + ext)
                    if os.path.exists(q):
                        pic = q
            if pic is None:
                continue
            im = np.asarray(Image.open(pic).convert('RGB'))
            for e in v['enclosed']:
                x0, y0, x1, y1 = e['box']
                e['sky_px'] = int(sky_like(im[y0:y1, x0:x1]).sum())
    json.dump(res, open(path, 'w'), indent=0)
    for lab, out in res.items():
        tot = [e for p in out['pictures'].values() for e in p['enclosed']]
        miss = [e for e in tot if not e['in_gap_test']]
        print('%s: %d enclosed, %d not in the gap test, of which %d show sky in the picture (%d sky px in all)' % (
            lab, len(tot), len(miss), sum(1 for e in miss if e.get('sky_px', 0) > 0),
            sum(e.get('sky_px', 0) for e in miss)))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'classify':
        classify(sys.argv[2], sys.argv[3])
    else:
        main()
