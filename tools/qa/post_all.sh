#!/bin/bash
# Project QA: checks run on finished batches (RESULTS/batchNN/finished) that have not had them yet:
# imgcheck.py (picture suspicions), trace_holes.py (holes -> map tiles), then the far-ring meshes of pictures
# without holes are deleted. Safe to run again: done batches have post.done.
# usage: post_all.sh RESULTS_DIR
HERE=$(cd "$(dirname "$0")" && pwd)
for b in "$1"/batch*/; do
  b=${b%/}; [ -e "$b/finished" ] || continue; [ -e "$b/post.done" ] && continue
  python3 "$HERE/imgcheck.py" "$b/shots" "$b/pictures.json"
  [ -e "$b/gaps.json" ] && [ -e "$b/dump.tar.xz" ] && python3 "$HERE/trace_holes.py" "$b"
  python3 - "$b" <<'PY'
import glob, json, os, sys
b = sys.argv[1]
g = json.load(open(os.path.join(b, 'gaps.json'))) if os.path.exists(os.path.join(b, 'gaps.json')) else {}
for f in glob.glob(os.path.join(b, 'shots', '*.belt')):
    name = os.path.basename(f)[:-5]
    v = g.get(name, {})
    if name.endswith('.mvp') or not (v.get('hole_count') or any(e[0] >= 200 for e in v.get('edge_areas', []))):
        os.remove(f)
PY
  touch "$b/post.done"; echo "post $(basename $b) done"
done
