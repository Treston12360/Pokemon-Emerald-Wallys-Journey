#!/usr/bin/env python3
"""cmpshow.py NN [NN ...] - short form of cmp1440.py results: new (>= 5 px) and gone (>= 5 px) openings per batch."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cmp1440  # noqa: E402

OUT = '/home/claude/qa/geom/res1440'
for a in sys.argv[1:]:
    p = os.path.join(OUT, 'batch%02d.json' % int(a))
    if not os.path.exists(p):
        print('batch', a, 'not yet')
        continue
    r = json.load(open(p))
    print('== batch %s: matched %d, new %d, gone %d %s' % (a, len(r['matched']), len(r['new']), len(r['gone']),
                                                         r.get('failed', '')))
    for n in sorted(r['new'], key=lambda x: -x['gap_px']):
        if n['gap_px'] >= 5:
            print('  NEW %s %s %s %dpx | %s | %s' % (n['shot'], n['kind'], n['box'], n['gap_px'],
                                                   n.get('text', '')[:330], cmp1440.describe_new(n)[:200]))
    for g in sorted(r['gone'], key=lambda x: -x['px_1080']):
        if g['px_1080'] >= 5:
            print('  GONE %s %s %dpx at 1080 (mesh %s) at1440 %s' % (g['shot'], g['kind'], g['px_1080'], g['mesh_1080'],
                                                               g.get('at_1440')))
    big = [(m['shot'], m['px'], m['px_1080']) for m in r['matched'] if m['px'] >= 50]
    if big:
        print('  matched >= 50 px:', big)
