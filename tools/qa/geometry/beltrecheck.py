#!/usr/bin/env python3
"""beltrecheck.py - re-check the 1080 gap-test holes whose explanation involves the belt, with the belt rounded to
1/512 the way the game draws it.

The game writes the belt dump (WJPC_DUMP_BELT) before MeshSetQuantised rounds its corners (voxel_gl.c), and the
first pass's hole explanations drew the belt as dumped. holecheck.py now rounds it (BELT_QUANTISE). This redoes
every analysed sample box of those holes (from OUT/batchNN.json) and reports where the verdict or the measured gap
changed. usage: beltrecheck.py [--res /home/claude/qa/res1080] [--out /home/claude/qa/geom]
Writes OUT/belt_recheck.json and OUT/belt_recheck.md.
"""
import argparse
import glob
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import holecheck  # noqa: E402
import qabatch  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--res', default='/home/claude/qa/res1080')
    ap.add_argument('--out', default='/home/claude/qa/geom')
    a = ap.parse_args()
    alpha = holecheck.load_tree_alpha(qabatch.REPO)
    rows = []
    for p in sorted(glob.glob(os.path.join(a.out, 'batch[0-9][0-9].json'))):
        j = json.load(open(p))
        todo = [h for h in j.get('holes', []) if not h.get('skipped')
                and 'belt' in json.dumps([[s.get('gap'), s.get('border')] for s in h['samples']])]
        if not todo:
            continue
        nn = j['batch']
        B = os.path.join(a.res, 'batch%02d' % nn)
        tmp = tempfile.mkdtemp(prefix='belt%02d_' % nn, dir=os.path.join(a.out, 'tmp'))
        try:
            dump = qabatch.unpack(os.path.join(B, 'dump.tar.xz'), tmp)
            cache = {}
            for h in todo:
                if h['shot'] not in cache:
                    fr = holecheck.load_frame(os.path.join(B, 'shots'), h['shot'])
                    from PIL import Image
                    with Image.open(fr['pic']) as im:
                        SW, SH = im.size
                    sc = holecheck.Scene(dump, fr)
                    cache = {h['shot']: (sc, holecheck.Raster(sc, fr, SW, SH, alpha))}
                sc, R = cache[h['shot']]
                for s in h['samples']:
                    if 'box' not in s:
                        continue
                    keep = R.sub
                    if s.get('fine_sampling'):
                        R.sub = 8
                    try:
                        n = holecheck.analyse_hole(R, sc, tuple(int(v) for v in s['box']), h['home'] or j['home_maps'][0],
                                                   pad=3 if s.get('fine_sampling') else 6)
                    finally:
                        R.sub = keep
                    og, ng = s.get('gap') or {}, n.get('gap') or {}
                    rows.append(dict(batch=nn, shot=h['shot'], kind=h['kind'], box=h['box'], px=h['gap_px'],
                                     sample_box=s['box'], old_verdict=s.get('verdict'), new_verdict=n.get('verdict'),
                                     old_empty=s.get('empty_samples'), new_empty=n.get('empty_samples'),
                                     old_width=og.get('width'), new_width=ng.get('width'),
                                     new_a=(ng.get('a') or {}).get('where'), new_b=(ng.get('b') or {}).get('where'),
                                     new_a_point=ng.get('a_point_home'), new_b_point=ng.get('b_point_home')))
            qabatch.log('batch%02d: %d belt holes rechecked' % (nn, len(todo)))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    json.dump(rows, open(os.path.join(a.out, 'belt_recheck.json'), 'w'), indent=0)
    ch = [r for r in rows if r['old_verdict'] != r['new_verdict']
          or (r['old_width'] is not None and r['new_width'] is not None and abs(r['old_width'] - r['new_width']) > 0.003)]
    L = ['# Belt holes re-checked with the belt rounded as the game draws it\n',
         '%d sample boxes of %d holes re-checked; %d changed (verdict, or nearest-edge gap by more than 0.003 tile).\n'
         % (len(rows), len(set((r['batch'], r['shot'], tuple(r['box'])) for r in rows)), len(ch))]
    for r in ch:
        L.append('- batch %02d %s %s %s (%d px): %s -> %s, empty samples %s -> %s, gap %s -> %s (%s / %s)' % (
            r['batch'], r['shot'], r['kind'], r['box'], r['px'], r['old_verdict'], r['new_verdict'], r['old_empty'],
            r['new_empty'], r['old_width'], r['new_width'], r['new_a'], r['new_b']))
    open(os.path.join(a.out, 'belt_recheck.md'), 'w').write('\n'.join(L) + '\n')
    qabatch.log('done: %d changed' % len(ch))


if __name__ == '__main__':
    main()
