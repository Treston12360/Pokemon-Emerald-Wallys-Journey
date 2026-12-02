#!/bin/bash
# Project QA: run every batch body in PLAN_DIR (from plan_presets.py) through the real game, one after another,
# and process each batch as soon as it ends (so the disk never fills):
#   - gapcheck.py: holes in the gap-test pictures (then the 6 MB gap pictures are deleted)
#   - the normal pictures are kept full size (1920x1080) as high-quality JPEG; PNG kept for pictures with holes
#   - imgcheck.py: SUSPECTED picture problems (blown-out light, enclosed black, flat untextured areas)
#   - the 3D mesh dumps are packed (xz) for the geometry checker
# usage: run_all.sh EXE PLAN_DIR RESULTS_DIR [WxH] [FIRST_BATCH]
# QA_KEEP_PICTURES=0: keep only pictures with gaps (e.g. the 2560x1440 gap pass); QA_DUMP=0: no mesh dump kept.
# A batch already finished (RESULTS_DIR/batchNN/finished) is skipped, so the loop can be restarted.
set -u
EXE=$(readlink -f "$1"); PLAN=$(readlink -f "$2"); RES=$3; SIZE=${4:-1920x1080}; FIRST=${5:-0}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$RES"; RES=$(readlink -f "$RES")
for body in "$PLAN"/batch*.txt; do
  b=$(basename "$body" .txt); n=${b#batch}
  [ $((10#$n)) -lt "$FIRST" ] && continue
  [ -e "$RES/$b/finished" ] && continue
  echo "$(date '+%H:%M:%S') $b start" >> "$RES/progress.log"
  QA_TIMEOUT=${QA_TIMEOUT:-2400} "$HERE/run3d.sh" "$EXE" "$RES/$b" "$body" "$SIZE" > "$RES/$b.run.txt" 2>&1
  cd "$RES/$b"
  python3 "$HERE/gapcheck.py" shots gaps.json >> "$RES/$b.run.txt" 2>&1
  python3 - <<'EOF' >> "$RES/$b.run.txt" 2>&1
import glob, json, os
from PIL import Image
g = json.load(open('gaps.json')) if os.path.exists('gaps.json') else {}
for p in glob.glob('shots/*.png'):
    base = os.path.basename(p)[:-4]
    if '.hole' in base or '.edge' in base:
        continue
    if g.get(base, {}).get('hole_count') or any(e[0] >= 200 for e in g.get(base, {}).get('edge_areas', [])):
        continue                      # keep the PNG of pictures with holes
    if os.environ.get('QA_KEEP_PICTURES', '1') == '1':
        Image.open(p).convert('RGB').save(p[:-4] + '.jpg', quality=93, subsampling=0)
    os.remove(p)
    for extra in ('.belt',):          # the far ring's mesh is only kept for pictures with holes
        if os.path.exists(p[:-4] + extra):
            os.remove(p[:-4] + extra)
EOF
  python3 "$HERE/imgcheck.py" shots pictures.json >> "$RES/$b.run.txt" 2>&1
  if [ "${QA_DUMP:-1}" = 1 ]; then [ -d dump ] && tar -cJf dump.tar.xz dump && rm -rf dump; else rm -rf dump; fi
  cd - >/dev/null
  touch "$RES/$b/finished"
  echo "$(date '+%H:%M:%S') $b done: $(ls "$RES/$b/shots" | grep -c '\.jpg$\|[0-9]\.png$') pictures, $(grep -h 'pictures,' "$RES/$b.run.txt" | tail -1), $(tail -1 "$RES/$b/out.log"); free $(df -h / | awk 'NR==2{print $4}')" >> "$RES/progress.log"
  [ -e "$RES/STOP" ] && break
done
echo "$(date '+%H:%M:%S') all batches done" >> "$RES/progress.log"
