#!/bin/bash
cd /home/claude/qa/prism
while [ ! -e ALLDONE ]; do sleep 20; done
rm -f ALLDONE; ./go.sh roxvid gabvid; rm -f ALLDONE
CFG=/home/claude/wjwork/cx/bren.cfg TO=3600 ./go.sh wild3d roxanne3d
touch ALL3D
