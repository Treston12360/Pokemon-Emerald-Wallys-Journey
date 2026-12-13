#!/bin/bash
# rungap.sh PREFIX NAME EXE WxH: F7 gap pictures of t_gap.txt's maps, then gapcheck
cd /home/claude/qa/hfix
pfx=$1; name=$2; exe=$3; size=$4
QA_EPOCH=$((1795957200+172800+36000)) QA_WINEPREFIX=$pfx QA_TIMEOUT=2400 timeout 2600 /home/claude/wj-qa/tools/qa/run3d.sh $exe $name ${PLAN:-t_gap.txt} $size > $name.log 2>&1
rm -f $name/WallysJourney.exe $name/*.bin*; rm -rf $name/dump
[ -n "$KEEP" ] || python3 /home/claude/wj-qa/tools/qa/gapcheck.py $name/shots $name/gaps.json > $name/gapcheck.txt 2>&1
touch $name/finished
