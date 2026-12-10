#!/bin/bash
# player-visible angles first, then the whole-Hoenn verification of fixes A, B and the beach (final.exe)
Q=/home/claude/qa; T=/home/claude/wj-qa/tools/qa
for a in 1 2; do QA_WINEPREFIX=/home/claude/wjwork/wpfx_test QA_CFG=$Q/angle$a.cfg $T/run_all.sh $Q/final.exe $Q/plan_angles $Q/res_angle$a 1920x1080; $T/post_all.sh $Q/res_angle$a >/dev/null 2>&1; done
echo "$(date +%T) angles done" >> $Q/day_queue.log
