#!/bin/bash
# v0.12.13 verify: plan_angles batches, this build (polish c0a5a7cf) vs v0.12.11's pictures (new_batch*; v0.12.12 changed Sky Pillar only), winter night
cd /home/claude/qa/verify2
job() { b=$1; pfx=$2; out=r1213_$b; [ -e $out/finished ] && return
  rm -rf $out; QA_EPOCH=$((1795957200+172800+36000)) QA_VOXEL=/home/claude/wj-polish/pc_data/voxel QA_WINEPREFIX=$pfx QA_TIMEOUT=2400 \
    bash /home/claude/wj-qa/tools/qa/run3d.sh rel1213.exe $out ../plan_angles/$b.txt 1920x1080 >/dev/null 2>&1
  rm -rf $out/dump $out/belt.bin $out/last.belt $out/shots/*.belt $out/shots/*.mvp* $out/shots/*.cam*
  python3 /home/claude/wj-qa/tools/qa/gapcheck.py $out/shots $out/gaps.json > $out/gap.txt 2>&1; touch $out/finished; }
(job batch00 /home/claude/wjwork/wpfx; job batch02 /home/claude/wjwork/wpfx; job batch04 /home/claude/wjwork/wpfx) &
(job batch01 /home/claude/wjwork/wpfx_test; job batch03 /home/claude/wjwork/wpfx_test; job batch05 /home/claude/wjwork/wpfx_test) &
wait; touch R1213DONE
