#!/bin/bash
# overnight queue after the main 1080 pass (session scratch; tools are in the repo)
T=/home/claude/wj-qa/tools/qa; EXE=/home/claude/wj-polish/WallysJourney.exe; Q=/home/claude/qa
log(){ echo "$(date +%T) $*" >> $Q/queue.log; }
while pgrep -f "run_all.sh $EXE $Q/plan $Q/res1080" > /dev/null; do sleep 30; done
log "main 1080 pass finished"
$T/post_all.sh $Q/res1080 > /dev/null 2>&1
$T/run_all.sh $EXE $Q/plan_rerun_extra $Q/res1080_extra 1920x1080; $T/post_all.sh $Q/res1080_extra > /dev/null 2>&1
log "extra Route 111/119 stops done"
$T/deep_map.sh $EXE Route113 $Q/deep_route113; log "deep Route 113 done"
QA_KEEP_PICTURES=0 $T/run_all.sh $EXE $Q/plan $Q/res1440 2560x1440; $T/post_all.sh $Q/res1440 > /dev/null 2>&1
log "1440 pass done"
