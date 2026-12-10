#!/bin/bash
# run.sh PREFIX NAME EXE [ENV...]: the woods maps, winter evening (as Brennan's review pictures)
cd /home/claude/qa/woods2
pfx=$1; name=$2; exe=$3; shift 3
QA_EPOCH=$((1795957200+172800+36000)) QA_WINEPREFIX=$pfx QA_TIMEOUT=2400 timeout 2600 /home/claude/wj-qa/tools/qa/run3d.sh $exe $name t_woods2.txt 1920x1080 "$@" > $name.log 2>&1
rm -f $name/WallysJourney.exe $name/*.bin* ; rm -rf $name/dump; rm -f $name/shots/*.belt $name/shots/*.mvp* $name/shots/*.conv; touch $name/finished
