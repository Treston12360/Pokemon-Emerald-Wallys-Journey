#!/bin/bash
# runc.sh TEST EXE P : one run on the spare prefix with the cries folder and an audio dump (cry.raw: f32 stereo 42060 Hz)
cd /home/claude/qa/prism
t=$1; exe=$2; p=$3; o=${t}_p$p
QA_CFG=${CFG:-/home/claude/qa/prism/b2d.cfg} QA_VOXEL=/home/claude/wj-polish/pc_data/voxel QA_WINEPREFIX=/home/claude/wjwork/wpfx_adhoc QA_TIMEOUT=${TO:-600} timeout $(( ${TO:-600} + 100 )) \
  /home/claude/wj-qa/tools/qa/run3d.sh $exe $o t_$t.txt 1920x1080 WJPC_PRISM=$p WJPC_AUDIO_DUMP=cry.raw WJPC_PRISM_LOG=1 WJPC_PRISM_DIR=Z:/home/claude/prism_build/gen5 WJPC_PRISM_CRIES_DIR=Z:/home/claude/prism_src/cries_dl/repo/cries/pokemon/latest >/dev/null 2>&1
rm -rf $o/dump $o/shots/*.mvp* $o/shots/*.belt $o/*.bin*; touch $o/finished
