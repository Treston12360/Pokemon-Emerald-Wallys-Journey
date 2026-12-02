#!/usr/bin/env python3
"""qamulti.py - Project QA: run qabatch's per-batch check over a whole results folder of small batches (e.g. the
Battle Frontier rooms re-run one room per batch) and merge them into one flat result file.

usage: qamulti.py RES PLAN WORKDIR OUTSTEM [--batches 00-23]

  RES      results folder (RES/batchNN with 'finished')
  PLAN     its plan folder (batchNN.txt, presets.json)
  WORKDIR  where each batchNN.json/.md and the crops go (kept apart from the main pass's /home/claude/qa/geom)
  OUTSTEM  merged result: OUTSTEM.json (same flat format as batchNN.json, with 'batch' = list of batches) and
           OUTSTEM.md
A batch is redone only when its 'finished' file is newer than its result.
"""
import argparse
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import qabatch  # noqa: E402


def rng(s):
    out = []
    for part in s.split(','):
        if '-' in part:
            lo, hi = part.split('-')
            out += list(range(int(lo), int(hi) + 1))
        elif part.strip():
            out.append(int(part))
    return out


def merge(work, nns, stem, res):
    M = dict(label=os.path.basename(stem), batch=[], home_maps=[], home_names={}, findings=[], counts={}, vis_counts={}, holes=[], unrated=[],
             seams=[], notes=[], seconds=0.0)
    for nn in nns:
        p = os.path.join(work, 'batch%02d.json' % nn)
        if not os.path.exists(p):
            M['notes'].append('batch%02d: no result' % nn)
            continue
        js = json.load(open(p))
        M['batch'].append(nn)
        for k in js.get('home_maps', []):
            if k not in M['home_maps']:
                M['home_maps'].append(k)
        M['home_names'].update(js.get('home_names', {}))
        for f in js.get('findings', []):
            f['batch'] = nn
            M['findings'].append(f)
        M['counts'].update(js.get('counts', {}))
        M['vis_counts'].update(js.get('vis_counts', {}))
        for h in js.get('holes', []):
            h['batch'] = nn
            M['holes'].append(h)
        M['unrated'] += js.get('unrated', [])[:20]
        M['seams'] += js.get('seams', [])
        M['notes'] += ['batch%02d: %s' % (nn, n) for n in js.get('notes', [])]
        M['seconds'] += js.get('seconds', 0.0)
        g = os.path.join(res, 'batch%02d' % nn, 'gaps.json')
        if os.path.exists(g):
            pics = json.load(open(g))
            if not pics:
                M['notes'].append('batch%02d: no picture at all (the game made no screenshot)' % nn)
    M['findings'].sort(key=lambda f: -f['score'])
    with open(stem + '.json', 'w') as fh:
        json.dump(M, fh, indent=0)
    M2 = dict(M)
    M2['batch'] = 0
    qabatch.write_batch_md(M2, stem + '.md')
    # first line: say which batches
    txt = open(stem + '.md').read().replace('# Geometry check, batch 00\n',
                                            '# Geometry check, %s (batches %s)\n'
                                            % (os.path.basename(stem), ', '.join('%02d' % n for n in M['batch'])), 1)
    with open(stem + '.md', 'w') as fh:
        fh.write(txt)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('res')
    ap.add_argument('plan')
    ap.add_argument('work')
    ap.add_argument('stem')
    ap.add_argument('--batches', default='00-23')
    a = ap.parse_args()
    nns = rng(a.batches)
    os.makedirs(os.path.join(a.work, 'tmp'), exist_ok=True)
    for nn in nns:
        B = os.path.join(a.res, 'batch%02d' % nn)
        fin = os.path.join(B, 'finished')
        j = os.path.join(a.work, 'batch%02d.json' % nn)
        if not os.path.exists(fin):
            qabatch.log('batch%02d not finished, skipped' % nn)
            continue
        if os.path.exists(j) and os.path.getmtime(j) > os.path.getmtime(fin):
            continue
        try:
            qabatch.do_batch(nn, a.res, a.plan, a.work)
        except Exception:      # noqa: BLE001
            msg = 'batch%02d failed: %s' % (nn, traceback.format_exc().strip().splitlines()[-1])
            qabatch.log(msg)
            with open(j, 'w') as fh:
                json.dump(dict(batch=nn, home_maps=[], home_names={}, findings=[], counts={}, holes=[],
                               notes=[msg], failed=True), fh)
    merge(a.work, nns, a.stem, a.res)
    qabatch.log('merged into %s.json/.md' % a.stem)


if __name__ == '__main__':
    main()
