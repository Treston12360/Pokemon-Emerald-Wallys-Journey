#!/bin/bash
# go.sh TEST... : each test = script s_<t>.txt or t_<t>.txt, run with Prism off (_p0) and on (_p1), two lanes
cd /home/claude/qa/prism
run() { t=$1; p=$2; pfx=$3; o=${t}_p$p; [ -e $o/finished ] && return
  s=s_$t.txt; [ -e $s ] || s=t_$t.txt
  QA_CFG=${CFG:-/home/claude/qa/prism/b2d.cfg} QA_VOXEL=/home/claude/wj-polish/pc_data/voxel QA_WINEPREFIX=$pfx QA_TIMEOUT=${TO:-1500} timeout $(( ${TO:-1500} + 100 )) \
    /home/claude/wj-qa/tools/qa/run3d.sh prism.exe $o $s 1920x1080 WJPC_PRISM=$p WJPC_TEST_WINDOW_NOBATTLE=1 WJPC_PRISM_DIR=Z:/home/claude/prism_build/gen5 >/dev/null 2>&1
  rm -rf $o/dump $o/shots/*.mvp* $o/shots/*.belt $o/*.bin*; touch $o/finished; }
(for t in "$@"; do run $t 0 /home/claude/wjwork/wpfx; done) &
(for t in "$@"; do run $t 1 /home/claude/wjwork/wpfx_test; done) &
wait; touch ALLDONE
