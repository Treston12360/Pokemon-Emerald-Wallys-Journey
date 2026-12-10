#!/bin/bash
Q=/home/claude/qa; T=/home/claude/wj-qa/tools/qa
$T/run_all.sh $Q/final.exe $Q/plan $Q/res1080_final 1920x1080; $T/post_all.sh $Q/res1080_final >/dev/null 2>&1
echo "$(date +%T) final pass done" >> $Q/day_queue.log
