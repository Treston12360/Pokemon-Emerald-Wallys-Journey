#!/usr/bin/env python3
"""holelist.py NN [NN...] - print the analysed gap-test holes of batch results (OUT/batchNN.json), short form."""
import json
import sys

OUT = '/home/claude/qa/geom'
for a in sys.argv[1:]:
    js = json.load(open('%s/batch%02d.json' % (OUT, int(a))))
    sk = sum(1 for h in js['holes'] if h.get('skipped'))
    print('== batch', a, ', '.join(js['home_names'].values())[:300], '| skipped big edge areas:', sk, '|', js['notes'][:3])
    for h in js['holes']:
        if h.get('skipped'):
            continue
        v = ','.join(sorted(set(s.get('verdict', '?') for s in h['samples'])))
        print('- %s %s %s %d px [%s] %s' % (h['shot'], h['kind'], h['box'], h['gap_px'], v, h['text'][:420]))
