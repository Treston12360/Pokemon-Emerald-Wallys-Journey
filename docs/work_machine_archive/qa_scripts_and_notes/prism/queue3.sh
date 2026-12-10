#!/bin/bash
# one at a time: go.sh runs Prism off/on in its two lanes (wpfx / wpfx_test); nothing else may use those prefixes meanwhile
cd /home/claude/qa/prism
rm -f ALLDONE; ./go.sh roxvid2 gabvid2; rm -f ALLDONE
touch VIDDONE
CFG=/home/claude/wjwork/cx/bren.cfg TO=3600 ./go.sh wild3d roxanne3d; rm -f ALLDONE
touch ALL3D
