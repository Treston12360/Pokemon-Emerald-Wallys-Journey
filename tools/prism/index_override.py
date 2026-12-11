#!/usr/bin/env python3
# Project Prism: put an override folder's index lines in place of the same stems' lines in INDEX (bw_fetch.sh).
# usage: index_override.py INDEX OVERRIDE_INDEX
import sys
idx, over = sys.argv[1], sys.argv[2]
new = {l.split()[0]: l.rstrip('\n') for l in open(over) if l.strip()}
lines = [l.rstrip('\n') for l in open(idx) if l.strip() and l.split()[0] not in new]
open(idx, 'w').write('\n'.join(sorted(lines + list(new.values()))) + '\n')
