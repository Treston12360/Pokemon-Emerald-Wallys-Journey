#!/bin/bash
# after the multi-angle pass: the Options camera angles Angled (1) and Low (2), one stop per outdoor map / cave
while pgrep -f "plan_2d3d /home/claude/qa/res2d3d" >/dev/null; do sleep 30; done
for a in 1 2; do QA_WINEPREFIX=/home/claude/wjwork/wpfx_test QA_CFG=/home/claude/qa/angle$a.cfg nice -n 3 /home/claude/wj-qa/tools/qa/run_all.sh /home/claude/qa/fixAB.exe /home/claude/qa/plan_angles /home/claude/qa/res_angle$a 1920x1080; /home/claude/wj-qa/tools/qa/post_all.sh /home/claude/qa/res_angle$a >/dev/null 2>&1; done
