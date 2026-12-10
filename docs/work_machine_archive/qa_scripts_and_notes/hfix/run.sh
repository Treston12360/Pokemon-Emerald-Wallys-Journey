#!/bin/bash
# run.sh PREFIX NAME EXE PLAN [ENV...]: winter evening (as Brennan's review pictures), 1920x1080
cd /home/claude/qa/hfix
pfx=$1; name=$2; exe=$3; plan=$4; shift 4
QA_EPOCH=$((1795957200+172800+36000)) QA_WINEPREFIX=$pfx QA_TIMEOUT=2400 timeout 2600 /home/claude/wj-qa/tools/qa/run3d.sh $exe $name $plan 1920x1080 "$@" > $name.log 2>&1
rm -f $name/WallysJourney.exe $name/*.bin* ; rm -rf $name/dump; rm -f $name/shots/*.belt $name/shots/*.mvp* $name/shots/*.conv $name/shots/*.cam; touch $name/finished
