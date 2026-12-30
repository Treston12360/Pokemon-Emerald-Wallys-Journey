#!/bin/bash
# The rocks of the sea routes whose heights were a whole level off their own drawing, set right with cliff_levels.py (only squares
# 16 px or more off and those round them; edges shared with another map stay): a rock's back row flat on the sea ("blue line
# persists"), a cliff two levels high that is drawn one ("needs fixed on its height"), a corner cut off ("its like cut off some of
# the corner of the rock"). Project QA Change 14. For after relief.bin was made anew: sea_rock_levels.sh [RELIEF.bin]
cd "$(dirname "$0")/../.." && R=${1:-pc_data/voxel/relief.bin}
run() { python3 tools/voxel3ds/cliff_levels.py "$R" "$@" --where 16 --out "$R" | tail -1 | sed "s/^/$1: /"; }
#   (Route 125: the terrace at (9,37) lacks its rim in the drawing)
run Route124 --keep 0,79,79,79 --keep 0,0,0,79 --keep 79,0,79,79
run Route125 --as 9,37,06C --keep 0,0,0,39 --keep 0,39,79,39
run Route127 --keep 0,0,79,0 --keep 0,79,79,79 --keep 0,0,0,79
run Route128 --keep 0,0,119,0 --keep 0,39,119,39 --keep 119,0,119,39
run Route129 --keep 0,0,79,0 --keep 0,0,0,39
for m in Route130 Route132 Route133 Route134; do run $m --keep 0,0,0,39 --keep 79,0,79,39; done
