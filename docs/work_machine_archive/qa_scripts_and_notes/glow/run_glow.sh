#!/bin/bash
# run_glow.sh PREFIX NAME [ENV...]: the five maps with these settings
cd /home/claude/qa/glow
pfx=$1; name=$2; shift 2
QA_WINEPREFIX=$pfx QA_TIMEOUT=1500 timeout 1700 /home/claude/wj-qa/tools/qa/run3d.sh qa_glow.exe $name t_glow.txt 1920x1080 "$@" > $name.log 2>&1
rm -f $name/WallysJourney.exe $name/*.bin* ; rm -rf $name/dump; touch $name/finished
