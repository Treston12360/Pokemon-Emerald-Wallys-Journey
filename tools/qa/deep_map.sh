#!/bin/bash
# Project QA: deep inspection of one or more maps - dense stops (every 10 tiles across, 5 down), at Brennan's two
# gap-test sizes (1920x1080, 2560x1440) and all three Options camera angles (Top 40, Angled 32, Low 26 degrees:
# cameraAngle=0/1/2 in the cfg). Each combination is a run_all.sh results folder.
# usage: deep_map.sh EXE MAPS(comma) RESULTS_DIR
set -u
EXE=$1; MAPS=$2; OUT=$(readlink -f "$3")
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd)
CFG=${QA_CFG:-/home/claude/wjwork/cx/bren.cfg}
mkdir -p "$OUT"
(cd "$REPO" && python3 "$HERE/plan_presets.py" "$OUT/plan" --maps "$MAPS" --dx 10 --dz 5 --batch 60) > "$OUT/plan.txt"
for size in 1920x1080 2560x1440; do
  for angle in 0 1 2; do
    d="$OUT/${size}_angle$angle"
    [ -e "$d/progress.log" ] && grep -q "all batches done" "$d/progress.log" && continue
    grep -vi '^tandem' "$CFG" | sed "s/^cameraAngle=.*/cameraAngle=$angle/" > "$OUT/angle$angle.cfg"
    QA_CFG="$OUT/angle$angle.cfg" "$HERE/run_all.sh" "$EXE" "$OUT/plan" "$d" "$size"
    "$HERE/post_all.sh" "$d" > /dev/null 2>&1
  done
done
echo "deep done $(date +%T)" >> "$OUT/progress.log"
