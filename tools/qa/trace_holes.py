#!/usr/bin/env python3
"""usage: trace_holes.py BATCH_DIR

Project QA: for each hole found by gapcheck.py (BATCH_DIR/gaps.json), find which 3D faces are drawn round it, so the
hole can be put on a map tile. Uses tools/pc/gapscan/pick.py with the batch's mesh dump (dump.tar.xz, unpacked to a
temporary folder), the picture's camera matrix (NAME.mvp, NAME.mvp.origins) and the far background ring's mesh
(NAME.belt) when saved. Writes BATCH_DIR/holes_traced.json:
{shot: [{hole: [px,x0,y0,x1,y1], near: [[source, cell_x, cell_z, px_distance], ...]}]}
'source' is <group>_<num>.<layer> (a map's terrain page, trees or models) or 'belt' (the background ring past the
maps' edges). The nearest faces to a hole are the ones whose edges leave it open."""
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

B = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
PICK = os.path.join(HERE, '..', 'pc', 'gapscan', 'pick.py')
gaps = json.load(open(os.path.join(B, 'gaps.json')))
todo = {k: v for k, v in gaps.items() if v.get('hole_count') or any(200 <= e[0] < 60000 for e in v.get('edge_areas', []))}
out = {}
if todo:
    tmp = tempfile.mkdtemp(prefix='qatrace')
    try:
        with tarfile.open(os.path.join(B, 'dump.tar.xz')) as t:
            t.extractall(tmp, filter="data")
        dump = os.path.join(tmp, 'dump')
        for shot, v in todo.items():
            mvp = os.path.join(B, 'shots', shot + '.mvp')
            if not os.path.exists(mvp):
                continue
            belt = os.path.join(B, 'shots', shot + '.belt')
            pic = [os.path.join(B, 'shots', shot + e) for e in ('.png', '.jpg') if os.path.exists(os.path.join(B, 'shots', shot + e))]
            from PIL import Image
            sw, sh = Image.open(pic[0]).size if pic else (1920, 1080)
            res = []
            for h in v['holes'][:3] + [e for e in v.get('edge_areas', [])[:1] if 200 <= e[0] < 60000]:
                px, py = (h[1] + h[3]) / 2, (h[2] + h[4]) / 2
                r = max(8, (h[3] - h[1]) / 2 + 6, (h[4] - h[2]) / 2 + 6)
                cmd = ['python3', PICK, dump, mvp] + ([belt] if os.path.exists(belt) else []) + \
                      ['%.1f' % px, '%.1f' % py, '%.1f' % r, str(sw), str(sh)]
                txt = subprocess.run(cmd, capture_output=True, text=True, timeout=600).stdout
                near, seen = [], set()
                for line in txt.splitlines():
                    m = re.match(r'(\S+)\s+cell\s+(-?\d+),\s*(-?\d+)\s+px-dist\s+([\d.]+)', line)
                    if m and (m.group(1), m.group(2), m.group(3)) not in seen:
                        seen.add((m.group(1), m.group(2), m.group(3)))
                        near.append([m.group(1), int(m.group(2)), int(m.group(3)), float(m.group(4))])
                    if len(near) >= 6:
                        break
                res.append({'hole': h, 'near': near, 'belt_saved': os.path.exists(belt)})
            out[shot] = res
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
json.dump(out, open(os.path.join(B, 'holes_traced.json'), 'w'), indent=0)
print('%d pictures with holes traced' % len(out))
