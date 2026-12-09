#!/bin/bash
# Kanto visual audit: shoot one picture per map, in chunks of 15 maps per game run.
# usage: audit_lane.sh LANE_DIR FROM TO [MODE]   (indices into audit_maps.json; MODE 1 = 3D (default), 0 = 2D)
# LANE_DIR holds WallysJourney.exe (+ DLLs, voxel/, cfg), the test save g.sav and run_lane.sh (see README).
# Maps already shot (PICS/aNNN.png) are skipped, so a lane can be re-run to fill gaps or retakes.
# Each chunk's script and game log are kept in LANE_DIR/lanelogs/.
HERE=$(cd "$(dirname "$0")" && pwd)
D=$(cd "$1" && pwd); A=$2; Z=$3; MODE=${4:-1}
PICS=${PICS:-$D/audit3d}
mkdir -p "$PICS" "$D/lanelogs"
cd "$D"
for ((s=A; s<Z; s+=15)); do
  e=$((s+15)); [ $e -gt $Z ] && e=$Z
  n=$(python3 - "$HERE/audit_maps.json" "$PICS" $s $e <<'P'
import json,sys,os
maps=json.load(open(sys.argv[1])); done=set(os.listdir(sys.argv[2]))
s,e=int(sys.argv[3]),int(sys.argv[4])
# boot: title screen -> Continue -> the save loads (same 7 lines as every test script)
S=['wait 500','press S 5','wait 200','press A 5','wait 200','press A 5','wait 400']
S+=['state var 0x50FF 46']   # ARIA story var: after chapter 11, so story-gated people/maps are in their late state
n=0
for i in range(s,e):
    if 'a%03d.png'%i in done: continue
    mid,g,num,x,y,t=maps[i]
    w=240 if t in ('MAP_TYPE_TOWN','MAP_TYPE_ROUTE') else 120   # outdoors: let the 3D world finish loading
    S+=['warp %d %d %d %d'%(g,num,x,y),'wait %d'%w,'winshot c6/a%03d.ppm'%i]; n+=1
S+=['wait 40']
open('chunk.txt','w').write('\n'.join(S)+'\n')
print(n)
P
)
  [ "$n" = "0" ] && continue
  SCR=chunk.txt timeout 3000 ./run_lane.sh $MODE > /dev/null 2>&1
  for f in c6_$MODE/a*.ppm; do [ -f "$f" ] && python3 -c "
from PIL import Image; import sys,os
Image.open(sys.argv[1]).resize((640,360)).save(os.path.join(sys.argv[2],os.path.basename(sys.argv[1])[:-4]+'.png'))" "$f" "$PICS" && rm -f "$f"; done
  cp log_$MODE.txt lanelogs/chunk_$s.txt 2>/dev/null; cp chunk.txt lanelogs/chunk_$s.script
  echo "chunk $s-$e ($n maps) done: $(ls "$PICS" | wc -l) pictures"
done
echo "lane $D $A-$Z finished"
