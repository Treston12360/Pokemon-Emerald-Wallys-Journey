#!/bin/bash
cd /home/claude/qa/prism
while pgrep -f 'go.sh roxvid gabvid' >/dev/null; do sleep 15; done
rm -f ALLDONE; ./go.sh roxvid2 gabvid2; rm -f ALLDONE
CFG=/home/claude/wjwork/cx/bren.cfg TO=3600 ./go.sh wild3d roxanne3d
touch ALL3D
