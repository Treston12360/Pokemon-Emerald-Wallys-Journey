#!/bin/bash
# go_b.sh LANE_PREFIX SUFFIX EXE TEST... : each test with Prism on, one lane (Wine prefix LANE_PREFIX), output <test>_<SUFFIX>
# extra environment for the game: EXTRA="VAR=1 ..."; Prism data folder: PDIR (default prism_build/gen5)
cd /home/claude/qa/prism
pfx=$1; suf=$2; exe=$3; shift 3
for t in "$@"; do o=${t}_$suf; [ -e $o/finished ] && continue
  s=s_$t.txt; [ -e $s ] || s=t_$t.txt
  QA_CFG=${CFG:-/home/claude/qa/prism/b2d.cfg} QA_VOXEL=/home/claude/wj-polish/pc_data/voxel QA_WINEPREFIX=$pfx QA_TIMEOUT=${TO:-1500} timeout $(( ${TO:-1500} + 100 )) \
    /home/claude/wj-qa/tools/qa/run3d.sh $exe $o $s 1920x1080 WJPC_PRISM=1 WJPC_PRISM_DIR=Z:${PDIR:-/home/claude/prism_build/gen5} $EXTRA >/dev/null 2>&1
  rm -rf $o/dump $o/shots/*.mvp* $o/shots/*.belt $o/*.bin*; touch $o/finished
done
