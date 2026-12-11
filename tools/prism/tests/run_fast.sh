#!/bin/bash
# run.sh NAME SCRIPT P [EXE] : one Windows run under Wine at 1920x1080 with Brennan's settings, Prism off (0) / on (1)
cd /home/claude/qa/prism
n=$1; s=$2; p=$3; exe=${4:-/home/claude/pokemon-emerald-wallys-journey/WallysJourney.exe}
QA_SAVE=/home/claude/wjwork/cx/bren.sav QA_CFG=${CFG:-/home/claude/wjwork/cx/bren.cfg} \
QA_VOXEL=/home/claude/pokemon-emerald-wallys-journey/pc_data/voxel QA_WINEPREFIX=${PFX:-/home/claude/wjwork/wpfx} \
QA_TESTWIN=${QA_TESTWIN:-WJPC_X=1} QA_TIMEOUT=${TO:-1500} /home/claude/qatools/tools/qa/run3d_fast.sh $exe $n $s ${SIZE:-1920x1080} WJPC_PRISM=$p WJPC_PRISM_LOG=1 \
  WJPC_PRISM_DIR=Z:/home/claude/pokemon-emerald-wallys-journey/build/prism/gen5 ${EXTRA:-} >/dev/null 2>&1
rm -rf $n/dump $n/shots/*.mvp* $n/shots/*.belt $n/*.bin*
