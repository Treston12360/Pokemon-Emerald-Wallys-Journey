#!/bin/bash
# v0.12.11 verify: plan_angles batches, old = v0.12.10 release (exe + its voxel) vs new = qa ba385505 (exe + its voxel), winter night
cd /home/claude/qa/verify2
job() { b=$1; v=$2; exe=$3; vox=$4; pfx=$5
  out=${v}_$b; [ -e $out/finished ] && return
  rm -rf $out; QA_EPOCH=$((1795957200+172800+36000)) QA_VOXEL=$vox QA_WINEPREFIX=$pfx QA_TIMEOUT=2400 \
    bash /home/claude/wj-qa/tools/qa/run3d.sh $exe $out ../plan_angles/$b.txt 1920x1080 >/dev/null 2>&1
  rm -rf $out/dump $out/belt.bin $out/last.belt $out/shots/*.belt $out/shots/*.mvp*
  python3 /home/claude/wj-qa/tools/qa/gapcheck.py $out/shots $out/gaps.json > $out/gap.txt 2>&1; touch $out/finished; }
P=(/home/claude/wjwork/wpfx /home/claude/wjwork/wpfx_test)
OV=/home/claude/qa/vox_1210; NV=/home/claude/wj-polish/pc_data/voxel
lane() { i=$1; shift; for item in "$@"; do IFS=: read b v exe vox <<< "$item"; job $b $v $exe $vox ${P[$i]}; done; }
lane 0 batch00:old:qa_new.exe:$OV batch00:new:new1211.exe:$NV batch02:old:qa_new.exe:$OV batch02:new:new1211.exe:$NV batch04:old:qa_new.exe:$OV batch04:new:new1211.exe:$NV &
lane 1 batch01:old:qa_new.exe:$OV batch01:new:new1211.exe:$NV batch03:old:qa_new.exe:$OV batch03:new:new1211.exe:$NV batch05:old:qa_new.exe:$OV batch05:new:new1211.exe:$NV &
wait; touch ALLDONE
